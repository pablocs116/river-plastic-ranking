"""Per-outfall predictors exactly as built in notebooks/08_improved_model.ipynb (cells 3-9).

Reproduces v1's data-quality fixes, WaW 3.0 plastic correction and the
within-country nightlight deviation, so v2 can re-fit the notebook-08
calibration on corrected observation matches without touching v1 outputs.

The only deviation from the notebook: the 110m Natural Earth countries are
read from the local copy in data/raw instead of the naciscdn URL.
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / 'data/processed'
RAW = ROOT / 'data/raw'

HIGH_INCOME_V1 = ['USA', 'GBR', 'ITA', 'CAN', 'AUS', 'FRA', 'DEU', 'ESP',
                  'NLD', 'BEL', 'AUT', 'CHE', 'SWE', 'NOR', 'DNK', 'FIN',
                  'IRL', 'NZL', 'PRT', 'GRC', 'CZE', 'KOR', 'SGP',
                  'TWN', 'ISR', 'SAU', 'UAE', 'QAT', 'KWT', 'BHR', 'OMN']


def build_outfall_predictors() -> pd.DataFrame:
    """One row per outfall (index = outfall_idx): meijer_ton_yr (after fixes),
    plastic_ratio, E_corrected, nl_deviation, country_iso, plus ablation
    predictors E_raw (untouched Meijer) and E_plastic_only, and hi_fix_applied."""
    df = pd.read_csv(PROC / 'feature_matrix_v1.csv')
    cal = pd.read_csv(PROC / 'recalibrated_emissions_v1.csv')
    waw = pd.read_csv(RAW / 'worldbank_waste/what_a_waste_3.0_processed.csv')
    waw = waw[waw['iso3'] != 'iso3c']
    df['meijer_ton_yr'] = cal['meijer_ton_yr']
    df['E_raw'] = df['meijer_ton_yr']  # untouched Meijer 2021

    # Fix 1: endorheic -> 0
    df.loc[df['ENDORHEIC'] == 1, 'meijer_ton_yr'] = 0
    # Fix 2: high-income default mismanaged 50% -> 3%
    hi = (df['mismanaged_pct'] == 50.0) & df['country_iso'].isin(HIGH_INCOME_V1)
    df['hi_fix_applied'] = hi
    df.loc[hi, 'meijer_ton_yr'] *= 3.0 / 50.0
    # Fix 3: nearest country (110m, 50 km) for outfalls with no country
    no_c = df['country_iso'].isna()
    pts = gpd.GeoDataFrame(df[no_c], geometry=gpd.points_from_xy(df.loc[no_c, 'lon'], df.loc[no_c, 'lat']),
                           crs='EPSG:4326').to_crs(3857)
    world = gpd.read_file(RAW / 'ne_110m_admin_0_countries/ne_110m_admin_0_countries.shp').to_crs(3857)
    m = gpd.sjoin_nearest(pts, world[['ISO_A3_EH', 'geometry']], how='left', max_distance=50000)
    m = m[~m.index.duplicated(keep='first')]
    waw_d = dict(zip(waw['iso3'], waw['plastic_pct']))
    for i, iso in m['ISO_A3_EH'].items():
        if pd.notna(iso):
            df.loc[i, 'country_iso'] = iso
            if iso in waw_d:
                df.loc[i, 'plastic_pct'] = waw_d[iso]

    df['plastic_ratio'] = df['plastic_pct'] / 12.0
    df['E_corrected'] = df['meijer_ton_yr'] * df['plastic_ratio']
    # ablations: plastic correction only (no endorheic / high-income fix)
    df['E_plastic_only'] = df['E_raw'] * df['plastic_ratio'].fillna(1.0)
    df['nl_deviation'] = (df['nightlight_intensity']
                          - df.groupby('country_iso')['nightlight_intensity'].transform('mean')).fillna(0)
    df.index.name = 'outfall_idx'
    return df
