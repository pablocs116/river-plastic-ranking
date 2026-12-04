"""V2 Phase 1.2/1.3 -- match Meijer 2021 Table S3 observations to outfalls BY LOCATION.

Replaces the v1 value-based match (scripts/build_observed_flux_s3.py), which
put 0/66 observations in their own country.

Rules
- site_type 'river'  : match the curated site (data/reference/s3_observation_sites.csv)
  to one outfall, always within MAX_KM and in the S3 country:
    1. 'location+s3_value' (high confidence): for rows whose S3 modelled value
       is directly comparable to a Meijer outfall value (s3_group 'annual', or
       a complete 12-month series), the outfall within MAX_KM whose Meijer
       value is within ANCHOR_REL of the S3 model. This identifies Meijer's own
       outfall; location is still the constraint (v1 used value alone).
    2. 'location+upland' (medium): candidates within SNAP_KM -> largest
       HydroRIVERS upstream area. Distributary outlets of one reach share an
       upstream area; ties go to the largest Meijer emission (main channel).
    3. 'nearest' (low): nearest outfall within MAX_KM.
  Repeat campaigns on the same river (e.g. 'Chao Phraya Nov') take their
  parent site's outfall by design.
- site_type 'region' : sum of all outfalls whose NE-10m admin-1 unit is the
  prefecture (point-in-polygon, or nearest admin-1 within 50 km).
- site_type 'inland' : canals far from the coast; no outfall represents them.
  Kept with match_method='not_matchable'.

Assertions (fail loudly): country of every matched outfall == S3 country;
river distance <= MAX_KM; no two distinct river sites share an outfall;
every region has >= 1 outfall.

Outputs
- data/processed/v2/observed_flux_matched_v2.csv     one row per observation
- data/processed/v2/observed_flux_members_v2.csv     (name, outfall_idx) membership
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data.meijer_s3 import load_s3_table  # noqa: E402
from src.v2.geo import haversine_km, outfall_admin  # noqa: E402

SNAP_KM = 5.0
ANCHOR_REL = 0.05
MAX_KM = 25.0
SITES = ROOT / 'data/reference/s3_observation_sites.csv'
OUT = ROOT / 'data/processed/v2'
# repeat campaigns that intentionally share a site's outfall
SAME_SITE = {'Chao Phraya Nov': 'Chao Phraya'}
LOW_CONFIDENCE = {'Saigon'}  # measured ~30 km upstream on one branch (see site notes)


def main():
    s3 = load_s3_table()
    sites = pd.read_csv(SITES)
    assert set(s3.name) == set(sites.name), set(s3.name) ^ set(sites.name)
    df = s3.merge(sites.drop(columns='country'), on='name', how='left', validate='1:1')
    assert (s3.set_index('name').country == sites.set_index('name').country).all()

    adm = outfall_admin()
    fm = pd.read_csv(ROOT / 'data/processed/feature_matrix_v1.csv', usecols=['UPLAND_SKM', 'DIS_AV_CMS'])
    adm['upland_km2'] = fm['UPLAND_SKM'].values
    adm['discharge_cms'] = fm['DIS_AV_CMS'].values

    rows, members = [], []
    for _, r in df.iterrows():
        rec = dict(name=r['name'], country=r['country'], site_type=r['site_type'],
                   site_lat=r['lat'], site_lon=r['lon'],
                   obs_annual=r['obs_annual'], model_annual_s3=r['model_annual'], n_months=r['n_months'],
                   s3_group=r['s3_group'])
        if r['site_type'] == 'river':
            d = haversine_km(r['lon'], r['lat'], adm['lon'].values, adm['lat'].values)
            same_c = (adm['iso3'] == r['country']).values
            comparable = r['s3_group'] == 'annual' or r['n_months'] == 12
            rel = np.abs(adm['meijer_ton_yr'].values - r['model_annual']) / r['model_annual']
            anchor = np.where((d <= MAX_KM) & same_c & (rel <= ANCHOR_REL))[0] if comparable else []
            near = np.where((d <= SNAP_KM) & same_c)[0]
            if len(anchor):
                pick = anchor[np.argmin(rel[anchor])]
                method, conf = 'location+s3_value', 'high'
            elif len(near):
                up = np.nan_to_num(adm['upland_km2'].values[near], nan=-1)
                top = near[up == up.max()]
                pick = top[np.argmax(adm['meijer_ton_yr'].values[top])]
                method, conf = 'location+upland', 'medium'
            else:
                pick = int(np.argmin(np.where(same_c, d, np.inf)))
                method, conf = 'nearest', 'low'
            if r['name'] in LOW_CONFIDENCE:
                conf = 'low'
            o = adm.iloc[pick]
            rec.update(match_method=method, match_confidence=conf, match_distance_km=d[pick], n_outfalls=1,
                       outfall_idx=int(adm.index[pick]), outfall_lon=o['lon'], outfall_lat=o['lat'],
                       outfall_iso3=o['iso3'], meijer_ton_yr=o['meijer_ton_yr'],
                       upland_km2=o['upland_km2'], discharge_cms=o['discharge_cms'])
            members.append((r['name'], int(adm.index[pick])))
        elif r['site_type'] == 'region':
            m = adm[(adm['admin1_iso3'] == r['country']) & (adm['admin1'] == r['name'])]
            rec.update(match_method='admin1_sum', match_confidence='high', match_distance_km=m['admin1_dist_km'].max(),
                       n_outfalls=len(m), outfall_idx=np.nan,
                       outfall_lon=np.nan, outfall_lat=np.nan,
                       outfall_iso3=';'.join(sorted(m['iso3'].dropna().unique())),
                       meijer_ton_yr=m['meijer_ton_yr'].sum(),
                       upland_km2=m['upland_km2'].sum(), discharge_cms=m['discharge_cms'].sum())
            members += [(r['name'], int(i)) for i in m.index]
        else:
            rec.update(match_method='not_matchable', match_confidence='none', match_distance_km=np.nan, n_outfalls=0,
                       outfall_idx=np.nan, meijer_ton_yr=np.nan)
        rows.append(rec)

    res = pd.DataFrame(rows)
    # repeat campaigns take the parent site's outfall
    match_cols = ['match_method', 'match_confidence', 'match_distance_km', 'n_outfalls', 'outfall_idx',
                  'outfall_lon', 'outfall_lat', 'outfall_iso3', 'meijer_ton_yr', 'upland_km2', 'discharge_cms']
    for child, parent in SAME_SITE.items():
        res.loc[res.name == child, match_cols] = res.loc[res.name == parent, match_cols].values
        res.loc[res.name == child, 'match_method'] = 'same_site:' + parent
    members = [(n, i) for n, i in members if n not in SAME_SITE]
    members += [(c, int(res.loc[res.name == p, 'outfall_idx'].iloc[0])) for c, p in SAME_SITE.items()]
    res['ratio_outfall_vs_s3_model'] = res['meijer_ton_yr'] / res['model_annual_s3']
    mem = pd.DataFrame(members, columns=['name', 'outfall_idx'])

    # ---------------- match report ----------------
    pd.set_option('display.width', 200)
    print('MATCH REPORT')
    print(res['match_method'].value_counts().to_string(), '\n')
    riv = res[res.site_type == 'river']
    print(riv[['name', 'country', 'outfall_iso3', 'match_method', 'match_confidence', 'match_distance_km', 'outfall_idx',
               'upland_km2', 'meijer_ton_yr', 'model_annual_s3', 'ratio_outfall_vs_s3_model']]
          .round(2).to_string(index=False), '\n')
    reg = res[res.site_type == 'region']
    print(reg[['name', 'outfall_iso3', 'n_outfalls', 'match_distance_km', 'meijer_ton_yr',
               'model_annual_s3', 'ratio_outfall_vs_s3_model']].round(2).to_string(index=False), '\n')
    lr = np.log10(res['ratio_outfall_vs_s3_model'].dropna())
    print(f'log10(outfall Meijer / S3 model): median {lr.median():+.2f}, '
          f'|.|<0.3 (within 2x) for {(lr.abs() < 0.3).sum()}/{len(lr)}')
    print('Not matchable:', ', '.join(res.loc[res.match_method == 'not_matchable', 'name']), '\n')

    # ---------------- assertions ----------------
    errs = []
    matched = res[res.match_method != 'not_matchable']
    bad_c = matched[matched['outfall_iso3'] != matched['country']]
    if len(bad_c):
        errs.append(f'country mismatch: {bad_c[["name", "country", "outfall_iso3"]].values.tolist()}')
    far = riv[riv['match_distance_km'] > MAX_KM]
    if len(far):
        errs.append(f'river sites > {MAX_KM} km: {far[["name", "match_distance_km"]].round(1).values.tolist()}')
    site_key = riv['name'].map(lambda n: SAME_SITE.get(n, n))
    shared = riv.assign(site=site_key).groupby('outfall_idx')['site'].nunique()
    if (shared > 1).any():
        dup = riv[riv.outfall_idx.isin(shared[shared > 1].index)]
        errs.append(f'distinct sites share an outfall: {dup[["name", "outfall_idx"]].values.tolist()}')
    empty = reg[reg.n_outfalls == 0]
    if len(empty):
        errs.append(f'regions with no outfalls: {empty.name.tolist()}')
    if errs:
        raise AssertionError('\n'.join(errs))
    print('All Phase 1.3 assertions passed.')

    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / 'observed_flux_matched_v2.csv', index=False)
    mem.to_csv(OUT / 'observed_flux_members_v2.csv', index=False)
    print(f'Saved {len(res)} observations, {len(mem)} memberships -> {OUT}')


if __name__ == '__main__':
    main()
