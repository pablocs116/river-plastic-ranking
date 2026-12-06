"""V2 Phase 4.1 -- download OSM landuse=landfill polygons worldwide (ODbL) via Overpass.

Queries the globe in TILE-degree tiles (resumable: finished tiles are skipped),
then builds data/raw/osm/landfills_osm.gpkg with polygon geometry, area (m2,
EPSG:6933 equal-area) and OSM id/tags.

Run:  .river-env/bin/python scripts/download_osm_landfills.py
"""
import gzip
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import geopandas as gpd
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / 'data/raw/osm/landfill_tiles'
GPKG = ROOT / 'data/raw/osm/landfills_osm.gpkg'
URL = 'https://overpass-api.de/api/interpreter'
TILE = 30
# gzip cuts transfer ~5x (matters on metered/mobile connections); tiles are stored uncompressed
HEADERS = {'User-Agent': 'river-plastic-research-script/1.0', 'Accept-Encoding': 'gzip'}

MIN_TILE = 1.875   # deg; smallest sub-tile before giving up

QUERY = """[out:json][timeout:300];
(way["landuse"="landfill"]({s},{w},{n},{e});
 relation["landuse"="landfill"]({s},{w},{n},{e}););
out geom;"""


def _fetch(s, w, size):
    """Fetch one tile; on failure split it into 4 sub-tiles (recursively). Resumable."""
    f = OUT_DIR / f'tile_{s:g}_{w:g}_{size:g}.json'
    legacy = OUT_DIR / f'tile_{s:g}_{w:g}.json'  # first run used fixed 30-deg tiles
    if f.exists() or (size == TILE and legacy.exists()):
        return
    q = QUERY.format(s=s, w=w, n=min(s + size, 90), e=w + size)
    for attempt in range(2):
        try:
            req = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': q}).encode(), headers=HEADERS)
            with urllib.request.urlopen(req, timeout=400) as r:
                body = r.read()
                if r.headers.get('Content-Encoding') == 'gzip':
                    body = gzip.decompress(body)
            data = json.loads(body)
            if 'remark' in data and 'error' in data['remark'].lower():
                raise ValueError(data['remark'][:120])
            f.write_bytes(body)
            print(f'{f.name}: {len(data["elements"]):,} elements', flush=True)
            time.sleep(3)
            return
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, ValueError) as ex:
            print(f'{f.name}: {ex} (attempt {attempt + 1})', flush=True)
            if isinstance(ex, urllib.error.HTTPError) and ex.code == 429:
                time.sleep(120)
            else:
                time.sleep(20)
    if size / 2 < MIN_TILE:
        raise RuntimeError(f'tile {f.name} failed at minimum size')
    h = size / 2
    for ds in (0, h):
        for dw in (0, h):
            _fetch(s + ds, w + dw, h)


def fetch_tiles():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for s in range(-60, 90, TILE):
        for w in range(-180, 180, TILE):
            _fetch(s, w, TILE)


def _way_poly(geom):
    pts = [(p['lon'], p['lat']) for p in geom]
    if len(pts) >= 4 and pts[0] == pts[-1]:
        p = Polygon(pts)
        return p if p.is_valid else p.buffer(0)
    return None


def build_gpkg():
    rows, seen = [], set()
    for f in sorted(OUT_DIR.glob('tile_*.json')):
        for el in json.loads(f.read_text())['elements']:
            key = (el['type'], el['id'])
            if key in seen:  # elements crossing tile edges appear twice
                continue
            seen.add(key)
            geom = None
            if el['type'] == 'way' and 'geometry' in el:
                geom = _way_poly(el['geometry'])
            elif el['type'] == 'relation':
                lines = [[(p['lon'], p['lat']) for p in m['geometry']]
                         for m in el.get('members', []) if m.get('role') == 'outer' and 'geometry' in m]
                polys = list(polygonize(unary_union([LineString(l) for l in lines if len(l) > 1]))) if lines else []
                geom = unary_union(polys) if polys else None
            if geom is None or geom.is_empty:
                continue
            tags = el.get('tags', {})
            rows.append(dict(osm_type=el['type'], osm_id=el['id'], name=tags.get('name'),
                             landfill_type=tags.get('landfill:waste') or tags.get('waste'), geometry=geom))
    g = gpd.GeoDataFrame(rows, crs=4326)
    g['area_m2'] = g.to_crs(6933).area
    g.to_file(GPKG, driver='GPKG')
    print(f'{len(g):,} landfill polygons, total {g.area_m2.sum() / 1e6:,.0f} km2 -> {GPKG}')


if __name__ == '__main__':
    fetch_tiles()
    build_gpkg()
