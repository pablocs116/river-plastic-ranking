"""Workstream E: re-test Meijer 2021 and Lebreton 2017 uncorrected and with the visibility rules, side by side.

Each rule (scripts/v3_visibility_correction.py: E0_mass_v1 x1.23, E0_mass_v2 x1.33; lo x1.00, hi x1.60) multiplies
plastic_t_yr_ann of surface_visual and camera rows before unit aggregation. Everything else (units, sigma, censoring,
Tobit, bootstrap seeds) is identical in all scenarios.

Per model and scenario, on all usable analysis units (v3_other_models.unit_table; Lebreton: units with a value):
  pooled Tobit      log obs = a + b log M                      -> slope b (bootstrap 95 % CI)
  slope-1 Tobit     log obs - log M = a                        -> offset a
  joint Tobit       log obs = a + b log M + c surf             -> slope, visual/camera method offset c
  joint, slope 1    log obs - log M = a + c surf               -> c at slope 1
  Spearman rho between obs and model over units (all; uncensored)
  within x2/x3/x10 shares of the raw model and of the LOO log-log recalibration (v3_accuracy)
  rank tests (v3_rank_tests.pooled): within-campaign pair concordance, main set and main + van Calcar
Outputs: results/v3_visibility_comparison.csv, .md and _ranktests.csv
Run with the venv: .river-env/bin/python scripts/v3_visibility_compare.py [RULE ...]  (default: E0_mass_v1 E0_mass_v2)
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import v3_other_models as om  # noqa: E402
import v3_rank_tests as rt  # noqa: E402
from v3_accuracy import loo_fit, metrics  # noqa: E402
from v3_revalidate import REF  # noqa: E402
from v3_revalidate2 import tobit  # noqa: E402

import v3_visibility_correction as vc  # noqa: E402

N_BOOT = 500
OUT = ROOT / 'results' / 'v3_visibility_comparison'
MODELS = {'Meijer 2021': 'meijer_t_yr', 'Lebreton 2017': 'lebreton_t_yr'}


def boot(X, y, s, c, p, seed, k):
    rng = np.random.default_rng(seed)
    B = []
    for _ in range(N_BOOT):
        i = rng.integers(0, len(y), len(y))
        if np.linalg.matrix_rank(X[i]) < X.shape[1] or (~c[i]).sum() < 4:
            continue
        B.append(tobit(X[i], y[i], s[i], c[i], start=p)[0][:k])
    return np.percentile(np.array(B), [2.5, 97.5], axis=0)


def tobit_block(d, col):
    lm = np.log10(d[col].values)
    y, s, c = np.log10(d.obs_t_yr.values), d.sigma_dex.values, d.censored.values
    surf = d.method_class.isin(['surface_visual', 'camera']).astype(float).values
    one = np.ones(len(d))
    r = {}
    X = np.column_stack([one, lm])
    p, _ = tobit(X, y, s, c)
    ci = boot(X, y, s, c, p, 1, 2)
    r.update(slope=p[1], slope_lo=ci[0, 1], slope_hi=ci[1, 1], intercept=p[0], scatter_dex=np.exp(p[-1]))
    X = one[:, None]
    p, _ = tobit(X, y - lm, s, c)
    ci = boot(X, y - lm, s, c, p, 2, 1)
    r.update(offset_slope1=p[0], offset_slope1_lo=ci[0, 0], offset_slope1_hi=ci[1, 0])
    X = np.column_stack([one, lm, surf])
    p, _ = tobit(X, y, s, c)
    ci = boot(X, y, s, c, p, 3, 3)
    r.update(joint_slope=p[1], joint_slope_lo=ci[0, 1], joint_slope_hi=ci[1, 1], joint_intercept=p[0],
             vis_offset=p[2], vis_offset_lo=ci[0, 2], vis_offset_hi=ci[1, 2], joint_scatter_dex=np.exp(p[-1]))
    X = np.column_stack([one, surf])
    p, _ = tobit(X, y - lm, s, c)
    ci = boot(X, y - lm, s, c, p, 4, 2)
    r.update(joint1_offset=p[0], joint1_offset_lo=ci[0, 0], joint1_offset_hi=ci[1, 0],
             vis_offset_slope1=p[1], vis_offset_slope1_lo=ci[0, 1], vis_offset_slope1_hi=ci[1, 1])
    return r


def scenario(rule):
    d = om.unit_table(rule)
    rows = []
    for model, col in MODELS.items():
        dd = d[d[col] > 0].reset_index(drop=True)
        y, x = np.log10(dd.obs_t_yr.values), np.log10(dd[col].values)
        unc = ~dd.censored.values.astype(bool)
        r = dict(scenario=rule or 'uncorrected', model=model, n_units=len(dd), n_censored=int((~unc).sum()),
                 n_surface_count=int(dd.method_class.isin(['surface_visual', 'camera']).sum()))
        r.update(tobit_block(dd, col))
        r['spearman_all'] = spearmanr(y, x).statistic
        r['spearman_uncensored'] = spearmanr(y[unc], x[unc]).statistic
        for name, pred in (('raw', x), ('loo', loo_fit(x, y))):
            m = metrics(pred - y, np.random.default_rng(20261209))
            for f in (2, 3, 10):
                r[f'{name}_within_{f}x'] = m[f'within_{f}x']
            r[f'{name}_within_3x_lo'], r[f'{name}_within_3x_hi'] = m['within_3x_lo'], m['within_3x_hi']
            r[f'{name}_median_abs_err_dex'] = m['median_abs_err_dex']
        rows.append(r)
    # rank tests (within-campaign pair concordance)
    q = pd.read_csv(REF / 'observations_qc.csv')
    f = rt.outfall_predictors()
    main_d = rt.database_rows(q, rt.MIN_FRAC, rule)
    sets = {'main (mass campaigns)': main_d,
            'main + van Calcar (items)': pd.concat([main_d, rt.vancalcar_rows(q, main_d)], ignore_index=True)}
    rk = []
    for label, dd in sets.items():
        dd = dd.reset_index(drop=True)
        dd = pd.concat([dd, pd.DataFrame([f(i) for i in dd.outfall_idx])], axis=1)
        rk += [dict(scenario=rule or 'uncorrected', **x) for x in rt.pooled(dd, label, np.random.default_rng(20261209))]
    return rows, rk


def fmt_ci(e, lo, hi):
    return f'{e:.3f} [{lo:.3f}, {hi:.3f}]'


def main(rules):
    for rule in rules:
        if rule not in vc.RULES:
            raise SystemExit(f'unknown visibility rule {rule!r} (available: {sorted(vc.RULES)})')
    scen = ['uncorrected'] + list(rules)
    h = hashlib.md5((REF / 'observations_qc.csv').read_bytes()).hexdigest()[:10]
    rows, rk = [], []
    for rule in [''] + list(rules):
        a, b = scenario(rule)
        rows += a
        rk += b
    t = pd.DataFrame(rows)
    r = pd.DataFrame(rk)
    t.to_csv(OUT.with_suffix('.csv'), index=False, float_format='%.4g')
    r.to_csv(OUT.parent / (OUT.name + '_ranktests.csv'), index=False, float_format='%.4g')

    lines = ['# Visibility rules ' + ', '.join(rules) + ': model re-test, uncorrected and corrected', '',
             f'Generated by `scripts/v3_visibility_compare.py` from `data/reference/v3/observations_qc.csv` (md5 {h}).',
             'Rules: surface_visual and camera rows multiplied before unit aggregation; nothing else changes. '
             + '; '.join('{} x{:.2f} (lo x{:.2f}, hi x{:.2f})'.format(r, *vc.RULES[r]) for r in rules) + '.',
             f'Tobit with left-censored capture-device units; 95 % CIs from {N_BOOT} unit-bootstrap draws (same seeds in all scenarios).',
             'Offsets in dex (log10 obs/model). "Visual offset" = surface_visual + camera vs all other methods.', '']
    hdr = ['quantity'] + [f'{m} {s}' for m in MODELS for s in scen]
    get = lambda m, s: t[(t.model == m) & (t.scenario == s)].iloc[0]
    spec = [
        ('n units (censored; surface counts)', lambda x: f'{x.n_units} ({x.n_censored}; {x.n_surface_count})'),
        ('slope, pooled', lambda x: fmt_ci(x.slope, x.slope_lo, x.slope_hi)),
        ('offset at slope 1', lambda x: fmt_ci(x.offset_slope1, x.offset_slope1_lo, x.offset_slope1_hi)),
        ('slope, joint with visual offset', lambda x: fmt_ci(x.joint_slope, x.joint_slope_lo, x.joint_slope_hi)),
        ('visual offset, joint (free slope)', lambda x: fmt_ci(x.vis_offset, x.vis_offset_lo, x.vis_offset_hi)),
        ('non-visual offset, slope 1', lambda x: fmt_ci(x.joint1_offset, x.joint1_offset_lo, x.joint1_offset_hi)),
        ('visual offset, slope 1', lambda x: fmt_ci(x.vis_offset_slope1, x.vis_offset_slope1_lo, x.vis_offset_slope1_hi)),
        ('scatter (pooled), dex', lambda x: f'{x.scatter_dex:.3f}'),
        ('Spearman rho, all units', lambda x: f'{x.spearman_all:.3f}'),
        ('Spearman rho, uncensored', lambda x: f'{x.spearman_uncensored:.3f}'),
        ('within x2 / x3 / x10, raw', lambda x: f'{x.raw_within_2x:.0%} / {x.raw_within_3x:.0%} / {x.raw_within_10x:.0%}'),
        ('within x3 raw, 95 % CI', lambda x: f'[{x.raw_within_3x_lo:.0%}, {x.raw_within_3x_hi:.0%}]'),
        ('within x2 / x3 / x10, LOO recalibrated', lambda x: f'{x.loo_within_2x:.0%} / {x.loo_within_3x:.0%} / {x.loo_within_10x:.0%}'),
        ('median abs error raw / LOO, dex', lambda x: f'{x.raw_median_abs_err_dex:.2f} / {x.loo_median_abs_err_dex:.2f}'),
    ]
    lines += ['| ' + ' | '.join(hdr) + ' |', '|' + '---|' * len(hdr)]
    for name, fn in spec:
        lines.append('| ' + ' | '.join([name] + [fn(get(m, s)) for m in MODELS for s in scen]) + ' |')
    lines += ['', '## Rank tests (within-campaign pair concordance, 95 % bootstrap CI)', '',
              '| set | predictor | n outfalls | n pairs | ' + ' | '.join(f'C {s}' for s in scen) + ' |',
              '|' + '---|' * (4 + len(scen))]
    for (st, pr), g in r[~r.predictor.str.startswith('Meijer minus')].groupby(['set', 'predictor'], sort=False):
        u = g[g.scenario == 'uncorrected'].iloc[0]
        cs = [g[g.scenario == s].iloc[0] for s in scen]
        lines.append(f'| {st} | {pr} | {u.n_outfalls} | {u.n_pairs} | '
                     + ' | '.join(fmt_ci(v.concordance, v.ci_lo, v.ci_hi) for v in cs) + ' |')
    OUT.with_suffix('.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    main(sys.argv[1:] or ['E0_mass_v1', 'E0_mass_v2'])
