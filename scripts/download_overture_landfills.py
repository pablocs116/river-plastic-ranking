"""V2 Phase 4.1 -- global OSM landfill polygons from Overture Maps (replaces the Overpass crawl).

Overpass (overpass-api.de) asks automated/bulk users to run their own instance, and its
mirrors were broken (DEV_NOTES 4.1). Overture's base/land_use theme carries OSM
landuse=landfill as class='landfill' (ODbL; Overture release noted in the output), with
the original OSM tags in source_tags. DuckDB reads the public GeoParquet on S3 and only
fetches the row groups/columns it needs.

Resumable: each of the release's part files is cached to data/raw/osm/overture_landfill_parts/.
Output: data/raw/osm/landfills_osm.gpkg with the same columns as download_osm_landfills.py
(osm_type, osm_id, name, landfill_type, geometry, area_m2 [EPSG:6933]) plus overture_id,
so scripts/build_landfill_pressure.py runs unchanged.

Run:  .river-env/bin/python scripts/download_overture_landfills.py [--release 2026-11-18.0]
"""
import argparse
import re
import time
import urllib.request
from pathlib import Path

import duckdb
import geopandas as gpd
import pandas as pd
import shapely

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / 'data/raw/osm/overture_landfill_parts'
GPKG = ROOT / 'data/raw/osm/landfills_osm.gpkg'
BUCKET = 'overturemaps-us-west-2'
OSM_TYPE = {'w': 'way', 'r': 'relation', 'n': 'node'}


def part_keys(release):
    prefix = f'release/{release}/theme=base/type=land_use/'
    xml = urllib.request.urlopen(
        f'https://{BUCKET}.s3.amazonaws.com/?list-type=2&prefix={prefix}', timeout=60).read().decode()
    keys = re.findall(r'<Key>([^<]+\.parquet)</Key>', xml)
    assert keys and '<IsTruncated>false</IsTruncated>' in xml, 'listing failed or truncated'
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--release', default='2026-11-18.0')
    args = ap.parse_args()
    PARTS.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    con.sql("INSTALL httpfs; LOAD httpfs; INSTALL spatial; LOAD spatial; "
            "SET s3_region='us-west-2'; SET enable_progress_bar=false;")
    keys = part_keys(args.release)
    print(f'Overture {args.release}: {len(keys)} land_use part files', flush=True)
    for i, k in enumerate(keys):
        out = PARTS / f'{args.release}_{Path(k).name}'
        if out.exists():
            continue
        tmp = out.with_suffix('.tmp')
        for attempt in range(5):
            try:
                t0 = time.time()
                con.sql(f"""COPY (
                    SELECT id AS overture_id, ST_AsWKB(geometry) AS wkb,
                           sources[1].record_id AS record_id, names.primary AS name,
                           coalesce(source_tags['landfill:waste'], source_tags['waste']) AS landfill_type
                    FROM read_parquet('s3://{BUCKET}/{k}')
                    WHERE class = 'landfill'
                ) TO '{tmp}' (FORMAT parquet)""")
                tmp.rename(out)
                n = con.sql(f"SELECT count(*) FROM '{out}'").fetchone()[0]
                print(f'[{i + 1}/{len(keys)}] {Path(k).name[:10]}: {n:,} landfills ({time.time() - t0:.0f} s)',
                      flush=True)
                break
            except Exception as e:  # network hiccup: back off and retry
                print(f'[{i + 1}/{len(keys)}] attempt {attempt + 1} failed: {e}', flush=True)
                time.sleep(30 * (attempt + 1))
        else:
            raise SystemExit(f'giving up on {k}; rerun to resume')

    # read with DuckDB (no pyarrow in the venv)
    df = con.sql(f"SELECT * FROM read_parquet('{PARTS.as_posix()}/{args.release}_*.parquet') "
                 "ORDER BY overture_id").df()
    geom = shapely.from_wkb(df.pop('wkb').map(bytes))
    g = gpd.GeoDataFrame(df, geometry=geom, crs='EPSG:4326')
    g = g[g.geom_type.isin(['Polygon', 'MultiPolygon'])].copy()
    rid = g['record_id'].fillna('').str.extract(r'^([nwr])(\d+)')
    g['osm_type'] = rid[0].map(OSM_TYPE)
    g['osm_id'] = pd.to_numeric(rid[1], errors='coerce').astype('Int64')
    g['area_m2'] = g.to_crs(6933).area
    g['source'] = f'Overture Maps {args.release} base/land_use (OSM, ODbL)'
    g = g[['osm_type', 'osm_id', 'name', 'landfill_type', 'overture_id', 'source', 'area_m2', 'geometry']]
    g.to_file(GPKG, driver='GPKG')
    print(f'{len(g):,} landfill polygons, total {g.area_m2.sum() / 1e6:,.0f} km2 -> {GPKG}')


if __name__ == '__main__':
    main()
