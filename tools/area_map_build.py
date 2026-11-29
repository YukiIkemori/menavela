"""Build content/<country>/areamaps/<slug>.json from a spec in docs/research/area-maps/<slug>.json.

    python3 tools/area_map_build.py docs/research/area-maps/tokyo.json
    python3 tools/area_map_labels.py japan tokyo        # then place the labels

A spec names the map (country, slug, city, bbox, afterSection, legend), its areas (id, name, color, the
ids of the points that make up each area) and its points (id, English name, kind, and either a Nominatim
query "q" or a fixed OSM id "osm" with its "at"). Each point is looked up in OpenStreetMap through
Nominatim (cached in .work/geo/nominatim.json; check the printed type and place of every match).
An area's outline is the hull of its points widened by "radius" metres, cut where it meets a
neighbouring area (each spot goes to the area whose point is nearest), clipped to the land of
site/geo/cities/<city>.json and simplified. The outlines are approximate by design.
Airport-to-city specs may instead have "areas": [] and "lines" (site/areamap.py); the builder preserves
those lines and any point "labelAt" text anchors without inventing area outlines.

A region map (site/areamap.py, "scale": "country") has no "city": each area lists "provinces", the ISO 3166-2
codes of Natural Earth's admin-1 file (downloaded once to .work/geo/), and its outline is their union,
grown by "pad" degrees (default 0.03) towards the sea and cut to the coast of site/geo/land.json, simplified by "simplify" degrees (default 0.02) and clipped to the bbox. The largest part becomes "shape",
the other parts larger than "minPart" square degrees (default 0.01) go in "more", and every point is put
in the area it falls in. Points are places (kind city, or gateway for a city with an international airport)
looked up in Nominatim as above. "pages" maps each guide that carries the map to its afterSection, so one
spec writes the same map into several guides of the country. An area's optional "clip" maps a
listed province code to [minLon, minLat, maxLon, maxLat]. Two areas may list the same province if
their clipped claims partition its geometry without overlapping interiors.
"""
import json, math, sys, time, urllib.parse, urllib.request
from pathlib import Path
from shapely.geometry import MultiPoint, Point, Polygon, box as sbox
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / '.work' / 'geo' / 'nominatim.json'
cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
UA = 'MenaVela city maps (https://menavela.com; tools/city_geo.py)'
STATION = ('railway=station', 'public_transport=station', 'railway=halt')
BAD = ('highway=', 'amenity=bicycle', 'amenity=restaurant', 'shop=', 'amenity=parking', 'amenity=taxi', 'entrance=', 'amenity=cafe', 'amenity=fast_food')

def get(url):
    time.sleep(1.1)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=60) as r:
        return json.load(r)

def resolve(p, cc):
    if 'at' in p and 'osm' in p:
        return p
    key = f'{cc}|{p["q"]}|{p["kind"]}|{p.get("osm", "")}'
    if key not in cache:
        if p.get('osm'):
            ids = p['osm'][0].upper() + p['osm'].split('/')[1]
            rows = get('https://nominatim.openstreetmap.org/lookup?' + urllib.parse.urlencode({'osm_ids': ids, 'format': 'jsonv2', 'accept-language': 'en'}))
        else:
            rows = get('https://nominatim.openstreetmap.org/search?' + urllib.parse.urlencode(
                {'q': p['q'], 'format': 'jsonv2', 'limit': 15, 'accept-language': 'en', 'countrycodes': cc,
                 **({'featureType': 'settlement'} if p['kind'] in ('city', 'gateway') else {})}))
        def score(r):
            t = f'{r["category"]}={r["type"]}'
            k = p['kind']
            if k == 'station': return 0 if t in STATION else (1 if t.startswith(('railway', 'public_transport')) else 5)
            if k == 'airport': return 0 if t == 'aeroway=aerodrome' else 5
            if k == 'port': return 0 if t in ('amenity=ferry_terminal',) else (1 if 'ferry' in t or 'port' in t or 'pier' in t else 3)
            if k == 'bus': return 0 if t in ('amenity=bus_station',) else 3
            if k in ('city', 'gateway'): return 0 if t in ('place=city', 'place=town') else (1 if t in ('place=village', 'place=suburb', 'place=quarter') else (2 if t in ('boundary=administrative', 'natural=bay') else 5))
            return 5 if t.startswith(BAD) else 0
        rows = sorted(rows, key=score)
        if not rows: sys.exit(f'not found: {p["q"]}')
        r = rows[0]
        cache[key] = {'osm': f'{r["osm_type"]}/{r["osm_id"]}', 'at': [round(float(r['lon']), 5), round(float(r['lat']), 5)],
                      'found': r['name'], 'type': f'{r["category"]}={r["type"]}', 'where': r['display_name'][:90]}
        CACHE.parent.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=0))
    c = cache[key]
    print(f'  {p["id"]:<16} {c["osm"]:<22} {c["type"]:<28} {c["found"]} | {c["where"][:60]}', file=sys.stderr)
    return {**p, 'osm': c['osm'], 'at': c['at']}

