"""V3 L4 (second pass): method offsets, campaign influence, and V2 (Meijer S3) + V3 combined.

Builds on scripts/v3_revalidate.py (same analysis units, same Tobit likelihood), generalised to a design matrix:
    log10(obs) = X beta + e,   e ~ N(0, s^2 + sigma^2),   units with only lower bounds censored from below

Outputs (data/reference/v3/):
  revalidation_methods.csv   common slope + one offset per method class (and per tier)
  revalidation_loco.csv      leave-one-campaign-out slope and offset (all units, slope free / slope 1)
  revalidation_combined.csv  V2's 64 Meijer S3 rivers with and without Japan, alone and pooled with V3
Run with the venv: .river-env/bin/python scripts/v3_revalidate2.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from v3_revalidate import REF, units, vis_out  # noqa: E402

SIGMA_V2 = 0.3  # assumed per-river sigma for V2 S3 observations (scatter s is fitted on top)
N_BOOT = 300
rng = np.random.default_rng(7)


def tobit(X, y, s_obs, cens, start=None):
    k = X.shape[1]

    def nll(p):
        sd = np.sqrt(np.exp(p[-1]) ** 2 + s_obs ** 2)
        z = (y - X @ p[:-1]) / sd
        return -np.where(cens, stats.norm.logsf(z), stats.norm.logpdf(z) - np.log(sd)).sum()

    p0 = np.r_[np.linalg.lstsq(X, y, rcond=None)[0], np.log(0.5)] if start is None else start
    r = optimize.minimize(nll, p0, method='L-BFGS-B', bounds=[(-20, 20)] * k + [(-7, 2)])
    return r.x, r.fun


def design(d, groups=None, slope=True):
    x = np.log10(d.meijer_t_yr.values)
    cols, names = [], []
    if groups is None:
        cols.append(np.ones(len(d))); names.append('intercept')
    else:
        for g in sorted(d[groups].unique()):
            cols.append((d[groups] == g).astype(float).values); names.append(f'offset[{g}]')
    if slope:
        cols.append(x); names.append('slope')
    return np.column_stack(cols), names


def fit_table(d, groups, label, slope=True):
    X, names = design(d, groups, slope)
    y, s, c = np.log10(d.obs_t_yr.values), d.sigma_dex.values, d.censored.values
    off = 0 if slope else np.log10(d.meijer_t_yr.values)  # slope fixed at 1: model y - x
    p, f = tobit(X, y - off, s, c)
    bs = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(d), len(d))
        Xi = X[i]
        if np.linalg.matrix_rank(Xi) < X.shape[1] or (~c[i]).sum() < 3:
            continue
        bs.append(tobit(Xi, (y - off)[i], s[i], c[i], start=p)[0][:-1])
    bs = np.array(bs)
    rows = []
    for j, n in enumerate(names):
        g = n[7:-1] if n.startswith('offset[') else ''
        k = (d[groups] == g) if groups and g else np.ones(len(d), bool)
        rows.append(dict(model=label, term=n, estimate=p[j], ci_lo=np.percentile(bs[:, j], 2.5),
                         ci_hi=np.percentile(bs[:, j], 97.5), n_units=int(k.sum()),
                         n_censored=int(d.censored[k].sum()), scatter_dex=np.exp(p[-1]), nll=f))
    return rows


def v2_units():
    v = pd.read_csv(ROOT / 'data/processed/v2/observed_flux_matched_v2.csv')
    v = v[(v.obs_annual > 0) & (v.meijer_ton_yr > 0)]
    return pd.DataFrame(dict(analysis_unit='v2|' + v.name, river=v.name, country=v.country, obs_t_yr=v.obs_annual,
                             meijer_t_yr=v.meijer_ton_yr, sigma_dex=SIGMA_V2, censored=False,
                             method_class='meijer_s3', tier='S3', meijer_overlap='is_meijer'))


def main():
    d = units(pd.read_csv(REF / 'observations_qc.csv'))
    d['campaign'] = d.analysis_unit.str.split('|').str[0]

    # 1. method classes and tiers as offsets, common slope
    m = []
    m += fit_table(d, 'method_class', 'method offsets, common slope')
    m += fit_table(d, 'method_class', 'method offsets, slope 1', slope=False)
    m += fit_table(d, 'tier', 'tier offsets, common slope')
    m = pd.DataFrame(m)
    m.to_csv(vis_out(REF / 'revalidation_methods.csv'), index=False, float_format='%.4g')

    # 2. leave one campaign out
    X, _ = design(d)
    y, s, c = np.log10(d.obs_t_yr.values), d.sigma_dex.values, d.censored.values
    full = tobit(X, y, s, c)[0]
    lo = []
    for camp in sorted(d.campaign.unique()):
        k = (d.campaign != camp).values
        p = tobit(X[k], y[k], s[k], c[k], start=full)[0]
        p1 = tobit(X[k][:, :1], y[k] - X[k][:, 1], s[k], c[k])[0]
        lo.append(dict(dropped=camp, n_dropped=int((~k).sum()), slope=p[1], intercept=p[0], offset_slope1=p1[0]))
    lo = pd.DataFrame(lo).sort_values('slope')
    lo.to_csv(vis_out(REF / 'revalidation_loco.csv'), index=False, float_format='%.4g')

    # 3. V2 S3 (Meijer's own validation rivers) vs and with V3
    v2 = v2_units()
    v3 = d[d.meijer_overlap == 'none'].assign(source='V3')
    v2 = v2.assign(source='V2_S3')
    sets = {
        'V2 S3 (64)': v2,
        'V2 S3 without Japan': v2[v2.country != 'JPN'],
        'V3 (no Meijer overlap)': v3,
        'V2 S3 + V3, source offsets': pd.concat([v2, v3]),
        'V2 S3 without Japan + V3, source offsets': pd.concat([v2[v2.country != 'JPN'], v3]),
    }
    cb = []
    for name, dd in sets.items():
        dd = dd.reset_index(drop=True)
        cb += fit_table(dd, 'source' if '+' in name else None, name)
    cb = pd.DataFrame(cb)
    cb.to_csv(vis_out(REF / 'revalidation_combined.csv'), index=False, float_format='%.4g')

    with pd.option_context('display.width', 200, 'display.max_columns', 20):
        cols = ['model', 'term', 'estimate', 'ci_lo', 'ci_hi', 'n_units', 'n_censored', 'scatter_dex']
        print(m[cols].round(3).to_string(index=False))
        print(f'\nLeave-one-campaign-out (full: slope {full[1]:.3f}, intercept {full[0]:.3f}):')
        print(lo.round(3).to_string(index=False))
        print()
        print(cb[cols].round(3).to_string(index=False))


if __name__ == '__main__':
    main()
