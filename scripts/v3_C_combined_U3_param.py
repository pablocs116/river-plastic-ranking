"""V3 Workstreams C+B+E combined re-test U3, parametrised by env var V3_B_VERSION (v1 default, v2 = B rule v2, addendum A2).
Copy of scripts/v3_C_combined_U3.py (frozen v1). v2 reads item_mass_applied_B_v2.csv and B_secondary_stibora_swap_v2.csv,
drops the no-Cordova scenario and writes combined_U3_*_v2.csv.


Item rows: t/yr = items_yr (C, rule C1) x P_plastic (B sub-rule P) x m_item_g (B1) x 1e-6 x R_vis (E0_mass_v2 = 1.33);
sigma = sqrt(sigma_obs_C^2 + sigma_B^2 + sigma_P^2). Existing model-test rows from observations_qc (model_test = y),
with E0_mass_v2 applied to visual rows except Stibora 2026 (already visibility-corrected by the compiler).
Unit level = median log10 over the unit's rows. Lower bounds (C width rule, capture devices) are reported separately.

Scenarios: primary; B2 (m_item_g_B2_sensitivity); B1 without Cordova (9.4 g); C0 (no ERA5 factor); E off;
Stibora swap (existing Stibora rows x factor_B1 or x factor_B2_HIC).
Output: data/reference/v3/combined_U3_units.csv (primary), combined_U3_summary.csv, combined_U3_paired.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
import os
R_VIS = 1.33
VISUAL = {'surface_visual', 'camera'}  # E0_mass_v2: never to nets, traps or devices (addendum R6)
BV = os.environ.get("V3_B_VERSION", "v1")
assert BV in ("v1", "v2"), BV
SFX = "" if BV == "v1" else "_" + BV
# Item annualisation (Workstream W, 2026-12-12): C1 = frozen C rule; C3 = naive x 365.25 shifted by the C0 design bias
# (k = 0), the best held-out family in C's blind validation. Declared deviation adopted by Pablo for item rows.
CI = os.environ.get("V3_C_ITEMS", "C1")
assert CI in ("C1", "C3"), CI
SFX += "" if CI == "C1" else "_" + CI
B_C0 = {'D1': -0.41, 'D3': -0.36, 'D7': -0.22, 'D14': -0.13, 'D30': -0.04, 'M2': -0.04, 'M3': -0.03, 'full_year': 0.0}
B_APPLIED = "item_mass_applied_B.csv" if BV == "v1" else f"item_mass_applied_B_{BV}.csv"
B_SWAP = "B_secondary_stibora_swap.csv" if BV == "v1" else f"B_secondary_stibora_swap_{BV}.csv"
# B v1 defines a no-Cordova sensitivity (9.4 g); B v2 (addendum A2) defines none -> scenario dropped
M_NOCORDOVA = 9.4 if BV == "v1" else None


def spearman(a, b):
    return float(pd.Series(np.asarray(a)).rank().corr(pd.Series(np.asarray(b)).rank()))


def ols(y, X, w=None):
    X = np.column_stack([np.ones(len(y))] + [np.asarray(x, float) for x in X])
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    W = np.sqrt(w)
    beta, *_ = np.linalg.lstsq(X * W[:, None], np.asarray(y) * W, rcond=None)
    res = np.asarray(y) - X @ beta
    s2 = (w * res ** 2).sum() / max(len(y) - X.shape[1], 1)
    se = np.sqrt(np.diag(s2 * np.linalg.inv((X * w[:, None]).T @ X)))
    return beta, se


def first_outfall(x):
    return str(x).split(';')[0].split('.')[0] if pd.notna(x) else ''


def build(scn):
    q = pd.read_csv(REF / 'observations_qc.csv')
    sm = q[['obs_id', 'meijer_ton_yr', 'outfall_idx']]
    # existing model-test rows
    e = q[q.model_test == 'y'].copy()
    sti = e.source_key == 'stibora2026'
    val = e.plastic_t_yr_ann.copy()
    if scn.get('E', True):
        val = e.plastic_t_yr_ann_vis.where(~sti & e.plastic_t_yr_ann_vis.notna(), e.plastic_t_yr_ann)
    if scn.get('stibora'):
        sw = pd.read_csv(REF / B_SWAP).set_index('river')[scn['stibora']]
        f = e.river.map(sw)
        val = val.where(~sti, val * f)
        e = e[~sti | f.notna()]
        val = val[e.index]
    e['t_yr'] = val
    sti = e.source_key == 'stibora2026'
    sti = e.source_key == 'stibora2026'
    e['cls'] = np.where(e.mass_basis == 'weighed', 'weighed', np.where(sti, 'converted_stibora', 'converted_other'))
    e['lb'] = e.capture_device_lower_bound.eq('y')
    e['sig'] = e.sigma_obs_dex
    # item rows
    a = pd.read_csv(REF / 'annualised_C.csv')
    b = pd.read_csv(REF / B_APPLIED)
    it = a[(a.quantity == 'items') & a.match_status.isin(['ok', 'ok_multi']) & (a.event_targeted == 'n')
           & a.items_yr.notna()].merge(b[['obs_id', 'm_item_g', 'sigma_B_dex', 'P_plastic', 'sigma_P_dex',
                                         'm_item_g_B2_sensitivity', 'source_key']], on='obs_id', how='left',
                                        suffixes=('', '_b'))
    it = it.merge(sm, on='obs_id', how='left')
    m = it.m_item_g
    if scn.get('m') == 'B2':
        m = it.m_item_g_B2_sensitivity
    elif scn.get('m') == 'nocordova':
        m = pd.Series(M_NOCORDOVA, index=it.index)
    if CI == "C3":
        it['items_yr'] = it.items_yr / it.A_factor * 10 ** (-it.design.map(B_C0))
        it['A_factor'] = 10 ** (-it.design.map(B_C0))
    items = it.items_yr / it.A_factor if scn.get('C0') else it.items_yr
    if scn.get('items_mult') is not None:  # Workstream W: per-row multiplier (annualisation / width rules)
        items = items * it.obs_id.map(scn['items_mult']).fillna(1.0)
    it['t_yr'] = items * it.P_plastic * m * 1e-6 * (np.where(it.method_class.isin(VISUAL), R_VIS, 1.0) if scn.get('E', True) else 1.0)
    it['cls'] = 'items_C'
    it['lb'] = it.lower_bound_C.eq('y')
    it['sig'] = np.sqrt(it.sigma_obs_C ** 2 + it.sigma_B_dex ** 2 + it.sigma_P_dex.fillna(0) ** 2
                        + (it.obs_id.map(scn['sig_add']).fillna(0.0) ** 2 if scn.get('sig_add') is not None else 0.0))
    cols = ['obs_id', 'analysis_unit', 'river', 'cls', 't_yr', 'meijer_ton_yr', 'outfall_idx', 'lb', 'sig']
    d = pd.concat([e[cols], it[cols]], ignore_index=True)
    d = d[(d.t_yr > 0) & (d.meijer_ton_yr > 0)]
    d['lo'] = np.log10(d.t_yr)
    d['lm'] = np.log10(d.meijer_ton_yr)
    u = d.groupby(['analysis_unit', 'cls']).agg(river=('river', 'first'), lo=('lo', 'median'), lm=('lm', 'median'),
                                                sig=('sig', 'median'), lb=('lb', 'all'), n=('obs_id', 'size'),
                                                outfall=('outfall_idx', lambda s: first_outfall(s.iloc[0]))).reset_index()
    u['lr'] = u.lo - u.lm
    return d, u


def summarise(name, u):
    row = dict(scenario=name)
    for c in ['weighed', 'converted_stibora', 'converted_other', 'items_C']:
        k = u[u.cls == c]
        row[f'n_{c}'] = len(k)
        row[f'med_lr_{c}'] = k.lr.median()
        k2 = k[~k.lb]
        row[f'med_lr_{c}_noLB'] = k2.lr.median()
    for lab, k in [('all', u), ('noLB', u[~u.lb])]:
        X = [(k.cls == 'converted_stibora').astype(float), (k.cls == 'converted_other').astype(float),
             (k.cls == 'items_C').astype(float)]
        beta, se = ols(k.lr, X)
        bw, sew = ols(k.lr, X, w=1 / np.maximum(k.sig, 0.1) ** 2)
        row.update({f'{lab}_a_weighed': beta[0], f'{lab}_c_items': beta[3], f'{lab}_c_items_se': se[3],
                    f'{lab}_c_stibora': beta[1], f'{lab}_c_other': beta[2],
                    f'{lab}_w_c_items': bw[3], f'{lab}_w_c_items_se': sew[3]})
        X2 = np.column_stack([np.ones(len(k)), k.lm])
        sl = np.linalg.lstsq(X2, k.lo, rcond=None)[0][1]
        row[f'{lab}_spearman_all_units'] = spearman(k.lo, k.lm)
        row[f'{lab}_slope_logobs_on_logmeijer'] = sl
        ko = k[k.cls != 'items_C']
        row[f'{lab}_spearman_without_items'] = spearman(ko.lo, ko.lm)
        row[f'{lab}_n_units'] = len(k)
    ki = u[(u.cls == 'items_C') & ~u.lb]
    row['spearman_items_only_noLB'] = spearman(ki.lo, ki.lm)
    return row


def paired(u):
    """Same outfall, item-derived vs weighed (no model involved)."""
    w = u[u.cls == 'weighed'].groupby('outfall').agg(lo_w=('lo', 'median'), units_w=('analysis_unit', ' | '.join),
                                                     lb_w=('lb', 'all'))
    i = u[u.cls == 'items_C'].groupby('outfall').agg(lo_i=('lo', 'median'), units_i=('analysis_unit', ' | '.join),
                                                     river=('river', 'first'), lb_i=('lb', 'all'))
    p = i.join(w, how='inner')
    p['diff_items_minus_weighed'] = p.lo_i - p.lo_w
    return p.reset_index()


def main():
    scns = {f'primary ({CI}, B1+P, E 1.33)': {}, 'B2 (HIC 4.2 g)': {'m': 'B2'}, 'B1 without Cordova (9.4 g)': {'m': 'nocordova'},
            'C0 (no ERA5 factor)': {'C0': True}, 'E off': {'E': False},
            'Stibora swap B1': {'stibora': 'factor_B1'}, 'Stibora swap B2_HIC': {'stibora': 'factor_B2_HIC'}}
    if M_NOCORDOVA is None:
        scns.pop('B1 without Cordova (9.4 g)')
    print(f'V3_B_VERSION={BV}: {B_APPLIED}, {B_SWAP}, outputs suffix "{SFX}"')
    rows, pairs = [], []
    for name, s in scns.items():
        d, u = build(s)
        rows.append(summarise(name, u))
        p = paired(u)
        p.insert(0, 'scenario', name)
        pairs.append(p)
        if name.startswith('primary'):
            u.to_csv(REF / f'combined_U3_units{SFX}.csv', index=False)
    s = pd.DataFrame(rows)
    p = pd.concat(pairs)
    s.to_csv(REF / f'combined_U3_summary{SFX}.csv', index=False)
    p.to_csv(REF / f'combined_U3_paired{SFX}.csv', index=False)
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 80)
    show = ['scenario', 'n_weighed', 'n_converted_stibora', 'n_items_C', 'med_lr_weighed', 'med_lr_converted_stibora',
            'med_lr_items_C', 'med_lr_items_C_noLB', 'all_a_weighed', 'all_c_items', 'all_c_items_se', 'all_c_stibora',
            'all_w_c_items', 'noLB_c_items', 'noLB_c_items_se', 'all_spearman_without_items', 'all_spearman_all_units',
            'all_slope_logobs_on_logmeijer', 'spearman_items_only_noLB']
    print(s[show].round(3).T.to_string())
    pp = p[p.scenario.str.startswith('primary')]
    print('\npaired same-outfall (primary):\n' + pp.round(2).to_string(index=False))
    print('\nmedian paired diff by scenario:\n' + p.groupby('scenario').diff_items_minus_weighed.agg(['size', 'median']).round(2).to_string())
    _, u = build({})
    print('\nitem units (primary):\n' + u[u.cls == 'items_C'][['analysis_unit', 'river', 'lo', 'lm', 'lr', 'sig', 'lb']].round(2).to_string(index=False))


if __name__ == '__main__':
    main()
