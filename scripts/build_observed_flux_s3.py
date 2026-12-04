"""
Extract Table S3 from Meijer et al. 2021 supplementary PDF and match to outfall shapefile.

v1 (BUGGY, kept for reproducibility): matches by modelled VALUE, not location.
See scripts/match_observations_by_location.py for the v2 location-based match.
All values in Table S3 are monthly (tons/month) — annualize by *12 or sum-of-months * 12/n.
"""
import pandas as pd
import numpy as np
import geopandas as gpd
from scipy import stats

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.meijer_s3 import load_s3_table  # S3 values live in one place

df = load_s3_table(annual_rows='t/month').drop(columns='s3_group')  # v1 legacy units
df['log_obs'] = np.log10(df['obs_annual'].clip(lower=0.01))
df['log_model'] = np.log10(df['model_annual'].clip(lower=0.01))

# Load shapefile and match
gdf = gpd.read_file('data/raw/meijer2021/Meijer2021_midpoint_emissions.shp')
me_vals = gdf['dots_exten'].values

matched = []
for _, row in df.iterrows():
    target = row['model_annual']
    diffs = np.abs(me_vals - target)
    best_idx = int(np.argmin(diffs))
    rel_err = diffs[best_idx] / target if target > 0 else 999
    match = gdf.iloc[best_idx]
    matched.append({
        'name': row['name'], 'country': row['country'],
        'obs_annual': row['obs_annual'], 'model_annual': row['model_annual'],
        'log_obs': row['log_obs'], 'log_model': row['log_model'],
        'n_months': row['n_months'],
        'outfall_idx': best_idx,
        'lon': match.geometry.x, 'lat': match.geometry.y,
        'outfall_ME': match['dots_exten'],
        'rel_err': rel_err,
    })

match_df = pd.DataFrame(matched)

# Stats
r2_all = 1 - np.sum((match_df.log_model - match_df.log_obs)**2) / np.sum((match_df.log_obs - match_df.log_obs.mean())**2)
no_k = match_df[match_df.name != 'Kuantan']
r2_nk = 1 - np.sum((no_k.log_model - no_k.log_obs)**2) / np.sum((no_k.log_obs - no_k.log_obs.mean())**2)
sp_all = stats.spearmanr(match_df.log_obs, match_df.log_model).statistic
sp_nk = stats.spearmanr(no_k.log_obs, no_k.log_model).statistic

print(f'Total observed rivers: {len(match_df)}')
print(f'Matched (rel_err<5%): {(match_df.rel_err < 0.05).sum()}')
print(f'All (n={len(match_df)}): R²={r2_all:.3f}, ρ={sp_all:.3f}')
print(f'No Kuantan (n={len(no_k)}): R²={r2_nk:.3f}, ρ={sp_nk:.3f}')
print(f'Paper: R²≈0.71 (n=51, no Kuantan)')
print()

# Check duplicates
dups = match_df[match_df.duplicated(subset='outfall_idx', keep=False)]
if len(dups) > 0:
    print(f'Duplicate outfall assignments ({len(dups)} rows):')
    print(dups[['name','outfall_idx','model_annual','outfall_ME']].to_string(index=False))
else:
    print('No duplicate outfall assignments')

# Save
match_df.to_csv('data/processed/observed_flux_matched_S3.csv', index=False)
print(f'\nSaved to data/processed/observed_flux_matched_S3.csv')
print(f'Unique outfalls: {match_df.outfall_idx.nunique()}')
