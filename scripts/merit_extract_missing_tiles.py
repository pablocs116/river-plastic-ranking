#!/usr/bin/env python3
"""V2 Phase 3.4 -- extract the MERIT Hydro 5-deg tiles still missing for the outfalls.

For each variable (elv, upa) this finds the 5-deg tiles containing an outfall that are
absent from --outdir/15s/{var}/ or unreadable (corrupt), and streams exactly those .tif
members out of the 30-deg .tar archives inside MERIT_Hydro.zip (no temp copies).
Slope is not in MERIT: derive it afterwards with derive_merit_slope_from_elv.py.

Run:  .river-env/bin/python scripts/merit_extract_missing_tiles.py [--dry-run]
"""
import argparse
import math
import shutil
import tarfile
import zipfile
from collections import defaultdict
from pathlib import Path

import pandas as pd
import rasterio

ROOT = Path(__file__).resolve().parents[1]


def tile(lat, lon, size):
    a, o = math.floor(lat / size) * size, math.floor(lon / size) * size
    return f"{'n' if a >= 0 else 's'}{abs(a):02d}{'e' if o >= 0 else 'w'}{abs(o):03d}"


def readable(p):
    try:
        with rasterio.open(p) as src:
            src.read(1, window=((0, 1), (0, 1)))
        return True
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--zip', default=ROOT / 'data/raw/MERIT_Hydro.zip', type=Path)
    ap.add_argument('--outfalls', default=ROOT / 'river_outfalls.csv', type=Path)
    ap.add_argument('--outdir', default=ROOT / 'data/raw/merit_15s_filtered/15s', type=Path)
    ap.add_argument('--vars', nargs='+', default=['elv', 'upa'])
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    of = pd.read_csv(args.outfalls)
    pairs = {(tile(r.lat, r.lon, 5), tile(r.lat, r.lon, 30)) for r in of.itertuples()}
    z = zipfile.ZipFile(args.zip)
    members = set(z.namelist())

    for var in args.vars:
        vdir = args.outdir / var
        vdir.mkdir(parents=True, exist_ok=True)
        todo = defaultdict(set)  # 30-deg group -> 5-deg tiles to extract
        n_corrupt = 0
        for t5, t30 in pairs:
            f = vdir / f'{t5}_{var}.tif'
            if f.exists() and readable(f):
                continue
            n_corrupt += f.exists()
            todo[t30].add(t5)
        print(f'{var}: {sum(map(len, todo.values()))} tiles to extract '
              f'({n_corrupt} corrupt) from {len(todo)} archives', flush=True)
        if args.dry_run:
            continue
        got = 0
        for t30, wanted in sorted(todo.items()):
            name = f'v1.0.1/{var}_{t30}.tar'
            if name not in members:
                print(f'  {name}: not in zip (ocean-only group?)', flush=True)
                continue
            with z.open(name) as fh, tarfile.open(fileobj=fh, mode='r|') as tar:
                for m in tar:
                    t5 = Path(m.name).name[:7]
                    if not m.isfile() or t5 not in wanted:
                        continue
                    dst = vdir / Path(m.name).name
                    tmp = dst.with_suffix('.part')
                    with tar.extractfile(m) as src, open(tmp, 'wb') as out:
                        shutil.copyfileobj(src, out, 16 << 20)
                    tmp.replace(dst)
                    wanted.discard(t5)
                    got += 1
            # tiles never found are all-ocean: MERIT ships no tile for them
            print(f'  {name}: done, {len(wanted)} tile(s) not in archive (ocean)', flush=True)
        print(f'{var}: extracted {got} tiles', flush=True)


if __name__ == '__main__':
    main()