spec = json.loads(Path(sys.argv[1]).read_text())
cc = spec['cc']
pts = [resolve(p, cc) for p in spec['points']]


def dump(o):  # compact rows like routemaps
    head = '"scale": "country"' if o.get('scale') == 'country' else '"city": %s' % json.dumps(o['city'])
    s = '{\n  %s, "bbox": %s, "afterSection": %d%s,\n  "areas": [\n' % (head, json.dumps(o['bbox']), o['afterSection'],
        ''.join(f', "{k}": {json.dumps(o[k])}' for k in ('legend', 'width') if k in o))
    s += ',\n'.join('    ' + json.dumps(a, ensure_ascii=False) for a in o['areas']) + '\n  ],\n  "points": [\n'
    s += ',\n'.join('    ' + json.dumps(p, ensure_ascii=False) for p in o['points']) + '\n  ]'
    if 'lines' in o:
        s += ',\n  "lines": [\n' + ',\n'.join('    ' + json.dumps(line, ensure_ascii=False) for line in o['lines']) + '\n  ]'
    s += '\n}\n'
    return s


def point_rows(pts):
    rows = []
    for p in pts:
        o = {'id': p['id'], 'name': p['name'], 'at': p['at'], 'kind': p['kind']}
        for k in ('area', 'label', 'labelAt', 'guide', 'names', 'fixed'):
            if k in p: o[k] = p[k]
        o['osm'] = p['osm']
        rows.append(o)
    return rows


def province_claims(provinces, areas):
    """Resolve each area to the portions of its listed provinces that it owns."""
    claimed = {}
    by_area = {}
    for area in areas:
        aid, codes = area['id'], area['provinces']
        clips = area.get('clip', {})
        if set(clips) - set(codes):
            raise ValueError(f'{aid}: clip must refer to a listed province')
        missing = set(codes) - provinces.keys()
        if missing:
            raise ValueError(f'{aid}: unknown provinces {sorted(missing)}')
        owned = {}
        for code in codes:
            portion = provinces[code]
            if code in clips:
                bounds = clips[code]
                if len(bounds) != 4 or not (bounds[0] < bounds[2] and bounds[1] < bounds[3]):
                    raise ValueError(f'{aid}: invalid clip for {code}')
                portion = portion.intersection(sbox(*bounds))
                if portion.area == 0:
                    raise ValueError(f'{aid}: clip does not cover any part of {code}')
            if code in claimed and claimed[code].intersection(portion).area > 0:
                raise ValueError(f'{aid}: overlapping claims on {code}')
            claimed[code] = claimed[code].union(portion) if code in claimed else portion
            owned[code] = portion
        by_area[aid] = owned
    return by_area


