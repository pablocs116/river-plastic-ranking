"""Row-level table of the item-count observations converted to plastic mass (V3 database v3.1.0).

Same conversion as the U3 sensitivity in scripts/v3_C_combined_U3_param.py with V3_B_VERSION=v2, V3_C_ITEMS=C3:
  plastic t/yr = items_yr (C3) x P_plastic (B sub-rule P) x m_item (B1 v2, 17.1 g) x 1e-6 x R_mass (E0_mass_v2, 1.33)
  sigma_total = sqrt(sigma_obs_C^2 + sigma_B^2 + sigma_P^2); plastic_t_yr_lo/hi = 5-95 % from sigma_total
C3 = naive x 365.25 annualisation shifted by the C0 design bias (k = 0), the best held-out rule in Workstream C's blind
validation; adopted for item rows as a declared deviation (docs/v3_conversion/workstreamW/W_final_report.md).
Output: data/reference/v3/item_rows_harmonised.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / 'data/reference/v3'
R_VIS = 1.33
VISUAL = {'surface_visual', 'camera'}  # E0_mass_v2: never to nets, traps or devices (addendum R6)
B_C0 = {'D1': -0.41, 'D3': -0.36, 'D7': -0.22, 'D14': -0.13, 'D30': -0.04, 'M2': -0.04, 'M3': -0.03, 'full_year': 0.0}


def main():
    a = pd.read_csv(REF / 'annualised_C.csv')
    b = pd.read_csv(REF / 'item_mass_applied_B_v2.csv')
    q = pd.read_csv(REF / 'observations_qc.csv')[['obs_id', 'country', 'meijer_ton_yr', 'outfall_idx']]
    it = a[a.quantity == 'items'].merge(
        b[['obs_id', 'm_item_g', 'm_item_g_lo', 'm_item_g_hi', 'sigma_B_dex', 'P_plastic', 'sigma_P_dex']],
        on='obs_id', how='left').merge(q, on='obs_id', how='left')
    c3 = 10 ** (-it.design.map(B_C0))
    naive = it.items_yr / it.A_factor  # C0: no ERA5 factor
    it['A_factor_C3'] = c3
    it['items_yr_C3'] = naive * c3
    it['items_yr_C3_lo'] = it.items_yr_lo / it.A_factor * c3
    it['items_yr_C3_hi'] = it.items_yr_hi / it.A_factor * c3
    k = it.P_plastic * 1e-6
    it['plastic_t_yr'] = it.items_yr_C3 * k * it.m_item_g * np.where(it.method_class.isin(VISUAL), R_VIS, 1.0)
    it['sigma_total_dex'] = np.sqrt(it.sigma_obs_C ** 2 + it.sigma_B_dex ** 2 + it.sigma_P_dex.fillna(0) ** 2)
    # 5-95 % range from the combined log-normal uncertainty (multiplying the separate bounds would overstate it)
    it['plastic_t_yr_lo'] = it.plastic_t_yr * 10 ** (-1.645 * it.sigma_total_dex)
    it['plastic_t_yr_hi'] = it.plastic_t_yr * 10 ** (1.645 * it.sigma_total_dex)
    it['in_u3_sensitivity'] = np.where(it.match_status.isin(['ok', 'ok_multi']) & (it.event_targeted == 'n')
                                       & it.items_yr.notna() & (it.meijer_ton_yr > 0), 'y', 'n')
    it['conversion_rule'] = 'C3 x B1v2 x P x E0_mass_v2'
    cols = ['obs_id', 'source_key', 'river', 'country', 'method_class', 'match_status', 'analysis_unit', 'outfall_idx',
            'design', 'n_sampling_days', 'value', 'unit', 'items_per_day', 'A_factor_C3', 'items_yr_C3', 'items_yr_C3_lo',
            'items_yr_C3_hi', 'P_plastic', 'm_item_g', 'm_item_g_lo', 'm_item_g_hi', 'plastic_t_yr', 'plastic_t_yr_lo',
            'plastic_t_yr_hi', 'sigma_obs_C', 'sigma_B_dex', 'sigma_P_dex', 'sigma_total_dex', 'lower_bound_C',
            'tidal_flag', 'event_targeted', 'in_u3_sensitivity', 'conversion_rule']
    out = it[cols]
    out.to_csv(REF / 'item_rows_harmonised.csv', index=False, float_format='%.5g')
    print(len(out), 'item rows;', (out.in_u3_sensitivity == 'y').sum(), 'in the U3 sensitivity;',
          out[out.in_u3_sensitivity == 'y'].analysis_unit.nunique(), 'units')


if __name__ == '__main__':
    main()
