"""Red-team 4: are the 64 observations representative of the outfalls the ranking is applied to?

1. Range: share of global emission (Meijer, v2) from outfalls below / inside / above the observed
   E_plastic_only range (per-outfall E vs the observations' summed E -- see caveat in DEV_NOTES).
2. Redistribution: how much of v2's gain over Meijer (in share terms) comes from below-range outfalls.
3. Countries / regions: share of global emission in countries with >= 1 observation; by WaW region.
4. Sensitivity: v2 total share if below-range outfalls keep Meijer's share (no extrapolation).
Output: results/v2/redteam_selection_{range,countries,regions}.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.v2.obs_dataset import load_obs  # noqa: E402

RES = ROOT / 'results/v2'


def main():
    d = load_obs()
    r = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv', index_col='outfall_idx')
    mem = pd.read_csv(ROOT / 'data/processed/v2/observed_flux_members_v2.csv')
    # observed range on the scale the model is applied to: individual outfalls' E
    lo_obs, hi_obs = d['E_plastic_only'].min(), d['E_plastic_only'].max()
    E = r['E_plastic_only']
    band = pd.cut(E, [-np.inf, lo_obs, hi_obs, np.inf], labels=['below', 'inside', 'above'])
    sh = lambda c: r.groupby(band, observed=False)[c].sum() / r[c].sum()
    rng = pd.DataFrame({'n_outfalls': band.value_counts().reindex(['below', 'inside', 'above']),
                        'meijer_share': sh('meijer_ton_yr'), 'v2_share': sh('v2_ton_yr')})
    rng['delta_share_pp'] = 100 * (rng.v2_share - rng.meijer_share)
    print(f'observed E range (obs units): {lo_obs:.2f} .. {hi_obs:.0f} t/yr')
    print(rng.round(3).to_string())
    # within-range redistribution only: renormalise among inside-range outfalls
    ins = band == 'inside'
    for c in ('meijer_ton_yr', 'v2_ton_yr'):
        s = r.loc[ins, c].sort_values(ascending=False)
        print(f'inside-range only, top-1000 share {c}: {s.head(1000).sum() / s.sum():.3f}')

    obs_c = set(d['country'])
    r['has_obs'] = r['country_iso'].isin(obs_c)
    cov = pd.DataFrame({'meijer_share': [r.loc[r.has_obs, 'meijer_ton_yr'].sum() / r.meijer_ton_yr.sum()],
                        'v2_share': [r.loc[r.has_obs, 'v2_ton_yr'].sum() / r.v2_ton_yr.sum()],
                        'n_countries_obs': [len(obs_c)]})
    print('\nshare of global emission in countries with >= 1 observation:')
    print(cov.round(3).to_string(index=False))
    top = r.groupby('country_iso')[['meijer_ton_yr', 'v2_ton_yr']].sum().sort_values('meijer_ton_yr', ascending=False)
    top['share_meijer'] = top.meijer_ton_yr / r.meijer_ton_yr.sum()
    top['has_obs'] = top.index.isin(obs_c)
    print('\ntop 15 countries by Meijer emission:')
    print(top.head(15)[['share_meijer', 'has_obs']].round(3).to_string())

    waw = pd.read_csv(ROOT / 'data/raw/worldbank_waste/what_a_waste_3.0_processed.csv')
    reg = dict(zip(waw.iso3, waw.region))
    r['region'] = r.country_iso.map(reg).fillna('(none)')
    d['region'] = d.country.map(reg)
    regs = r.groupby('region')[['meijer_ton_yr', 'v2_ton_yr']].sum()
    regs = regs / regs.sum()
    regs['n_obs'] = d.region.value_counts().reindex(regs.index).fillna(0).astype(int)
    regs['n_obs_countries'] = d.groupby('region').country.nunique().reindex(regs.index).fillna(0).astype(int)
    print('\nby World Bank region:')
    print(regs.sort_values('meijer_ton_yr', ascending=False).round(3).to_string())

    rng.to_csv(RES / 'redteam_selection_range.csv')
    top.to_csv(RES / 'redteam_selection_countries.csv')
    regs.to_csv(RES / 'redteam_selection_regions.csv')


if __name__ == '__main__':
    main()
