"""V3 phase L3: match each observation site to HydroRIVERS and to Meijer 2021 outfalls.

For every observation with coordinates:
1. Snap to a HydroRIVERS reach: among reaches whose midpoint is within SNAP_KM, take the one with
   the largest upstream area (the main stem at a bridge / trap).
2. Follow NEXT_DOWN to the outlet reach (NEXT_DOWN == 0).
3. Meijer outfalls: those whose HydroRIVERS reach (data/processed/hydrorivers_at_outfalls.csv) is the
   outlet reach, plus any outfall within DELTA_KM of the outlet reach midpoint (deltas, distributaries).
   The outlet's own outfall(s) give the model value; others are listed as 'delta_outfalls'.
4. upstream_area_frac = UPLAND at site / UPLAND at outlet: crude share of the outfall's basin that is
   upstream of an inland site (Meijer's emission is not resolved along the river).
Sites where a reach with >= 5x the upstream area lies within WIDE_KM (big rivers have long reaches whose
midpoints can be > SNAP_KM from a bridge) are flagged 'larger_river_nearby'; the decision per site is in
data/reference/v3/site_match_overrides.csv: 'default_confirmed', 'largest_within_15km',
'outfall:<idx>' (force a Meijer outfall, e.g. v2's curated match) or 'exclude'.
Output: data/reference/v3/site_matches.csv (one row per obs_id).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
SNAP_KM = 5.0
DELTA_KM = 25.0
WIDE_KM = 15.0


def hav_km(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(a))


def main():
    obs = pd.read_csv(ROOT / 'data/reference/v3/observations.csv')
    z = np.load(ROOT / 'data/processed/v2/cache/hydrorivers_reach_attrs.npz')
    hid, nxt, up, dd = z['HYRIV_ID'], z['NEXT_DOWN'], z['UPLAND_SKM'], z['DIST_DN_KM']
    x, y = z['x'].astype(float), z['y'].astype(float)
    pos = pd.Series(np.arange(len(hid)), index=hid)
    rk = pd.read_csv(ROOT / 'data/processed/v2/ranking_v2.csv', index_col='outfall_idx')
    sites = obs.dropna(subset=['site_lat', 'site_lon']).drop_duplicates(['site_lat', 'site_lon'])
    ov_f = ROOT / 'data/reference/v3/site_match_overrides.csv'
    ov = pd.read_csv(ov_f) if ov_f.exists() else pd.DataFrame(columns=['site_lat', 'site_lon', 'rule', 'reason'])
    ov = {(round(a, 5), round(b, 5)): (r, why) for a, b, r, why in ov[['site_lat', 'site_lon', 'rule', 'reason']].values}
    cache = {}
    for _, s in sites.iterrows():
        la, lo = float(s.site_lat), float(s.site_lon)
        box = (np.abs(y - la) < 0.2) & (np.abs(x - lo) < 0.2 / max(np.cos(np.radians(la)), 0.2))
        idx = np.where(box)[0]
        d = hav_km(lo, la, x[idx], y[idx])
        near, wide = idx[d <= SNAP_KM], idx[d <= WIDE_KM]
        rule, why = ov.get((round(la, 5), round(lo, 5)), ('default', ''))
        if rule.startswith('exclude'):
            cache[(la, lo)] = dict(match_status='excluded', match_note=why)
            continue
        if len(near) == 0 and rule != 'largest_within_15km':
            cache[(la, lo)] = dict(match_status='no_reach_within_5km')
            continue
        flag = ''
        if rule == 'largest_within_15km':
            i = wide[np.argmax(up[wide])]
        else:
            i = near[np.argmax(up[near])]
            if rule == 'default' and len(wide) and up[wide].max() >= 5 * up[i]:
                flag = 'larger_river_nearby'
        j, steps = i, 0
        while nxt[j] != 0 and steps < 100000:
            j = pos[nxt[j]]; steps += 1
        out_id = hid[j]
        own = rk.index[rk.HYRIV_ID == out_id]
        if rule.startswith('outfall:'):
            own = pd.Index([int(rule.split(':')[1])])
            j = pos[rk.loc[own[0], 'HYRIV_ID']] if rk.loc[own[0], 'HYRIV_ID'] in pos.index else j
        dk = hav_km(x[j], y[j], rk.lon.values, rk.lat.values)
        delta = rk.index[(dk <= DELTA_KM) & ~rk.index.isin(own)]
        r = dict(match_status=flag or ('ok' if len(own) else 'outlet_reach_has_no_meijer_outfall'),
                 match_rule=rule, match_note=why,
                 site_HYRIV_ID=hid[i], site_upland_km2=float(up[i]), site_dist_to_mouth_km=float(dd[i]),
                 snap_km=float(hav_km(lo, la, x[i], y[i])), outlet_HYRIV_ID=out_id, outlet_upland_km2=float(up[j]),
                 upstream_area_frac=float(up[i] / up[j]) if up[j] > 0 else np.nan,
                 outfall_idx=';'.join(map(str, own)), n_outfalls=len(own),
                 meijer_ton_yr=rk.loc[own, 'meijer_ton_yr'].sum() if len(own) else np.nan,
                 E_plastic_only=rk.loc[own, 'E_plastic_only'].sum() if len(own) else np.nan,
                 v2_ton_yr=rk.loc[own, 'v2_ton_yr'].sum() if len(own) else np.nan,
                 outfall_country=';'.join(sorted(set(rk.loc[own, 'country_iso']))) if len(own) else '',
                 delta_outfalls_25km=len(delta),
                 delta_meijer_ton_yr=rk.loc[delta, 'meijer_ton_yr'].sum())
        cache[(la, lo)] = r
    rows = []
    for _, o in obs.iterrows():
        r = dict(obs_id=o.obs_id, river=o.river, country=o.country)
        if pd.isna(o.site_lat):
            r['match_status'] = 'no_coordinates'
        else:
            r.update(cache[(float(o.site_lat), float(o.site_lon))])
        rows.append(r)
    m = pd.DataFrame(rows)
    m.to_csv(ROOT / 'data/reference/v3/site_matches.csv', index=False)
    pd.set_option('display.width', 250)
    print(m.match_status.value_counts().to_string())
    cols = ['obs_id', 'river', 'site_upland_km2', 'site_dist_to_mouth_km', 'upstream_area_frac', 'n_outfalls',
            'outfall_country', 'meijer_ton_yr', 'delta_outfalls_25km']
    print(m[m.match_status == 'ok'].drop_duplicates('river')[cols].round(2).to_string(index=False))
    print(m[~m.match_status.isin(['ok'])].drop_duplicates(['river', 'match_status'])[['obs_id', 'river', 'match_status', 'site_upland_km2']].to_string(index=False))


if __name__ == '__main__':
    main()
