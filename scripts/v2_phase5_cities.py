"""V2 Phase 5.2 -- The Ocean Cleanup "30 Cities" view: city shares of global emission,
Meijer 2021 vs v1 vs v2.

City footprint = circle of radius R km around the Natural Earth 10m populated-place point
(R = 15 primary, 30 sensitivity). An outfall belongs to a city if
  (a) radius:    the outfall itself lies within R, or
  (b) catchment: its river basin (HydroRIVERS MAIN_RIV) has a reach midpoint within R --
      so inland cities (Kuala Lumpur, Bangkok, Los Angeles) get the river that drains them.
Shares are fractions of each model's global total; they do not depend on the v2
median-vs-mean factor (a constant). City sets for the 8 announced cities are unioned
(no double counting) for the combined share.

Candidates: every NE place with POP_MAX >= 1 M not among the announced cities, ranked by
v2 share (overlapping metro areas are flagged, not merged).

Run after scripts/v2_phase5_ranking.py and scripts/era5_upstream_runoff.py (reach cache).
Outputs: results/v2/phase5_cities_{announced,candidates,summary}.csv
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
GDB = ROOT / 'data/raw/hydrorivers/HydroRIVERS_v10.gdb'
PLACES = ROOT / 'data/raw/natural_earth_10m/ne_10m_populated_places/ne_10m_populated_places.shp'
REACH_NPZ = ROOT / 'data/processed/v2/cache/hydrorivers_reach_attrs.npz'
MAINRIV_NPY = ROOT / 'data/processed/v2/cache/hydrorivers_main_riv.npy'
RES = ROOT / 'results/v2'
R_EARTH = 6371.0088
ANNOUNCED = [('Panama City', 'PAN'), ('Mumbai', 'IND'), ('Manila', 'PHL'), ('Montego Bay', 'JAM'),
             ('Jakarta', 'IDN'), ('Kuala Lumpur', 'MYS'), ('Bangkok', 'THA'), ('Los Angeles', 'USA')]
RADII = (15.0, 30.0)
MODELS = {'meijer': 'meijer_ton_yr', 'v1': 'v1_ton_yr', 'v2': 'v2_ton_yr'}


def xyz(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)])


def chord(km):
    return 2 * np.sin(km / R_EARTH / 2)


def main():
    rk = np.load(REACH_NPZ)
    if MAINRIV_NPY.exists():
        main_riv = np.load(MAINRIV_NPY)
    else:
        a = pyogrio.read_dataframe(GDB, layer='HydroRIVERS_v10', columns=['HYRIV_ID', 'MAIN_RIV'],
                                   read_geometry=False)
        assert (a['HYRIV_ID'].values == rk['HYRIV_ID']).all()
        main_riv = a['MAIN_RIV'].values.astype(np.int64)
        np.save(MAINRIV_NPY, main_riv)
    reach_tree = cKDTree(xyz(rk['x'], rk['y']))

    r = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv', index_col='outfall_idx')
    pos = pd.Series(np.arange(len(rk['HYRIV_ID'])), index=rk['HYRIV_ID'])
    k = pos.reindex(r['HYRIV_ID'].values).values
    r['MAIN_RIV'] = np.where(np.isnan(k), -1, main_riv[np.nan_to_num(k).astype(int)])
    r.loc[np.isnan(k), 'MAIN_RIV'] = -1
    out_tree = cKDTree(xyz(r['lon'].values, r['lat'].values))
    totals = {m: r[c].sum() for m, c in MODELS.items()}

    places = gpd.read_file(PLACES)
    places = places[['NAME', 'ADM0_A3', 'LATITUDE', 'LONGITUDE', 'POP_MAX']]

    def members(lon, lat, R):
        p = xyz(np.array([lon]), np.array([lat]))[0]
        rad = set(out_tree.query_ball_point(p, chord(R)))
        basins = set(main_riv[reach_tree.query_ball_point(p, chord(R))])
        cat = set(np.flatnonzero(r['MAIN_RIV'].isin(basins).values))
        return rad, cat

    def row(name, iso, lon, lat, pop, R):
        rad, cat = members(lon, lat, R)
        idx = np.array(sorted(rad | cat), dtype=int)
        d = dict(city=name, iso3=iso, pop_max=pop, radius_km=R, n_outfalls=len(idx),
                 n_radius_only=len(rad - cat), n_catchment=len(cat))
        for m, c in MODELS.items():
            v = r[c].values[idx]
            d[f'{m}_ton_yr'] = v.sum()
            d[f'{m}_share'] = v.sum() / totals[m]
            d[f'{m}_share_radius_only'] = r[c].values[sorted(rad)].sum() / totals[m] if rad else 0.0
        if len(idx):
            d['v2_ci_lo_sum'] = r['v2_ci_lo'].values[idx].sum()
            d['v2_ci_hi_sum'] = r['v2_ci_hi'].values[idx].sum()
            top = idx[np.argmax(r['v2_ton_yr'].values[idx])]
            d['top_outfall_idx'] = int(top)
            d['top_outfall_rank_v2'] = int(r['rank_v2'].values[top])
        return d, idx

    ann_rows, summ = [], []
    for R in RADII:
        union = set()
        for name, iso in ANNOUNCED:
            p = places[(places.NAME == name) & (places.ADM0_A3 == iso)].iloc[0]
            d, idx = row(name, iso, p.LONGITUDE, p.LATITUDE, p.POP_MAX, R)
            ann_rows.append(d)
            union |= set(idx)
        u = np.array(sorted(union))
        summ.append(dict(radius_km=R, n_outfalls=len(u),
                         **{f'{m}_share_8cities': r[c].values[u].sum() / totals[m] for m, c in MODELS.items()}))
    ann = pd.DataFrame(ann_rows)
    summ = pd.DataFrame(summ)

    # candidates: big cities, primary radius
    R0 = RADII[0]
    big = places[(places.POP_MAX >= 1_000_000)]
    ann_keys = set(ANNOUNCED)
    cand = []
    for p in big.itertuples():
        if (p.NAME, p.ADM0_A3) in ann_keys:
            continue
        d, idx = row(p.NAME, p.ADM0_A3, p.LONGITUDE, p.LATITUDE, p.POP_MAX, R0)
        if d['n_outfalls']:
            cand.append(d)
    cand = pd.DataFrame(cand).sort_values('v2_share', ascending=False).reset_index(drop=True)
    # flag overlap with a higher-ranked candidate or an announced city (same top outfall)
    ann_tops = set(ann.loc[ann.radius_km == R0, 'top_outfall_idx'].dropna().astype(int))
    seen = set(ann_tops)
    cand['overlaps'] = ''
    for i, t in cand['top_outfall_idx'].items():
        if t in seen:
            cand.loc[i, 'overlaps'] = 'shares top outfall with a city above / announced'
        seen.add(t)
    cand['rank_v2_city'] = np.arange(1, len(cand) + 1)
    cand['rank_meijer_city'] = cand['meijer_share'].rank(ascending=False, method='min').astype(int)

    RES.mkdir(parents=True, exist_ok=True)
    ann.to_csv(RES / 'phase5_cities_announced.csv', index=False)
    cand.to_csv(RES / 'phase5_cities_candidates.csv', index=False)
    summ.to_csv(RES / 'phase5_cities_summary.csv', index=False)

    pd.set_option('display.width', 220)
    cols = ['city', 'iso3', 'radius_km', 'n_outfalls', 'meijer_share', 'v1_share', 'v2_share',
            'v2_share_radius_only', 'top_outfall_rank_v2']
    print(ann[cols].assign(**{c: ann[c] * 100 for c in cols if c.endswith('share') or c.endswith('only')})
          .round(2).to_string(index=False))
    print('\n8 announced cities combined (% of global):')
    sp = summ.set_index('radius_km')
    print(sp.assign(**{c: sp[c] * 100 for c in sp.columns if 'share' in c}).round(2).to_string())
    print(f'\ncandidates (R={R0:.0f} km, non-overlapping, top 25 by v2 share, %):')
    c = cand[cand.overlaps == ''].head(25)
    print(c[['rank_v2_city', 'city', 'iso3', 'pop_max', 'meijer_share', 'v2_share', 'rank_meijer_city']]
          .assign(meijer_share=c.meijer_share * 100, v2_share=c.v2_share * 100).round(2).to_string(index=False))


if __name__ == '__main__':
    main()