if spec.get('scale') == 'country':
    ADM = ROOT / '.work' / 'geo' / 'ne_10m_admin_1.geojson'
    if not ADM.exists():
        ADM.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve('https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_1_states_provinces.geojson', ADM)
    from shapely.geometry import shape as gshape
    prov = {}   # a code can have several features (the Philippines lists its cities apart from their province)
    for f in json.loads(ADM.read_text())['features']:
        if f['properties']['iso_3166_2'].startswith(cc.upper() + '-'):
            prov.setdefault(f['properties']['iso_3166_2'], []).append(gshape(f['geometry']).buffer(0))
    prov = {c: unary_union(g) for c, g in prov.items()}
    try:
        claims = province_claims(prov, spec['areas'])
    except ValueError as ex:
        sys.exit(str(ex))
    clipped = any(a.get('clip') for a in spec['areas'])
    if clipped:
        from shapely import set_precision
        grid = 0.0001
        occupied = Polygon()
    bb = spec['bbox']
    frame = sbox(*bb).buffer(-0.01)
    sys.path.insert(0, str(ROOT / 'site'))
    from routemap import GEO, ISO
    home = unary_union([Polygon(r).buffer(0) for r in GEO['land'][ISO[spec['country']]]])
    # "islands": [[lon, lat], ...] gives the whole island under each point to that area, for an island
    # that the padded provinces of two regions both reach (Tioman, off Pahang and Johor)
    rings = [Polygon(r).buffer(0) for r in GEO['land'][ISO[spec['country']]]]
    isl = {a['id']: unary_union([g for g in rings if any(g.contains(Point(q)) for q in a['islands'])]) for a in spec['areas'] if a.get('islands')}
    left = set(prov) - {c for a in spec['areas'] for c in a['provinces']}
    if left: print('WARN provinces in no area: ' + ', '.join(sorted(left)), file=sys.stderr)
    areas, byid = [], {p['id']: p for p in pts}
    for a in spec['areas']:
        owned = claims[a['id']]
        excluded = unary_union([
            g.difference(owned[c]) if c in owned else g for c, g in prov.items()
        ])
        shp = unary_union(list(owned.values())).buffer(0.005).buffer(-0.005)
        # Grow towards the coast while keeping another area's portion uncoloured.
        shp = shp.buffer(spec.get('pad', 0.03)).difference(excluded)
        shp = shp.intersection(home.buffer(spec.get('pad', 0.03)))   # follow the coast that the map draws
        if a['id'] in isl: shp = shp.union(isl[a['id']].buffer(spec.get('pad', 0.03)))
        for o, g in isl.items():
            if o != a['id']: shp = shp.difference(g.buffer(spec.get('pad', 0.03) + 0.01))
        shp = shp.simplify(spec.get('simplify', 0.02), preserve_topology=True).intersection(frame)
        if clipped:
            # Reapply ownership after simplification. Leave a subpixel allowance
            # at drawn edges so coordinate rounding cannot reintroduce overlap.
            shp = set_precision(shp.difference(excluded).difference(occupied.buffer(2 * grid)), grid)
        parts = sorted((g for g in getattr(shp, 'geoms', [shp]) if g.geom_type == 'Polygon' and not g.is_empty),
                       key=lambda g: -g.area)
        if not parts:
            sys.exit(f'{a["id"]}: no visible region geometry')
        parts = [parts[0]] + [g for g in parts[1:] if g.area >= spec.get('minPart', 0.01)]
        ring = lambda g: [[round(x, 4), round(y, 4)] for x, y in list(g.exterior.coords)[:-1]]
        out = {k: a[k] for k in ('id', 'name', 'color') if k in a}
        for k in ('label', 'labelAt', 'names', 'fixed'):
            if k in a: out[k] = a[k]
        out['shape'] = ring(parts[0])
        if parts[1:]: out['more'] = [ring(g) for g in parts[1:]]
        areas.append(out)
        if clipped:
            parts = [Polygon(r) for r in [out['shape'], *out.get('more', [])]]
            occupied = unary_union([occupied, *parts])
        for p in pts:
            if any(g.contains(Point(p['at'])) for g in parts): byid[p['id']]['area'] = a['id']
    for p in pts:
        if 'area' not in p: print(f'WARN {p["id"]} is in no area', file=sys.stderr)
    for page, k in spec['pages'].items():
        res = {'scale': 'country', 'bbox': bb, 'areas': areas, 'points': point_rows(pts), 'afterSection': k}
        for key in ('legend', 'width'):
            if key in spec: res[key] = spec[key]
        dest = ROOT / 'content' / spec['country'] / 'areamaps' / f'{page}.json'
        dest.parent.mkdir(exist_ok=True)
        dest.write_text(dump(res))
        print(dest)
    sys.exit()
