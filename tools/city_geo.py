"""Build site/geo/cities/<city>.json, the land and water outlines that area maps (site/areamap.py) are drawn on.

    python3 tools/city_geo.py fetch CITY LON_MIN LAT_MIN LON_MAX LAT_MAX   # download OSM data (not committed)
    python3 tools/city_geo.py build CITY [--base land|sea]                 # clip, simplify, round, write
    python3 tools/city_geo.py point node/123 way/456 ...                   # print an OSM object's [lon, lat]
    python3 tools/city_geo.py fetch-api CITY LON_MIN LAT_MIN LON_MAX LAT_MAX --land DIR [--probe LON,LAT ...]
    python3 tools/city_geo.py find "Senso-ji, Tokyo" ...                     # search OSM (Nominatim): id and [lon, lat]

Natural Earth (site/geo/land.json, tools/route_geo.py) is too coarse at city scale, so the outlines come
from OpenStreetMap through the Overpass API: natural=coastline ways, natural=water and waterway=riverbank
areas. `fetch` saves the raw answer to .work/geo/<city>.json with a margin around the box; that file is not
committed. `build` writes only the clipped, simplified and rounded result (5 decimals, aimed at 80 KB or
less) with its ODbL attribution. Coastlines in OSM keep the land on their left; pieces that cross the box
are closed along the box edge, anticlockwise. A box with no coastline is all land unless --base sea.
`point` gives the coordinates of a sight or station from its OSM id (a way or relation gives its centre),
for the "at" and "osm" fields of an area map.

When Overpass cannot be reached but api.openstreetmap.org can, `fetch-api` builds the same raw file another
way: the land comes from the OSM land polygons (land-polygons-split-4326 from osmdata.openstreetmap.de, made
from the OSM coastline; unzip it to DIR, it is not committed; needs pyshp and shapely), and rivers and lakes
from the OSM editing API: each `--probe` point (a spot in the middle of a river or lake) is looked up in a
tiny box, and every natural=water area found there is downloaded whole. `find` and `point` then use
Nominatim (OSM's own search) instead of Overpass.

If no OSM host can be reached, stop: do not take coordinates or outlines from another map service
or from memory (docs/english-edition-rules.md section 7a).
"""
import json, math, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / '.work' / 'geo'
OUT = ROOT / 'site' / 'geo' / 'cities'
OVERPASS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
UA = 'MenaVela city maps (https://menavela.com; tools/city_geo.py)'
LIMIT = 80_000
ATTRIBUTION = '© OpenStreetMap contributors, ODbL 1.0 (https://www.openstreetmap.org/copyright)'


def overpass(query):
    data = urllib.parse.urlencode({'data': query}).encode()
    last = None
    for url in OVERPASS:
        try:
            req = urllib.request.Request(url, data=data, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.load(r)
        except Exception as ex:   # noqa: BLE001 - report every host, then stop
            last = ex
            print(f'{url}: {ex}', file=sys.stderr)
    sys.exit(f'Overpass could not be reached ({last}); build no map and list the city as an open item')


def fetch(city, box):
    # The map's frame widens a narrow box (site/routemap.Frame), so the outlines cover that frame plus 10 %;
    # the query adds 20 % more, so coastline chains end outside the clipped area.
    sys.path.insert(0, str(ROOT / 'site'))
    from routemap import Frame
    f0, g0, f1, g1 = Frame(box).box
    clip_box = [round(f0 - (f1 - f0) * 0.1, 5), round(g0 - (g1 - g0) * 0.1, 5), round(f1 + (f1 - f0) * 0.1, 5), round(g1 + (g1 - g0) * 0.1, 5)]
    lon0, lat0, lon1, lat1 = clip_box
    mx, my = (lon1 - lon0) * 0.2, (lat1 - lat0) * 0.2
    bb = f'{lat0 - my},{lon0 - mx},{lat1 + my},{lon1 + mx}'
    q = (f'[out:json][timeout:240];(way["natural"="coastline"]({bb});way["natural"="water"]({bb});'
         f'relation["natural"="water"]({bb});way["waterway"="riverbank"]({bb});relation["waterway"="riverbank"]({bb}););'
         '(._;>;);out body;')
    data = overpass(q)
    data['menavela'] = {'city': city, 'bbox': clip_box, 'map': list(box), 'fetched': date.today().isoformat()}
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / f'{city}.json'
    f.write_text(json.dumps(data))
    print(f, f.stat().st_size, 'bytes', len(data['elements']), 'elements')


API = 'https://api.openstreetmap.org/api/0.6'
NOMINATIM = 'https://nominatim.openstreetmap.org'


def get(url):
    time.sleep(1.1)   # Nominatim and the editing API ask for at most about one request a second
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)


