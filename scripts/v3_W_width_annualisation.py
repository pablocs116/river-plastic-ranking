"""V3 Workstream W: does step C (width coverage + annualisation of item counts) flatten the U3 slope?

Pre-registration: docs/v3_conversion/workstreamW/W_preregistration.md (frozen 2026-12-12).

  --stage blind    model-free: expected C1 error by unit (e_A) and the worst-case width under-count of van Calcar 2019
                   section counts (e_W), regressed on x = log10(Q/100) (Q from workstreamS/q_targets.csv).
                   Reads no model column. Output: docs/v3_conversion/workstreamW/W_blind_units.csv, W_blind_slopes.csv
  --stage unblind  rebuilds the U3 unit table for rules primary / R_A / R_W15 / R_W30 / R_A+R_W15 and runs the pooled
                   Tobit (500 bootstrap), the items-only Tobit and the item excess trend (as v3_U3_tobit_review.py).
                   Output: results/v3_W_width_annualisation.csv and .md

Run with the venv: .river-env/bin/python scripts/v3_W_width_annualisation.py --stage blind
"""
import argparse
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
WD = ROOT / 'docs/v3_conversion/workstreamW'
OUT = ROOT / 'results' / 'v3_W_width_annualisation'
# pooled group-median bias of the naive (C0) annual estimate by campaign design, annualisation_scores.csv
B_C0 = {'D1': -0.41, 'D3': -0.36, 'D7': -0.22, 'D14': -0.13, 'D30': -0.04, 'M2': -0.04, 'M3': -0.03, 'full_year': 0.0}
SIGMA_W = 0.15
N_BOOT = 500


def item_rows():
    a = pd.read_csv(REF / 'annualised_C.csv')
    it = a[(a.quantity == 'items') & a.match_status.isin(['ok', 'ok_multi']) & (a.event_targeted == 'n')
           & a.items_yr.notna()].copy()
    q = pd.read_csv(ROOT / 'docs/v3_conversion/workstreamS/q_targets.csv')
    it = it.merge(q[['obs_id', 'Q_m3s']], on='obs_id', how='left')
    sec = pd.read_csv(WD / 'vancalcar2019_sections.csv')
    it = it.merge(sec[['obs_id', 'W_m', 'n_sections']], on='obs_id', how='left')
    it['x'] = np.log10(it.Q_m3s / 100)
    it['b_C0'] = it.design.map(B_C0)
    assert it.b_C0.notna().all(), it.loc[it.b_C0.isna(), 'design'].unique()
    it['e_A'] = it.b_C0 + np.log10(it.A_factor)
    for w in (15, 30):
        f = np.where(it.W_m.notna(), np.maximum(1.0, it.W_m / it.n_sections / w), 1.0)
        it[f'F{w}'] = f
        it[f'e_W{w}'] = -np.log10(f)
    it['e_AW15'] = it.e_A + it.e_W15
    return it


def slope_ci(x, y):
    X = np.column_stack([np.ones(len(x)), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    s2 = (r ** 2).sum() / (len(y) - 2)
    se = np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1])
    from scipy import stats
    t = stats.t.ppf(0.95, len(y) - 2)
    return b[1], se, b[1] - t * se, b[1] + t * se


def blind():
    it = item_rows()
    cols = ['x', 'e_A', 'e_W15', 'e_W30', 'e_AW15', 'F15', 'F30']
    u = it.groupby('analysis_unit').agg(river=('river', 'first'), n_rows=('obs_id', 'size'),
                                        designs=('design', lambda s: ','.join(sorted(set(s)))),
                                        **{c: (c, 'median') for c in cols}).reset_index()
    u['x'] = it.groupby('analysis_unit').x.mean().values
    u.to_csv(WD / 'W_blind_units.csv', index=False, float_format='%.4g')
    rows = []
    for c in ['e_A', 'e_W15', 'e_W30', 'e_AW15']:
        b, se, lo, hi = slope_ci(u.x.values, u[c].values)
        rows.append(dict(quantity=c, n_units=len(u), slope_per_decade_Q=b, se=se, ci90_lo=lo, ci90_hi=hi,
                         mean=u[c].mean()))
    s = pd.DataFrame(rows)
    s.to_csv(WD / 'W_blind_slopes.csv', index=False, float_format='%.4g')
    pd.set_option('display.width', 200)
    print(u.round(3).to_string(index=False))
    print(s.round(3).to_string(index=False))


