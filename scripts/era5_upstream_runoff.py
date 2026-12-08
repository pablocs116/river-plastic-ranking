"""V2 Phase 3.5 -- ERA5-Land runoff 2015-2025, aggregated over each outfall's upstream catchment.

Units: ERA5-Land *monthly averaged* accumulated fields (ro, sro, ssro) are the mean DAILY
accumulation in metres (m/day), not m/month. v1 multiplied by 12 and got ~30x too little
runoff ("unit mismatch", DEV_NOTES); the right conversion is sum_m(ro_m * days_m) * 1000 mm/yr.

1. Annual runoff grids 2015..2025 (mm/yr, 0.1 deg). Ocean cells (NaN) are filled with the
   nearest land cell, so coastal reach midpoints never sample NaN.
2. Every HydroRIVERS reach (8.5 M) gets the runoff of the cell under its midpoint; local
   volume = runoff * CATCH_SKM.
3. Accumulate volume and area downstream along NEXT_DOWN (reaches processed in decreasing
   DIST_DN_KM, so every tributary is finished before its receiver).
4. Per outfall reach: upstream area-weighted mean runoff = acc_volume / acc_area, per year
   and 2015-2025 mean, plus the outfall-pixel value (v1 approach) for comparison.

Checks printed: acc_area vs UPLAND_SKM, and upstream runoff vs HydroRIVERS long-term
discharge (DIS_AV_CMS / UPLAND_SKM, WaterGAP 1971-2000) at the outfalls.

Output: data/processed/v2/era5_runoff_outfalls.csv (row order = Meijer outfalls,
index outfall_idx). Caches: data/processed/v2/cache/era5_annual_runoff_mm.npy,
data/processed/v2/cache/hydrorivers_reach_attrs.npz.

Run:  .river-env/bin/python scripts/era5_upstream_runoff.py
"""
import calendar
from pathlib import Path

import netCDF4 as nc
import numpy as np
import pandas as pd
import pyogrio
import shapely
from scipy import ndimage, stats

ROOT = Path(__file__).resolve().parents[1]
NC = ROOT / 'data/raw/era5/era5_land_monthly_runoff_2015_2025.nc'
GDB = ROOT / 'data/raw/hydrorivers/HydroRIVERS_v10.gdb'
LAYER = 'HydroRIVERS_v10'
OUT = ROOT / 'data/processed/v2'
CACHE = OUT / 'cache'
YEARS = list(range(2015, 2026))
CHUNK = 500_000


def annual_grids():
    f = CACHE / 'era5_annual_runoff_mm.npy'
    if f.exists():
        return np.load(f, mmap_mode='r')
    d = nc.Dataset(NC)
    t = nc.num2date(d['valid_time'][:], d['valid_time'].units)
    lat, lon = d['latitude'][:], d['longitude'][:]
    assert np.allclose(np.diff(lat), -0.1) and np.allclose(np.diff(lon), 0.1) and lon[0] == 0
    g = np.zeros((len(YEARS), len(lat), len(lon)), np.float32)
    nmon = np.zeros(len(YEARS), int)
    for i, ti in enumerate(t):
        if ti.year not in YEARS:
            continue
        y = YEARS.index(ti.year)
        days = calendar.monthrange(ti.year, ti.month)[1]
        g[y] += np.ma.filled(d['ro'][i].astype(np.float32), np.nan) * days * 1000.0
        nmon[y] += 1
    assert (nmon == 12).all(), f'incomplete years: {dict(zip(YEARS, nmon))}'
    print('months per year:', dict(zip(YEARS, nmon)))
    land = np.isfinite(g[0])
    print(f'land cells {land.mean():.1%}; global land mean '
          f'{np.nanmean(g.mean(0)[land]):.0f} mm/yr (unweighted)')
    _, (ri, ci) = ndimage.distance_transform_edt(~land, return_indices=True)
    g = g[:, ri, ci]  # nearest-land fill
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(f, g)
    return g


