"""V3 Workstream C: apply the frozen annualisation rule (docs/v3_conversion/C_preregistration.md) to snapshot and
partial observations, and to item counts.

Input : data/reference/v3/observations_qc.csv (model columns are NOT read), data/reference/v3/annualisation_rule.csv
Output: data/reference/v3/annualised_C.csv, one row per target observation:
  design (D1..D30, M2, M3, full_year), S_era5 (campaign months, k of the rule), items_per_day, items_yr(_lo/_hi),
  plastic_t_yr_ann (unchanged centre for mass rows under C1), sigma_A, sigma_W, sigma_D, sigma_obs_C (quadrature),
  tidal_flag, width_rule, lower_bound_C.
Run:  .river-env/bin/python scripts/v3_C_apply.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'scripts'))
from v2_seasonality_checks2 import basin_monthly, monthly_clim  # noqa: E402

REF = ROOT / 'data/reference/v3'
SIGMA_W = 0.15
SIGMA_D = 0.15
DAYTIME = {'surface_visual', 'camera'}
TIDAL = ['requiron2022', 'jia2025', 'hurley2025', 'schreyers2024_saigon', 'vancalcar2019_saigon',
         'vancalcar2019_chao_phraya', 'vancalcar2019_klang', 'aisyah2022', 'hagenbeek2026',
         'ispra2024_magra', 'ispra2024_reno']
COLS = ['obs_id', 'source_key', 'river', 'quantity', 'value', 'value_lo', 'value_hi', 'unit', 'method_class',
        'width_covered_frac', 'extrapolation', 'notes', 'period_start', 'period_end', 'n_sampling_days',
        'months_sampled', 'coverage', 'season_factor_era5', 'outfall_idx', 'match_status', 'variant_role',
        'analysis_unit', 'plastic_t_yr', 'plastic_t_yr_ann', 'plastic_t_yr_ann_lo', 'plastic_t_yr_ann_hi',
        'sigma_obs_dex', 'sigma_source', 'capture_device_lower_bound', 'mass_basis', 'tier', 'model_test']


def design_of(r):
    months = [int(m) for m in str(r.months_sampled).split(',') if m.strip().isdigit()]
    if not months and r.source_key == 'vancalcar2019':
        mm = re.search(r'months measured: ([\d,]+)', str(r.notes))
        months = [int(x) for x in mm.group(1).split(',')] if mm else []
    months = sorted(set(months))
    if len(months) >= 12:
        return 'full_year', months
    if len(months) >= 3:
        return 'M3', months
    if len(months) == 2:
        return 'M2', months
    n = r.n_sampling_days
    if r.source_key == 'vancalcar2019' or pd.isna(n):
        return 'D1', months
    return ('D1' if n <= 1 else 'D3' if n <= 4 else 'D7' if n <= 10 else 'D14' if n <= 20 else 'D30'), months


def per_day(r):
    v = r.value
    if pd.isna(v) and pd.notna(r.value_lo) and pd.notna(r.value_hi):
        v = np.sqrt(r.value_lo * r.value_hi)
    if r.unit == 'items/h':
        return v * 24
    if r.unit == 'items/day':
        return v
    return np.nan


def main():
    d = pd.read_csv(REF / 'observations_qc.csv', usecols=lambda c: c in COLS)
    rule = pd.read_csv(REF / 'annualisation_rule.csv').set_index('design')
    k = float(rule.k.iloc[0])
    t = d[(d.variant_role == 'primary') & ((d.quantity == 'items') | d.coverage.isin(['snapshot', 'partial']))].copy()
    t = t[t.coverage != 'compiler_annualised']
    des = t.apply(design_of, axis=1)
    t['design'] = [x[0] for x in des]
    t['months_used'] = [','.join(map(str, x[1])) for x in des]
    # ERA5 factor for every row with an outfall (items rows were never given one)
    need = t.outfall_idx.notna() & t.months_used.ne('')
    bm = basin_monthly(monthly_clim(), {o: int(str(x).split(';')[0]) for o, x in zip(t.obs_id[need], t.outfall_idx[need])})
    S = []
    for _, r in t.iterrows():
        if r.obs_id in bm and r.design != 'full_year':
            v = np.asarray(bm[r.obs_id])
            S.append(float(np.mean([v[m - 1] for m in map(int, r.months_used.split(','))]) / v.mean()))
        else:
            S.append(1.0 if r.design == 'full_year' else np.nan)
    t['S_era5'] = S
    t['A_factor'] = 1.0 / t.S_era5 ** k * 10 ** (-t.design.map(rule.bias_dex).fillna(0))
    t['sigma_A'] = t.design.map(rule.sigma_A).fillna(0.0)
    t['q5'], t['q95'] = t.design.map(rule.q5).fillna(0.0), t.design.map(rule.q95).fillna(0.0)
    # W, D, T
    wf = t.width_covered_frac
    scaled = t.extrapolation.fillna('').str.contains('scaled to the river width|summed over river width|across full width', case=False)
    t['width_rule'] = np.where(t.quantity != 'items', 'n/a', np.where(wf.isna(), 'unknown -> lower bound',
                               np.where((wf < 1) & ~scaled, 'x 1/f', 'full width / already scaled')))
    t['sigma_W'] = np.where(t.width_rule == 'x 1/f', SIGMA_W, 0.0)
    t['lower_bound_C'] = np.where((t.width_rule == 'unknown -> lower bound') | (t.capture_device_lower_bound == 'y'), 'y', 'n')
    t['sigma_D'] = np.where(t.method_class.isin(DAYTIME), SIGMA_D, 0.0)
    t['tidal_flag'] = np.where(t.obs_id.str.startswith(tuple(TIDAL)), 'y', 'n')
    # items -> items/yr
    ipd = t.apply(per_day, axis=1)
    wfac = np.where(t.width_rule == 'x 1/f', 1 / wf, 1.0)
    t['items_per_day'] = ipd
    t['items_yr'] = ipd * 365.25 * wfac * t.A_factor
    # A4: flood-targeted campaigns are not random-day campaigns: no annualisation
    flood = t.obs_id.str.endswith('_flood')
    t.loc[flood, 'items_yr'] = np.nan
    t['event_targeted'] = np.where(flood, 'y', 'n')
    t['items_yr_lo'] = t.items_yr * 10 ** (-t.q95)
    t['items_yr_hi'] = t.items_yr * 10 ** (-t.q5)
    # mass rows: C1 keeps the pipeline centre; the range widens by the annualisation error
    m = t.quantity == 'mass'
    t.loc[m, 'plastic_t_yr_ann_C'] = t.loc[m, 'plastic_t_yr'] * t.loc[m, 'A_factor']
    base_sig = t.sigma_obs_dex.where(t.quantity == 'mass', 0.0).fillna(0.0)
    t['sigma_obs_C'] = np.sqrt(base_sig ** 2 + t.sigma_A ** 2 + t.sigma_W ** 2 + t.sigma_D ** 2)
    keep = ['obs_id', 'source_key', 'river', 'quantity', 'method_class', 'match_status', 'analysis_unit', 'coverage',
            'design', 'months_used', 'n_sampling_days', 'S_era5', 'A_factor', 'value', 'unit', 'items_per_day',
            'items_yr', 'items_yr_lo', 'items_yr_hi', 'plastic_t_yr_ann', 'plastic_t_yr_ann_C', 'sigma_obs_dex',
            'sigma_A', 'sigma_W', 'sigma_D', 'sigma_obs_C', 'width_rule', 'lower_bound_C', 'tidal_flag', 'event_targeted']
    t[keep].to_csv(REF / 'annualised_C.csv', index=False)
    pd.set_option('display.width', 230)
    pd.set_option('display.max_rows', 200)
    print(t.groupby(['quantity', 'design']).size().unstack(fill_value=0).to_string())
    print(t[keep[:3] + ['design', 'months_used', 'S_era5', 'items_yr', 'sigma_obs_C', 'width_rule', 'tidal_flag']]
          .round(3).to_string(index=False))


if __name__ == '__main__':
    main()