def rules(it):
    base = it.items_per_day * 365.25
    ra = (base * 10 ** (-it.b_C0) / it.items_yr).where(it.items_yr > 0)  # multiplier C1 -> R_A
    out = {'primary (C1)': {}}
    out['R_A (C3, k=0)'] = {'items_mult': dict(zip(it.obs_id, ra))}
    for w in (15, 30):
        vc = it.W_m.notna()
        out[f'R_W{w}'] = {'items_mult': dict(zip(it.obs_id, it[f'F{w}'])),
                          'sig_add': dict(zip(it.obs_id[vc], [SIGMA_W] * vc.sum()))}
    vc = it.W_m.notna()
    out['R_A + R_W15'] = {'items_mult': dict(zip(it.obs_id, ra * it.F15)),
                          'sig_add': dict(zip(it.obs_id[vc], [SIGMA_W] * vc.sum()))}
    return out


def unblind():
    os.environ['V3_B_VERSION'] = 'v2'
    sys.path.insert(0, str(ROOT / 'scripts'))
    import v3_C_combined_U3_param as u3
    from v3_revalidate2 import tobit

    def tfit(d, seed):
        X = np.column_stack([np.ones(len(d)), d.lm.values])
        y, s, c = d.lo.values, d.sig.values, d.lb.values.astype(bool)
        p, _ = tobit(X, y, s, c)
        rng = np.random.default_rng(seed)
        B = []
        for _ in range(N_BOOT):
            i = rng.integers(0, len(y), len(y))
            if np.linalg.matrix_rank(X[i]) < 2 or (~c[i]).sum() < 4:
                continue
            B.append(tobit(X[i], y[i], s[i], c[i], start=p)[0][1])
        return p, np.percentile(B, [2.5, 97.5])

    it = item_rows()
    rows = []
    for k, (name, scn) in enumerate(rules(it).items()):
        _, u = u3.build(scn)
        u = u.reset_index(drop=True)
        wo = u[u.cls != 'items_C'].reset_index(drop=True)
        ki = u[u.cls == 'items_C'].reset_index(drop=True)
        p0, ci0 = tfit(wo, 10 * k)
        p1, ci1 = tfit(u, 10 * k + 1)
        pi, _ = tobit(np.column_stack([np.ones(len(ki)), ki.lm.values]), ki.lo.values, ki.sig.values,
                      ki.lb.values.astype(bool))
        # excess trend as in v3_U3_tobit_review.py section 3 (OLS, censoring ignored)
        res_i = ki.lo - (p0[0] + p0[1] * ki.lm)
        res_w = wo.lo - (p0[0] + p0[1] * wo.lm)
        ti = np.polyfit(ki.lm, res_i, 1)[0]
        tw = np.polyfit(wo.lm, res_w, 1)[0]
        rows.append(dict(rule=name, n_without=len(wo), slope_without=p0[1], ci_without_lo=ci0[0], ci_without_hi=ci0[1],
                         n_with=len(u), slope_with=p1[1], ci_with_lo=ci1[0], ci_with_hi=ci1[1],
                         shift=p1[1] - p0[1], items_only_slope=pi[1], item_trend=ti, main_trend=tw,
                         excess_trend=ti - tw, median_item_residual=float(np.median(res_i))))
        print(rows[-1])
    t = pd.DataFrame(rows)
    t.to_csv(OUT.with_suffix('.csv'), index=False, float_format='%.4g')
    L = ['# Workstream W: U3 Tobit under corrected C rules', '',
         'Generated by `scripts/v3_W_width_annualisation.py --stage unblind` (pre-registration '
         '`docs/v3_conversion/workstreamW/W_preregistration.md`). B v2 and E0_mass_v2 unchanged. Tobit as in '
         f'v3_U3_tobit.py, 95 % CI from {N_BOOT} unit-bootstrap draws. Excess trend = OLS trend of item residuals vs '
         'log10(Meijer) minus the same trend for the 66 units (as in v3_U3_tobit_review.py section 3).', '',
         '| rule | without items | with items | shift | items-only slope | median item residual | excess trend (dex/decade) |',
         '|---|---|---|---|---|---|---|']
    for r in t.itertuples():
        L.append(f'| {r.rule} | {r.slope_without:.3f} [{r.ci_without_lo:.3f}, {r.ci_without_hi:.3f}] (n={r.n_without}) | '
                 f'{r.slope_with:.3f} [{r.ci_with_lo:.3f}, {r.ci_with_hi:.3f}] (n={r.n_with}) | {r.shift:+.3f} | '
                 f'{r.items_only_slope:.3f} | {r.median_item_residual:+.2f} | {r.excess_trend:+.3f} |')
    OUT.with_suffix('.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
    print(OUT.with_suffix('.md').read_text())


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--stage', choices=['blind', 'unblind'], required=True)
    a = ap.parse_args()
    blind() if a.stage == 'blind' else unblind()