def fetch_api(city, box, land_dir, probes):
    import shapefile   # pyshp
    from shapely.geometry import shape as to_shape, box as sbox
    from shapely.ops import unary_union
    sys.path.insert(0, str(ROOT / 'site'))
    from routemap import Frame
    f0, g0, f1, g1 = Frame(box).box   # as in fetch(): the map's frame plus 10 %
    clip_box = [round(f0 - (f1 - f0) * 0.1, 5), round(g0 - (g1 - g0) * 0.1, 5), round(f1 + (f1 - f0) * 0.1, 5), round(g1 + (g1 - g0) * 0.1, 5)]
    frame = sbox(*clip_box)
    sf = shapefile.Reader(str(next(Path(land_dir).glob('**/land_polygons.shp'))))
    parts = []
    for rec in sf.iterShapes():
        b = rec.bbox
        if b[0] <= clip_box[2] and b[2] >= clip_box[0] and b[1] <= clip_box[3] and b[3] >= clip_box[1]:
            parts.append(to_shape(rec.__geo_interface__).buffer(0))
    land = unary_union(parts).intersection(frame) if parts else None
    rings, holes = [], []
    for poly in (getattr(land, 'geoms', [land]) if land is not None and not land.is_empty else []):
        if poly.geom_type != 'Polygon':
            continue
        rings.append([list(p) for p in poly.exterior.coords[:-1]])
        holes += [[list(p) for p in h.coords[:-1]] for h in poly.interiors]
    elements, seen = [], set()
    for lon, lat in probes:
        d = 0.002   # wide enough to reach the banks of a river 300 m across
        for el in get(f'{API}/map.json?bbox={lon - d},{lat - d},{lon + d},{lat + d}')['elements']:
            t = el.get('tags', {})
            if el['type'] in ('way', 'relation') and (t.get('natural') == 'water' or t.get('waterway') == 'riverbank'):
                ref = f'{el["type"]}/{el["id"]}'
                if ref not in seen:
                    seen.add(ref)
                    elements += get(f'{API}/{ref}/full.json')['elements']
                    print(ref, t.get('name:en') or t.get('name') or t.get('water', ''))
    raw = {'elements': elements, 'menavela': {'city': city, 'bbox': clip_box, 'map': list(box), 'fetched': date.today().isoformat(),
                                              'land': rings, 'landHoles': holes}}
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / f'{city}.json'
    f.write_text(json.dumps(raw))
    print(f, f.stat().st_size, 'bytes', len(rings), 'land rings', len(seen), 'water objects')


def nominatim_rows(rows):
    for r in rows:
        print(json.dumps({'osm': f'{r["osm_type"]}/{r["osm_id"]}', 'at': [round(float(r['lon']), 5), round(float(r['lat']), 5)],
                          'name': r['name'], 'type': f'{r["category"]}={r["type"]}', 'where': r['display_name'][:100]}, ensure_ascii=False))


def find(queries):
    for q in queries:
        nominatim_rows(get(f'{NOMINATIM}/search?' + urllib.parse.urlencode({'q': q, 'format': 'jsonv2', 'limit': 3, 'accept-language': 'en'})))


def point(refs):
    try:
        urllib.request.urlopen(urllib.request.Request(OVERPASS[0] + '/status', headers={'User-Agent': UA}), timeout=10)
    except Exception:   # noqa: BLE001 - no Overpass: Nominatim gives the same centre point
        ids = ','.join(r[0].upper() + r.split('/')[1] for r in refs)
        nominatim_rows(get(f'{NOMINATIM}/lookup?' + urllib.parse.urlencode({'osm_ids': ids, 'format': 'jsonv2', 'accept-language': 'en'})))
        return
    for ref in refs:
        kind, oid = ref.split('/')
        data = overpass(f'[out:json];{kind}({oid});out center tags;')
        for el in data['elements']:
            c = (el['lon'], el['lat']) if kind == 'node' else (el['center']['lon'], el['center']['lat'])
            name = el.get('tags', {}).get('name:en') or el.get('tags', {}).get('name', '')
            print(json.dumps({'osm': ref, 'at': [round(c[0], 5), round(c[1], 5)], 'name': name}, ensure_ascii=False))


# ---------------------------------------------------------------- geometry

