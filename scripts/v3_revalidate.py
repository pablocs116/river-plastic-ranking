"""V3 L4 (first pass): re-validate Meijer et al. 2021 against the harmonised observation database.

Input  data/reference/v3/observations_qc.csv (rows with model_test == 'y')
Output data/reference/v3/revalidation_units.csv   one row per analysis unit
       data/reference/v3/revalidation_summary.csv one row per subset x estimator

Model: log10(obs) = a + b * log10(Meijer) + e,  e ~ N(0, s^2 + sigma_obs^2)
  * units: the observations of one analysis unit (campaign x outfall set) are averaged in log10
    (multi-year series -> one point); sigma_unit = sqrt(mean sigma_obs^2 / n + interannual var / n), floored at 0.1
  * lower bounds (capture devices, partial-width nets): a unit is censored if all its observations are lower bounds;
    estimated with a Tobit likelihood (censored from below) instead of being dropped or taken at face value
  * s (intrinsic scatter) is fitted; slope CIs from a unit bootstrap (500 draws)
Run with the venv: .river-env/bin/python scripts/v3_revalidate.py
Opt-in visibility correction (Workstream E): V3_VISIBILITY=E0_mass_v1|E0_mass_v2 applies scripts/v3_visibility_correction.apply()
to the observations before unit aggregation, here and in every script that builds units with units() (revalidate2,
redteam, other_models, accuracy) and in the rank tests. Default (unset): uncorrected. When it is set, every
output of those scripts (and of v3_export_map_data) goes to <name>_vis_<rule>.csv via vis_out(), so the uncorrected
outputs are never overwritten.
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
REF = ROOT / 'data/reference/v3'
SIGMA_MIN = 0.1
N_BOOT = 500
rng = np.random.default_rng(42)


def visibility(q, rule=None):
    """Apply a Workstream E visibility rule (default: env V3_VISIBILITY; '' = none) to plastic_t_yr_ann(_lo/_hi)."""
    rule = os.environ.get('V3_VISIBILITY', '') if rule is None else rule
    if not rule:
        return q
    import v3_visibility_correction as vc
    if rule not in vc.RULES:
        raise ValueError(f'unknown visibility rule {rule!r} (available: {sorted(vc.RULES)})')
    q = vc.apply(q, rule)
    for c in vc.COLS:
        if c + '_vis' in q.columns:
            q[c] = q[c + '_vis']
    return q


def vis_out(path):
    """Output path for a script's main(): unchanged when V3_VISIBILITY is unset; otherwise suffixed _vis_<rule>, so a
    corrected run never overwrites the uncorrected outputs (data/reference/v3, results/map)."""
    rule = os.environ.get('V3_VISIBILITY', '')
    if not rule:
        return path
    import v3_visibility_correction as vc
    if rule not in vc.RULES:
        raise ValueError(f'unknown visibility rule {rule!r} (available: {sorted(vc.RULES)})')
    path = Path(path)
    return path.with_name(f'{path.stem}_vis_{rule}{path.suffix}')


def units(q, rule=None):
    q = visibility(q, rule)
    q = q[(q.model_test == 'y') & (q.plastic_t_yr_ann > 0) & (q.meijer_ton_yr > 0)].copy()
    q['ly'] = np.log10(q.plastic_t_yr_ann)
    q['lb'] = q.capture_device_lower_bound.eq('y')
    rows = []
    for u, g in q.groupby('analysis_unit'):
        n = len(g)
        var = (g.sigma_obs_dex ** 2).mean() / n + (g.ly.var(ddof=1) / n if n > 1 else 0)
        rows.append(dict(analysis_unit=u, river=' / '.join(sorted(g.river.unique())), country=g.country.iloc[0],
                         n_obs=n, obs_ids=';'.join(g.obs_id), tier=min(g.tier), method_class=g.method_class.mode()[0],
                         meijer_overlap=g.meijer_overlap.iloc[0], censored=bool(g.lb.all()),
                         obs_t_yr=10 ** g.ly.mean(), meijer_t_yr=g.meijer_ton_yr.iloc[0],
                         sigma_dex=max(np.sqrt(var), SIGMA_MIN)))
    d = pd.DataFrame(rows)
    d['log_ratio'] = np.log10(d.obs_t_yr / d.meijer_t_yr)
    return d


def nll(p, x, y, s_obs, cens):
    a, b, ls = p
    sd = np.sqrt(np.exp(ls) ** 2 + s_obs ** 2)
    z = (y - a - b * x) / sd
    ll = np.where(cens, stats.norm.logsf(z), stats.norm.logpdf(z) - np.log(sd))
    return -ll.sum()


def fit(d, tobit=True, slope=None, start=None):
    x, y, s, c = np.log10(d.meijer_t_yr.values), np.log10(d.obs_t_yr.values), d.sigma_dex.values, d.censored.values
    if not tobit:
        x, y, s, c = x[~c], y[~c], s[~c], c[~c]
    if slope is None:
        f = lambda p: nll(p, x, y, s, c)
        p0 = [0.0, 1.0, np.log(0.5)] if start is None else start
    else:
        f = lambda p: nll([p[0], slope, p[1]], x, y, s, c)
        p0 = [0.0, np.log(0.5)]
    r = optimize.minimize(f, p0, method='L-BFGS-B', bounds=[(-10, 10), (-3, 5), (-7, 2)][-len(p0):] if slope is None else [(-10, 10), (-7, 2)])
    p = r.x if slope is None else np.array([r.x[0], slope, r.x[1]])
    return p, r.fun, len(x)


def summarise(d, name):
    out = []
    for est, tobit in [('tobit', True), ('drop_lower_bounds', False)]:
        dd = d if tobit else d[~d.censored]
        if len(dd) < 5 or (tobit and (~d.censored).sum() < 3):
            continue
        p, f1, n = fit(d, tobit)
        _, f0, _ = fit(d, tobit, slope=1.0)
        bs = []
        for _ in range(N_BOOT):
            bd = d.iloc[rng.integers(0, len(d), len(d))]
            if (~bd.censored).sum() < 3 or bd.meijer_t_yr.nunique() < 3:
                continue
            bs.append(fit(bd, tobit, start=p)[0][1])
        lo, hi = np.percentile(bs, [2.5, 97.5])
        p1, _, _ = fit(d, tobit, slope=1.0)
        out.append(dict(subset=name, estimator=est, n_units=n, n_censored=int(d.censored.sum()) if tobit else 0,
                        slope=p[1], slope_ci_lo=lo, slope_ci_hi=hi, intercept=p[0], scatter_dex=np.exp(p[2]),
                        p_slope_eq_1=stats.chi2.sf(2 * (f0 - f1), 1),
                        offset_at_slope1_dex=p1[0], median_obs_over_meijer=10 ** dd.log_ratio.median()))
    return out


def main():
    q = pd.read_csv(REF / 'observations_qc.csv')
    d = units(q)
    d.sort_values('meijer_t_yr').to_csv(vis_out(REF / 'revalidation_units.csv'), index=False)
    subsets = {
        'all': d,
        'tier_A': d[d.tier == 'A'],
        'tier_AB': d[d.tier.isin(['A', 'B'])],
        'no_meijer_overlap': d[d.meijer_overlap == 'none'],
        'surface_visual': d[d.method_class == 'surface_visual'],
        'collection_surface': d[d.method_class == 'collection_surface'],
        'not_visual': d[d.method_class != 'surface_visual'],
        'meijer_ge_10t': d[d.meijer_t_yr >= 10],
    }
    rows = [r for k, v in subsets.items() for r in summarise(v.reset_index(drop=True), k)]
    s = pd.DataFrame(rows)
    s.to_csv(vis_out(REF / 'revalidation_summary.csv'), index=False, float_format='%.4g')
    print(f'{len(d)} units ({d.censored.sum()} censored), {d.river.nunique()} rivers, {d.country.nunique()} countries')
    with pd.option_context('display.width', 200, 'display.max_columns', 20):
        print(s.round(3).to_string(index=False))


if __name__ == '__main__':
    main()
