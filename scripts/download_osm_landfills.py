"""V2 Phase 4.1 -- download OSM landuse=landfill polygons worldwide (ODbL) via Overpass.

Queries the globe in TILE-degree tiles (resumable: finished tiles are skipped),
then builds data/raw/osm/landfills_osm.gpkg with polygon geometry, area (m2,
EPSG:6933 equal-area) and OSM id/tags.

Run:  .river-env/bin/python scripts/download_osm_landfills.py
"""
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
HEADERS = {'User-Agent': 'river-plastic-research-script/1.0'}

QUERY = """[out:json][timeout:900];
(way["landuse"="landfill"]({s},{w},{n},{e});
 relation["landuse"="landfill"]({s},{w},{n},{e}););
out geom;"""


def fetch_tiles():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for s in range(-60, 90, TILE):
        for w in range(-180, 180, TILE):
            f = OUT_DIR / f'tile_{s}_{w}.json'
            if f.exists():
                continue
            q = QUERY.format(s=s, w=w, n=min(s + TILE, 90), e=w + TILE)
            for attempt in range(5):
                try:
                    req = urllib.request.Request(URL, data=urllib.parse.urlencode({'data': q}).encode(),
                                                 headers=HEADERS)
                    with urllib.request.urlopen(req, timeout=1000) as r:
                        body = r.read()
                    n_el = len(json.loads(body)['elements'])
                    f.write_bytes(body)
                    print(f'{f.name}: {n_el:,} elements', flush=True)
                    break
                except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as ex:
                    print(f'{f.name}: {ex}, retry {attempt + 1}', flush=True)
                time.sleep(60 * (attempt + 1))
            else:
                raise RuntimeError(f'tile {f.name} failed')
            time.sleep(5)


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