def merge(ways, oriented):
    """Join ways that share end nodes into chains (coastlines keep their direction; water rings may be flipped)."""
    chains = [list(w) for w in ways if len(w) >= 2]
    done = []
    while chains:
        c = chains.pop()
        grew = True
        while grew and c[0] != c[-1]:
            grew = False
            for i, w in enumerate(chains):
                if w[0] == c[-1]:
                    c += w[1:]
                elif w[-1] == c[0]:
                    c = w[:-1] + c
                elif not oriented and w[-1] == c[-1]:
                    c += w[::-1][1:]
                elif not oriented and w[0] == c[0]:
                    c = w[::-1][:-1] + c
                else:
                    continue
                chains.pop(i); grew = True
                break
        done.append(c)
    return done


def inside_box(p, box):
    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]


def cross(a, b, box):
    """The points where segment a-b crosses the box edge, ordered from a to b."""
    out = []
    x0, y0, x1, y1 = box
    dx, dy = b[0] - a[0], b[1] - a[1]
    for t in ([(x0 - a[0]) / dx, (x1 - a[0]) / dx] if dx else []) + ([(y0 - a[1]) / dy, (y1 - a[1]) / dy] if dy else []):
        if 0 < t <= 1:
            p = (a[0] + dx * t, a[1] + dy * t)
            if x0 - 1e-12 <= p[0] <= x1 + 1e-12 and y0 - 1e-12 <= p[1] <= y1 + 1e-12:
                out.append((t, (min(max(p[0], x0), x1), min(max(p[1], y0), y1))))
    pts = []
    for _, p in sorted(out):   # a crossing at a box corner hits two edges at the same point: keep it once
        if not pts or abs(p[0] - pts[-1][0]) > 1e-12 or abs(p[1] - pts[-1][1]) > 1e-12:
            pts.append(p)
    return pts


def pieces(chain, box):
    """Cut an open coastline into the runs inside the box; each starts and ends on the box edge."""
    if inside_box(chain[0], box) or inside_box(chain[-1], box):
        sys.exit('a coastline ends inside the box: fetch again with a larger margin')
    runs, cur = [], None
    for a, b in zip(chain, chain[1:]):
        hits = cross(a, b, box)
        state = inside_box(a, box)
        for h in hits:
            if not state:
                cur = [h]
            else:
                cur.append(h); runs.append(cur); cur = None
            state = not state
        if cur is not None and inside_box(b, box):
            cur.append(b)
    return runs


def perimeter_t(p, box):
    """Position along the box edge, anticlockwise from the south-west corner: 0-1 south, 1-2 east, 2-3 north, 3-4 west."""
    x0, y0, x1, y1 = box
    if abs(p[1] - y0) < 1e-9: return (p[0] - x0) / (x1 - x0)
    if abs(p[0] - x1) < 1e-9: return 1 + (p[1] - y0) / (y1 - y0)
    if abs(p[1] - y1) < 1e-9: return 2 + (x1 - p[0]) / (x1 - x0)
    return 3 + (y1 - p[1]) / (y1 - y0)


def corners_between(t0, t1, box):
    """Box corners passed when walking anticlockwise from t0 to t1."""
    x0, y0, x1, y1 = box
    pts = {1: (x1, y0), 2: (x1, y1), 3: (x0, y1), 4: (x0, y0)}
    end = t1 if t1 > t0 else t1 + 4
    return [pts[(k - 1) % 4 + 1] for k in range(math.floor(t0) + 1, math.ceil(end)) if t0 < k < end]


def close_land(runs, box):
    """Close the coastline runs into land rings along the box edge."""
    left = list(range(len(runs)))
    rings = []
    while left:
        first = left.pop(0)
        ring, cur = list(runs[first]), first
        while True:
            t_out = perimeter_t(runs[cur][-1], box)
            cands = left + [first]
            nxt = min(cands, key=lambda j: (perimeter_t(runs[j][0], box) - t_out) % 4)
            ring += corners_between(t_out, perimeter_t(runs[nxt][0], box), box)
            if nxt == first:
                break
            left.remove(nxt); ring += runs[nxt]; cur = nxt
        rings.append(ring)
    return rings


def clip_ring(ring, box):
    sys.path.insert(0, str(ROOT / 'site'))
    from routemap import clip
    return clip([tuple(p) for p in ring], box)


def area(ring):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1]))) / 2


