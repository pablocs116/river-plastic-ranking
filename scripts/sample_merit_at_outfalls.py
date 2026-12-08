#!/usr/bin/env python3
"""Sample MERIT .tif tiles at outfall locations and write CSV with elv/slp/upa values.

Usage:
  python scripts/sample_merit_at_outfalls.py \
    --merit-dir data/raw/merit_15s_filtered/15s \
    --outfalls river_outfalls.csv \
    --out csv/merit_extracted.csv

The script searches for .tif files under `--merit-dir/{var}/` for var in elv,slp,upa.
It will sample each tile only for outfalls that fall within the tile bounds.
"""
import argparse
from pathlib import Path
import pandas as pd
import numpy as np
import rasterio
from rasterio.windows import Window


def _snap(src, lon, lat, radius, reducer):
    """Value within `radius` px of (lon, lat) on valid (non-nodata) pixels.
    reducer='nearest': nearest valid pixel; 'max': the largest valid value (for upa this
    snaps a coastal outfall onto the river channel, not onto a tiny coastal catchment).
    Returns (value, distance_px); the window is clipped to the tile."""
    row, col = src.index(lon, lat)
    r0, c0 = max(0, row - radius), max(0, col - radius)
    win = Window(c0, r0, min(col + radius + 1, src.width) - c0, min(row + radius + 1, src.height) - r0)
    a = src.read(1, window=win).astype(np.float64)
    ok = np.isfinite(a) if src.nodata is None else (a != src.nodata) & np.isfinite(a)
    if not ok.any():
        return np.nan, np.nan
    rr, cc = np.indices(a.shape)
    d = np.hypot(rr - (row - r0), cc - (col - c0))
    ok &= d <= radius
    if not ok.any():
        return np.nan, np.nan
    if reducer == 'max':
        i = np.unravel_index(np.argmax(np.where(ok, a, -np.inf)), a.shape)
    else:
        i = np.unravel_index(np.argmin(np.where(ok, d, np.inf)), a.shape)
    return a[i], d[i]


def sample_var(var_dir, coords_df, snap_px=0, reducer='nearest'):
    values = np.full(len(coords_df), np.nan)
    dist = np.full(len(coords_df), np.nan)
    tif_files = sorted(Path(var_dir).glob('*.tif'))
    print(f"{var_dir.name}: found {len(tif_files)} .tif files")
    for tif in tif_files:
        try:
            with rasterio.open(tif) as src:
                bounds = src.bounds
                mask = (
                    (coords_df['lon'] >= bounds.left) & (coords_df['lon'] <= bounds.right) &
                    (coords_df['lat'] >= bounds.bottom) & (coords_df['lat'] <= bounds.top)
                )
                if mask.sum() == 0:
                    continue
                if snap_px > 0:
                    for idx in coords_df.index[mask]:
                        v, d = _snap(src, coords_df.at[idx, 'lon'], coords_df.at[idx, 'lat'],
                                     snap_px, reducer)
                        # outfalls on a tile edge are seen twice: keep the closer valid hit
                        if np.isfinite(v) and not d >= dist[idx]:
                            values[idx], dist[idx] = v, d
                    continue
                coords = list(zip(coords_df.loc[mask, 'lon'], coords_df.loc[mask, 'lat']))
                sampled = list(src.sample(coords))
                for idx, val in zip(coords_df.index[mask], sampled):
                    v = val[0]
                    if src.nodata is None or v != src.nodata:
                        values[idx] = v
                        dist[idx] = 0
        except Exception as e:
            print(f"Failed to read {tif}: {e}")
    return values, dist


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--merit-dir', required=True, help='Path to directory containing 15s/elv, 15s/slp, 15s/upa')
    p.add_argument('--outfalls', required=True, help='CSV with lon,lat columns (river_outfalls.csv)')
    p.add_argument('--out', required=True, help='Output CSV path')
    p.add_argument('--snap-px', type=int, default=0,
                   help='Search radius in pixels (15s ~ 460 m) for outfalls on nodata (coastal) '
                        'pixels: nearest valid pixel for elv/slp, max upstream area for upa. '
                        '0 (default) = exact pixel only, as in v1.')
    args = p.parse_args()

    merit_dir = Path(args.merit_dir)
    outfalls = Path(args.outfalls)
    out_csv = Path(args.out)

    df = pd.read_csv(outfalls)
    if not {'lon','lat'}.issubset(df.columns):
        raise SystemExit('Outfalls CSV must contain lon and lat columns')

    results, dists = {}, {}
    for var in ['elv','slp','upa']:
        var_dir = merit_dir / var
        if not var_dir.exists():
            print(f"Warning: {var_dir} does not exist — skipping {var}")
            results[var] = dists[var] = np.full(len(df), np.nan)
            continue
        results[var], dists[var] = sample_var(var_dir, df, args.snap_px,
                                              'max' if var == 'upa' else 'nearest')

    out = pd.DataFrame({
        'lon': df['lon'],
        'lat': df['lat'],
        'elevation_m': results['elv'],
        'slope_pct': results['slp'],
        'upstream_area_km2_merit': results['upa'],
    })
    if args.snap_px > 0:
        out['elv_snap_px'] = dists['elv']
        out['upa_snap_px'] = dists['upa']
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_csv, index=False)
    print(f"Saved sampled values to {out_csv}")