def reach_attrs():
    f = CACHE / 'hydrorivers_reach_attrs.npz'
    if f.exists():
        return pd.DataFrame(dict(np.load(f)))
    n = pyogrio.read_info(GDB, layer=LAYER)['features']
    parts = []
    for skip in range(0, n, CHUNK):
        df = pyogrio.read_dataframe(
            GDB, layer=LAYER, skip_features=skip, max_features=CHUNK,
            columns=['HYRIV_ID', 'NEXT_DOWN', 'DIST_DN_KM', 'CATCH_SKM', 'UPLAND_SKM'])
        mid = shapely.line_interpolate_point(np.asarray(df.geometry), 0.5, normalized=True)
        parts.append(pd.DataFrame({
            'HYRIV_ID': df.HYRIV_ID.astype(np.int64), 'NEXT_DOWN': df.NEXT_DOWN.astype(np.int64),
            'DIST_DN_KM': df.DIST_DN_KM.astype(np.float32), 'CATCH_SKM': df.CATCH_SKM.astype(np.float32),
            'UPLAND_SKM': df.UPLAND_SKM.astype(np.float32),
            'x': shapely.get_x(mid).astype(np.float32), 'y': shapely.get_y(mid).astype(np.float32)}))
        print(f'  reaches {skip + len(df):,}/{n:,}', flush=True)
    a = pd.concat(parts, ignore_index=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez(f, **{k: a[k].values for k in a.columns})
    return a


def cell(lon, lat):
    r = np.clip(np.rint((90.0 - lat) / 0.1).astype(int), 0, 1800)
    c = np.rint(np.mod(lon, 360.0) / 0.1).astype(int) % 3600
    return r, c


def main():
    g = annual_grids()
    a = reach_attrs()
    print(f'reaches: {len(a):,}')

    r, c = cell(a.x.values, a.y.values)
    ro = np.asarray(g[:, r, c]).T.astype(np.float64)  # (n_reach, n_year) mm/yr
    area = a.CATCH_SKM.values.astype(np.float64)
    acc = np.column_stack([ro * area[:, None], area])  # volumes per year, then area

    pos = pd.Series(np.arange(len(a)), index=a.HYRIV_ID.values)
    down = pos.reindex(a.NEXT_DOWN.values).fillna(-1).astype(np.int64).values
    for i in np.argsort(-a.DIST_DN_KM.values, kind='stable'):
        j = down[i]
        if j >= 0:
            acc[j] += acc[i]

    of = pd.read_csv(ROOT / 'data/processed/hydrorivers_at_outfalls.csv',
                     usecols=['lon', 'lat', 'HYRIV_ID', 'UPLAND_SKM', 'DIS_AV_CMS'])
    k = pos.reindex(of.HYRIV_ID.values).values
    ok = ~np.isnan(k)
    k = np.where(ok, k, 0).astype(int)
    up = acc[k, :-1] / acc[k, -1:]
    up[~ok] = np.nan
    out = pd.DataFrame(up, columns=[f'ro_up_{y}' for y in YEARS])
    out.insert(0, 'ro_up_mm_yr', up.mean(1))
    out.insert(1, 'ro_up_cv_interannual', up.std(1) / up.mean(1))
    out['up_area_km2'] = np.where(ok, acc[k, -1], np.nan)
    ro_r, ro_c = cell(of.lon.values, of.lat.values)
    out['ro_pixel_mm_yr'] = np.asarray(g[:, ro_r, ro_c]).mean(0)
    out.index.name = 'outfall_idx'
    out.to_csv(OUT / 'era5_runoff_outfalls.csv')
    print(f'wrote {OUT / "era5_runoff_outfalls.csv"}: {ok.sum():,}/{len(of):,} outfalls with upstream value')

    # --- checks
    ratio = out.up_area_km2 / of.UPLAND_SKM
    print(f'acc_area / UPLAND_SKM: median {ratio.median():.4f}, '
          f'within 1%: {(ratio.sub(1).abs() < 0.01).mean():.1%}')
    q_ro = of.DIS_AV_CMS * 365.25 * 86400 / (of.UPLAND_SKM * 1e6) * 1000  # mm/yr
    m = ok & (q_ro > 0) & (out.ro_up_mm_yr > 0)
    for col in ['ro_up_mm_yr', 'ro_pixel_mm_yr']:
        mm = m & (out[col] > 0)
        rho = stats.spearmanr(out.loc[mm, col], q_ro[mm])[0]
        lr = np.log10(out.loc[mm, col] / q_ro[mm])
        print(f'{col:15s} vs HydroRIVERS-implied runoff: Spearman {rho:.2f}, '
              f'median log-ratio {lr.median():+.2f} dex, within x2 {(lr.abs() < np.log10(2)).mean():.0%}')
    big = m & (of.UPLAND_SKM > 1e5)
    print(f'large basins (>1e5 km2, n={big.sum()}):')
    print(pd.DataFrame({'upland_km2': of.UPLAND_SKM[big], 'era5_up': out.ro_up_mm_yr[big],
                        'era5_pixel': out.ro_pixel_mm_yr[big], 'hydrorivers': q_ro[big]})
          .sort_values('upland_km2', ascending=False).head(12).round(0).to_string())


if __name__ == '__main__':
    main()
