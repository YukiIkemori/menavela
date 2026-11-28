"""Build site/geo/land.json, the land and lake outlines that route maps are drawn on.

    python3 tools/route_geo.py NE_COUNTRIES.geojson NE_LAKES.geojson NE_MINOR_ISLANDS.geojson

Inputs are Natural Earth 1:10m files (public domain), downloaded by hand from
https://github.com/nvkelso/natural-earth-vector/tree/master/geojson
(ne_10m_admin_0_countries.geojson, ne_10m_lakes.geojson, ne_10m_minor_islands.geojson). They are not committed;
only the clipped, rounded output is. Re-run only to widen the area or add lakes.
"""
import json, sys
from pathlib import Path

BOX = (-19.0, 10.0, 64.0, 46.0)   # lon/lat window covering every MenaVela country and its neighbours (Morocco to Oman, Yemen to the Black Sea)
OUT = Path(__file__).resolve().parent.parent / 'site' / 'geo' / 'land.json'


def rings(geom):
    polys = geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]
    for p in polys:
        yield p[0]   # outer ring only; holes are ignored at this scale


def inside(ring):
    xs = [p[0] for p in ring]; ys = [p[1] for p in ring]
    return max(xs) >= BOX[0] and min(xs) <= BOX[2] and max(ys) >= BOX[1] and min(ys) <= BOX[3]


def thin(ring, step=0.004):
    """Round to 3 decimals (about 100 m) and drop points closer than `step` degrees to the last kept one."""
    out = []
    for x, y in ring:
        p = [round(x, 3), round(y, 3)]
        if not out or abs(p[0] - out[-1][0]) + abs(p[1] - out[-1][1]) >= step:
            out.append(p)
    return out if len(out) >= 4 else None


def main(countries, lakes, minor):
    land = {}
    for f in json.load(open(countries))['features']:
        iso = f['properties']['ADM0_A3']
        for r in rings(f['geometry']):
            if inside(r) and (t := thin(r)):
                land.setdefault(iso, []).append(t)
    # Small islands (Koh Tao, the Gilis, Ha Long's karsts) are not in the country file; they are
    # stored under MINOR and drawn like the guide's own country.
    for f in json.load(open(minor))['features']:
        for r in rings(f['geometry']):
            if inside(r) and (t := thin(r, 0.002)):
                land.setdefault('MINOR', []).append(t)
    water = []
    for f in json.load(open(lakes))['features']:
        if f['properties'].get('scalerank', 9) > 6:
            continue
        for r in rings(f['geometry']):
            if inside(r) and (t := thin(r)):
                water.append(t)
    OUT.write_text(json.dumps({'source': 'Natural Earth 1:10m (public domain)', 'land': land, 'lakes': water}, separators=(',', ':')))
    print(OUT, OUT.stat().st_size, 'bytes', len(land), 'countries', len(water), 'lakes')


if __name__ == '__main__':
    main(*sys.argv[1:4])
