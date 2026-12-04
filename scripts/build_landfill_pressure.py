"""V2 Phase 4.1 -- upstream landfill pressure per outfall (OSM landuse=landfill, ODbL).

1. Snap every OSM landfill polygon to its nearest HydroRIVERS reach within SNAP_KM
   (edge-to-line distance; tiled reads so memory stays bounded).
2. For each outfall (its reach from data/processed/hydrorivers_at_outfalls.csv), take the
   landfills in the same basin (MAIN_RIV) that sit upstream of it
   (DIST_DN_KM of landfill reach >= DIST_DN_KM of outfall reach) and sum
       LP_L = sum(area_km2 * exp(-along_km / L)),  along_km = DIST_DN difference
   for several decay lengths L (inf = no decay).

Primary covariate chosen a priori: snap 3 km, L = inf (plain upstream landfill area).
Others are sensitivity checks. Output: data/processed/v2/landfill_pressure_outfalls.csv
(row order = Meijer outfalls) and data/processed/v2/landfills_snapped.csv.

Run after scripts/download_osm_landfills.py.
"""
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio

ROOT = Path(__file__).resolve().parents[1]
GDB = ROOT / 'data/raw/hydrorivers/HydroRIVERS_v10.gdb'
LAYER = 'HydroRIVERS_v10'
LANDFILLS = ROOT / 'data/raw/osm/landfills_osm.gpkg'
OUT = ROOT / 'data/processed/v2'
SNAP_KMS = (1.0, 3.0, 5.0)
DECAY_KMS = (50.0, 200.0, 1000.0, np.inf)
TILE = 10.0
MARGIN = 0.1  # deg; > max snap distance (5 km)


def snap_landfills(lf: gpd.GeoDataFrame) -> pd.DataFrame:
    """Nearest reach (within max(SNAP_KMS)) for each landfill polygon."""
    cx, cy = lf.geometry.centroid.x.values, lf.geometry.centroid.y.values
    res = []
    for x0 in np.arange(-180, 180, TILE):
        for y0 in np.arange(-60, 90, TILE):
            m = (cx >= x0) & (cx < x0 + TILE) & (cy >= y0) & (cy < y0 + TILE)
            if not m.any():
                continue
            sub = lf[m]
            minx, miny, maxx, maxy = sub.total_bounds
            reaches = pyogrio.read_dataframe(
                GDB, layer=LAYER, columns=['HYRIV_ID', 'MAIN_RIV', 'DIST_DN_KM', 'ORD_STRA'],
                bbox=(minx - MARGIN, miny - MARGIN, maxx + MARGIN, maxy + MARGIN))
            if reaches.empty:
                continue
            # metric distances: web mercator scaled by cos(lat) of the landfill
            sub_m, rch_m = sub.to_crs(3857), reaches.to_crs(3857)
            scale = 1 / np.cos(np.radians(sub.geometry.centroid.y.values))
            j = gpd.sjoin_nearest(sub_m[['geometry']], rch_m, how='left', distance_col='d_merc',
                                  max_distance=max(SNAP_KMS) * 1000 * scale.max())
            j = j[~j.index.duplicated(keep='first')]
            j['dist_km'] = j['d_merc'] / 1000 / pd.Series(scale, index=sub.index).loc[j.index]
            res.append(j.drop(columns=['geometry', 'index_right', 'd_merc'], errors='ignore'))
            print(f'tile {x0:+.0f},{y0:+.0f}: {m.sum():,} landfills, {len(reaches):,} reaches, '
                  f'snapped {j["dist_km"].le(max(SNAP_KMS)).sum():,}', flush=True)
    s = pd.concat(res)
    return lf.drop(columns='geometry').join(s)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    lf = gpd.read_file(LANDFILLS)
    lf = lf[lf['area_m2'] > 0].reset_index(drop=True)
    print(f'landfills: {len(lf):,}, total area {lf.area_m2.sum() / 1e6:,.0f} km2')
    snapped = snap_landfills(lf)
    snapped['area_km2'] = snapped['area_m2'] / 1e6
    snapped.to_csv(OUT / 'landfills_snapped.csv', index=False)

    # outfall reaches -> basin + distance to sink
    attrs = pyogrio.read_dataframe(GDB, layer=LAYER, columns=['HYRIV_ID', 'MAIN_RIV', 'DIST_DN_KM'],
                                   read_geometry=False).set_index('HYRIV_ID')
    of = pd.read_csv(ROOT / 'data/processed/hydrorivers_at_outfalls.csv', usecols=['HYRIV_ID'])
    of = of.join(attrs, on='HYRIV_ID')
    of.index.name = 'outfall_idx'
    print(f'outfalls with a reach: {of.MAIN_RIV.notna().sum():,}/{len(of):,}')

    out = pd.DataFrame(index=of.index)
    out['MAIN_RIV'], out['DIST_DN_KM'] = of['MAIN_RIV'], of['DIST_DN_KM']
    for snap in SNAP_KMS:
        s = snapped[snapped['dist_km'] <= snap][['MAIN_RIV', 'DIST_DN_KM', 'area_km2']].dropna()
        s = s.rename(columns={'DIST_DN_KM': 'lf_dn'})
        m = of.reset_index().merge(s, on='MAIN_RIV', how='inner')
        m = m[m['lf_dn'] >= m['DIST_DN_KM'] - 1e-6]
        m['along'] = m['lf_dn'] - m['DIST_DN_KM']
        tag = f's{snap:g}'
        out[f'lf_n_{tag}'] = m.groupby('outfall_idx').size().reindex(out.index).fillna(0)
        for L in DECAY_KMS:
            w = np.exp(-m['along'] / L) if np.isfinite(L) else 1.0
            col = f'lf_km2_{tag}_L{"inf" if not np.isfinite(L) else int(L)}'
            out[col] = (m['area_km2'] * w).groupby(m['outfall_idx']).sum().reindex(out.index).fillna(0)
    out.to_csv(OUT / 'landfill_pressure_outfalls.csv')
    prim = out['lf_km2_s3_Linf']
    print(f'outfalls with upstream landfill (3 km, no decay): {(prim > 0).sum():,}; '
          f'median among them {prim[prim > 0].median():.3f} km2')
    print(f'Motagua outfall 28545: {out.loc[28545].round(3).to_dict()}')


if __name__ == '__main__':
    main()
