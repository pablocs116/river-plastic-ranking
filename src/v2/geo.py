"""Outfall geography for v2: country (ISO3) and admin-1 unit from Natural Earth 10m.

Outfalls sit on the coastline, so many fall just outside land polygons. Each
outfall gets point-in-polygon first; failing that, the nearest polygon within
`max_km` (true great-circle distance to the polygon boundary).

Cached to data/processed/v2/outfall_admin_ne10m.csv (row order = Meijer
shapefile = river_outfalls.csv = feature_matrix_v1.csv).
"""
from __future__ import annotations

import unicodedata
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.ops import nearest_points

ROOT = Path(__file__).resolve().parents[2]
NE10 = ROOT / 'data/raw/natural_earth_10m'
ADM0 = NE10 / 'ne_10m_admin_0_countries/ne_10m_admin_0_countries.shp'
ADM1 = NE10 / 'ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces.shp'
MEIJER_SHP = ROOT / 'data/raw/meijer2021/Meijer2021_midpoint_emissions.shp'
CACHE = ROOT / 'data/processed/v2/outfall_admin_ne10m.csv'


def ascii_name(s: str) -> str:
    """'Hokkaidō' -> 'Hokkaido' (strip diacritics)."""
    return unicodedata.normalize('NFKD', str(s)).encode('ascii', 'ignore').decode()


def haversine_km(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0088 * 2 * np.arcsin(np.sqrt(a))


def load_outfalls() -> gpd.GeoDataFrame:
    """Meijer 2021 outfalls with their modelled emission (t/yr), index = outfall_idx."""
    g = gpd.read_file(MEIJER_SHP)
    g = g.rename(columns={'dots_exten': 'meijer_ton_yr'})
    g['lon'], g['lat'] = g.geometry.x, g.geometry.y
    g.index.name = 'outfall_idx'
    return g


def _assign(points: gpd.GeoDataFrame, polys: gpd.GeoDataFrame, cols: list[str], max_km: float) -> pd.DataFrame:
    """Point-in-polygon, then nearest polygon within max_km. Returns cols + dist_km + method."""
    pip = gpd.sjoin(points[['geometry']], polys[cols + ['geometry']], how='left', predicate='within')
    pip = pip[~pip.index.duplicated(keep='first')]
    out = pip[cols].copy()
    out['dist_km'] = np.where(out[cols[0]].notna(), 0.0, np.nan)
    out['method'] = np.where(out[cols[0]].notna(), 'within', None)

    miss = out.index[out[cols[0]].isna()]
    if len(miss):
        pm = points.loc[miss, ['geometry']].to_crs(3857)
        near = gpd.sjoin_nearest(pm, polys[cols + ['geometry']].to_crs(3857), how='left')
        near = near[~near.index.duplicated(keep='first')]
        # exact great-circle distance to the chosen polygon
        d = []
        for i, r in near.iterrows():
            poly = polys.geometry.iloc[int(r['index_right'])]
            p = points.geometry.loc[i]
            q = nearest_points(p, poly)[1]
            d.append(haversine_km(p.x, p.y, q.x, q.y))
        near['dist_km'] = d
        ok = near['dist_km'] <= max_km
        for c in cols:
            out.loc[near.index[ok], c] = near.loc[ok, c]
        out.loc[near.index, 'dist_km'] = near['dist_km']
        out.loc[near.index[ok], 'method'] = 'nearest'
        out.loc[near.index[~ok], 'method'] = 'unassigned'
    return out


def outfall_admin(refresh: bool = False, max_km: float = 50.0) -> pd.DataFrame:
    """Country + admin-1 for every outfall (cached)."""
    if CACHE.exists() and not refresh:
        return pd.read_csv(CACHE, index_col='outfall_idx')

    pts = load_outfalls()
    adm0 = gpd.read_file(ADM0)
    adm0['iso3'] = np.where(adm0['ISO_A3_EH'] != '-99', adm0['ISO_A3_EH'], adm0['ADM0_A3'])
    adm0 = adm0.reset_index(drop=True)
    adm1 = gpd.read_file(ADM1)
    adm1['admin1'] = adm1['name'].map(ascii_name)
    adm1 = adm1.rename(columns={'adm0_a3': 'admin1_iso3'}).reset_index(drop=True)

    c0 = _assign(pts, adm0, ['iso3'], max_km).rename(
        columns={'dist_km': 'country_dist_km', 'method': 'country_method'})
    c1 = _assign(pts, adm1, ['admin1', 'admin1_iso3'], max_km).rename(
        columns={'dist_km': 'admin1_dist_km', 'method': 'admin1_method'})

    df = pd.concat([pts[['lon', 'lat', 'meijer_ton_yr']], c0, c1], axis=1)
    df.index.name = 'outfall_idx'
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CACHE)
    return df


if __name__ == '__main__':
    d = outfall_admin(refresh=True)
    print(d['country_method'].value_counts(dropna=False).to_string())
    print(d['admin1_method'].value_counts(dropna=False).to_string())
    print(f"country assigned: {d['iso3'].notna().sum():,}/{len(d):,}")