def simplify(ring, tol):
    """Douglas-Peucker on a closed ring."""
    if len(ring) < 5:
        return ring
    def dp(pts):
        a, b = pts[0], pts[-1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1e-12
        far, idx = 0, 0
        for i in range(1, len(pts) - 1):
            d = abs(dy * pts[i][0] - dx * pts[i][1] + b[0] * a[1] - b[1] * a[0]) / n
            if d > far:
                far, idx = d, i
        if far <= tol:
            return [a, b]
        return dp(pts[:idx + 1])[:-1] + dp(pts[idx:])
    k = len(ring) // 2
    return dp(ring[:k + 1])[:-1] + dp(ring[k:] + [ring[0]])[:-1]


def build(city, base=None):
    raw = json.loads((RAW / f'{city}.json').read_text())
    box = tuple(raw['menavela']['bbox'])
    nodes = {el['id']: (el['lon'], el['lat']) for el in raw['elements'] if el['type'] == 'node'}
    ways = {el['id']: el for el in raw['elements'] if el['type'] == 'way'}

    def coords(ids):
        return [nodes[i] for i in ids if i in nodes]
    coast = [w['nodes'] for w in ways.values() if w.get('tags', {}).get('natural') == 'coastline']
    land, runs = [[tuple(p) for p in r] for r in raw['menavela'].get('land', [])], []   # fetch-api: land already closed
    for c in merge(coast, oriented=True):
        pts = coords(c)
        if c[0] == c[-1]:
            land.append(clip_ring(pts[:-1], box))   # an island
        else:
            runs += pieces(pts, box)
    land += close_land(runs, box) if runs else []
    if 'land' in raw['menavela']:
        base = 'sea'
    if not runs and (base or ('sea' if land else 'land')) == 'land':
        land.insert(0, [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])])
    water = [[tuple(p) for p in r] for r in raw['menavela'].get('landHoles', [])]
    member_ways = set()
    for el in raw['elements']:
        if el['type'] != 'relation':
            continue
        outer = [ways[m['ref']]['nodes'] for m in el.get('members', []) if m['type'] == 'way' and m['ref'] in ways]
        member_ways |= {m['ref'] for m in el.get('members', []) if m['type'] == 'way'}
        for c in merge(outer, oriented=False):   # outer and inner rings alike: drawn with fill-rule evenodd
            if c[0] == c[-1]:
                water.append(clip_ring(coords(c)[:-1], box))
    for wid, w in ways.items():
        t = w.get('tags', {})
        if wid not in member_ways and (t.get('natural') == 'water' or t.get('waterway') == 'riverbank') and w['nodes'][0] == w['nodes'][-1]:
            water.append(clip_ring(coords(w['nodes'])[:-1], box))
    span = box[2] - box[0]
    tol = span / 3000
    while True:
        def tidy(rings, min_area):
            out = []
            for r in rings:
                if len(r) >= 3 and area(r) >= min_area:
                    s = [[round(x, 5), round(y, 5)] for x, y in simplify(list(r), tol)]
                    if len(s) >= 3:
                        out.append(s)
            return out
        result = {'source': ATTRIBUTION, 'fetched': raw['menavela']['fetched'], 'bbox': list(box),
                  'land': tidy(land, 0), 'water': tidy(water, (span * (box[3] - box[1])) * 2e-6)}
        text = json.dumps(result, separators=(',', ':'))
        if len(text) <= LIMIT or tol > span / 200:
            break
        tol *= 1.5
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / f'{city}.json'
    f.write_text(text + '\n')
    print(f, len(text), 'bytes', len(result['land']), 'land rings', len(result['water']), 'water rings', f'tolerance {tol:.6f}°')
    if len(text) > LIMIT:
        print('over 80 KB: narrow the box', file=sys.stderr)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['fetch'] and len(a) == 6:
        fetch(a[1], tuple(float(x) for x in a[2:6]))
    elif a[:1] == ['build'] and len(a) in (2, 4):
        build(a[1], a[3] if len(a) == 4 and a[2] == '--base' else None)
    elif a[:1] == ['fetch-api'] and len(a) >= 8 and a[6] == '--land':
        pr = [tuple(float(x) for x in a[i + 1].split(',')) for i in range(8, len(a) - 1) if a[i] == '--probe']
        fetch_api(a[1], tuple(float(x) for x in a[2:6]), a[7], pr)
    elif a[:1] == ['find'] and len(a) > 1:
        find(a[1:])
    elif a[:1] == ['point'] and len(a) > 1:
        point(a[1:])
    else:
        sys.exit(__doc__)