if not spec['areas'] and spec.get('lines'):
    res = {'city': spec['city'], 'bbox': spec['bbox'], 'areas': [], 'points': point_rows(pts),
           'lines': spec['lines'], 'afterSection': spec['afterSection']}
    for k in ('legend', 'width'):
        if k in spec: res[k] = spec[k]
    dest = ROOT / 'content' / spec['country'] / 'areamaps' / f'{spec["slug"]}.json'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(dump(res))
    print(dest)
    sys.exit()
geo = json.loads((ROOT / 'site' / 'geo' / 'cities' / f'{spec["city"]}.json').read_text())
land = unary_union([Polygon(r).buffer(0) for r in geo['land']])
bb = spec['bbox']
lat0 = (bb[1] + bb[3]) / 2
kx = math.cos(math.radians(lat0))
def to_xy(q): return (q[0] * kx, q[1])
def to_ll(q): return (q[0] / kx, q[1])
frame = Polygon([to_xy(q) for q in [(bb[0], bb[1]), (bb[2], bb[1]), (bb[2], bb[3]), (bb[0], bb[3])]]).buffer(-0.0015)
import shapely
landxy = shapely.transform(land, lambda c: c * [kx, 1])
# Match the SVG's even-odd fill: a ring inside a river is an island.
waterxy = Polygon()
for ring in geo['water']:
    waterxy = waterxy.symmetric_difference(Polygon([to_xy(q) for q in ring]).buffer(0))
taken = None
areas = []
byid = {p['id']: p for p in pts}
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint as MP
allm = [(a['id'], to_xy(byid[m]['at'])) for a in spec['areas'] for m in a['members']]
vor = voronoi_diagram(MP([q for _, q in allm]), envelope=frame.buffer(1))
cells = {}
for cell in vor.geoms:
    for aid, q in allm:
        if cell.contains(Point(q)):
            cells.setdefault(aid, []).append(cell); break
cells = {k: unary_union(v) for k, v in cells.items()}
for a in spec['areas']:
    members = [to_xy(byid[m]['at']) for m in a['members']] + [to_xy(q) for q in a.get('extra', [])]
    r = a.get('radius', spec.get('radius', 700)) / 111000
    shp = MultiPoint(members).convex_hull.buffer(r, quad_segs=6)
    shp = shp.intersection(frame)
    if spec.get('clipLand', True):
        landmask = landxy.buffer(r * spec.get('landPad', 0.03)).difference(waterxy)
        shp = shp.intersection(landmask)
    shp = shp.intersection(cells[a['id']].buffer(-0.0003))
    if shp.geom_type != 'Polygon':
        parts = sorted(getattr(shp, 'geoms', [shp]), key=lambda g: -sum(g.contains(Point(m)) for m in members) * 1e6 - g.area)
        shp = parts[0]
    shp = shp.simplify(r * 0.12, preserve_topology=True)
    for m in a['members']:
        if not shp.contains(Point(to_xy(byid[m]['at']))): print(f'WARN {m} outside {a["id"]}', file=sys.stderr)
    taken = shp if taken is None else unary_union([taken, shp])
    ring = [[round(x / kx, 5), round(y, 5)] for x, y in list(shp.exterior.coords)[:-1]]
    out = {k: a[k] for k in ('id', 'name', 'color') if k in a}
    for k in ('label', 'labelAt', 'names', 'fixed'):
        if k in a: out[k] = a[k]
    out['shape'] = ring
    areas.append(out)
    for m in a['members']: byid[m]['area'] = a['id']
points = point_rows(pts)
res = {'city': spec['city'], 'bbox': bb, 'areas': areas, 'points': points, 'afterSection': spec['afterSection']}
for k in ('legend', 'width', 'lines'):
    if k in spec: res[k] = spec[k]
dest = ROOT / 'content' / spec['country'] / 'areamaps' / f'{spec["slug"]}.json'
dest.parent.mkdir(exist_ok=True)
dest.write_text(dump(res))
print(dest)
