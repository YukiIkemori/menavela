"""Place the labels of an area map: each area's name where it is farthest from the markers, and each
point's label on the side that gives the fewest site/areamap.overlaps() warnings in English, German and
Finnish (the long-label languages). An area or point marked "fixed": true in the file keeps its placement.

    python3 tools/area_map_labels.py COUNTRY SLUG [LANG ...]
"""
import json, sys, itertools, math
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'site'))
import generate as g, areamap
country, slug = sys.argv[1], sys.argv[2]
LANGS = sys.argv[3:] or ['en', 'de', 'fi']
g.COUNTRIES.clear(); g.COUNTRIES.update({country: g.load_country(country)})
data = g.COUNTRIES[country]
def name_of(ref, code):
    cd, rs = (g.COUNTRIES.get(ref.split('/', 1)[0]), ref.split('/', 1)[1]) if '/' in ref else (data, ref)
    gg = cd and (cd['byLang'].get(code, {}).get(rs) or (cd['bySlug'].get(rs) if code == 'en' else None))
    return gg['name'] if gg else None
f = ROOT / 'content' / country / 'areamaps' / f'{slug}.json'
raw = json.loads(f.read_text())
maps = raw['maps'] if 'maps' in raw else [raw]
def bad(m):
    n = 0
    for L in LANGS:
        n += len(areamap.overlaps(m, L, g.UI[L], name_of, country))
    return n
for m in maps:
    from shapely.geometry import Polygon, Point
    fr = areamap.Frame(m['bbox'], m.get('width', areamap.W))
    pts = [(p['at']) for p in m['points']]
    # area labels: grid search inside the shape, far from markers
    for ar in m['areas']:
        if ar.get('fixed'): continue
        poly = Polygon(ar['shape'])
        x0, y0, x1, y1 = poly.bounds
        best = None
        for i, j in itertools.product(range(13), range(13)):
            q = (x0 + (x1 - x0) * (i + .5) / 13, y0 + (y1 - y0) * (j + .5) / 13)
            if not poly.contains(Point(q)): continue
            sx, sy = fr.xy(q)
            dmin = min(math.hypot(sx - fr.xy(p)[0], (sy - fr.xy(p)[1]) * 2.2) for p in pts)
            edge = min(sx - 60, fr.w - 60 - sx, sy - 30, fr.h - 30 - sy)
            sc = min(dmin, 120) + min(edge, 0) * 3
            if best is None or sc > best[0]: best = (sc, q)
        if best: ar['labelAt'] = [round(best[1][0], 5), round(best[1][1], 5)]; ar.pop('label', None)
    sides = ['e', 'w', 'n', 's', 'ne', 'nw', 'se', 'sw']
    for rnd in range(4):
        for p in m['points']:
            if p.get('fixed') or p.get('labelAt'): continue   # manual text anchor with a leader line
            scores = []
            for s in sides:
                p['label'] = s; scores.append((bad(m), sides.index(s), s))
            p['label'] = min(scores)[2]
        # area labels nudge: try small moves
        for ar in m['areas']:
            if ar.get('fixed') or 'labelAt' not in ar: continue
            base = ar['labelAt']; poly = Polygon(ar['shape'])
            dx = (m['bbox'][2] - m['bbox'][0]) / 40; dy = (m['bbox'][3] - m['bbox'][1]) / 40
            cands = [base] + [[base[0] + a * dx, base[1] + b * dy] for a in range(-5, 6) for b in range(-5, 6)]
            sc = []
            for c in cands:
                if not poly.buffer((m['bbox'][2] - m['bbox'][0]) / 60).contains(Point(c)): continue
                ar['labelAt'] = [round(c[0], 5), round(c[1], 5)]; sc.append((bad(m), abs(c[0]-base[0]) + abs(c[1]-base[1]), ar['labelAt']))
            ar['labelAt'] = min(sc)[2]
    for L in LANGS:
        for w in areamap.overlaps(m, L, g.UI[L], name_of, country): print(L, w)
    for p in m['points']: p.pop('fixed', None)
    for ar in m['areas']: ar.pop('fixed', None)
def dump(o):
    head = '"scale": "country"' if o.get('scale') == 'country' else '"city": %s' % json.dumps(o['city'])
    s = '{\n  %s, "bbox": %s, "afterSection": %d%s,\n  "areas": [\n' % (head, json.dumps(o['bbox']), o['afterSection'],
        ''.join(f', "{k}": {json.dumps(o[k])}' for k in ('legend', 'width') if k in o))
    s += ',\n'.join('    ' + json.dumps(a, ensure_ascii=False) for a in o['areas']) + '\n  ],\n  "points": [\n'
    s += ',\n'.join('    ' + json.dumps(p, ensure_ascii=False) for p in o['points']) + '\n  ]'
    if 'lines' in o:
        s += ',\n  "lines": [\n' + ',\n'.join('    ' + json.dumps(line, ensure_ascii=False) for line in o['lines']) + '\n  ]'
    s += '\n}'
    return s
if 'maps' in raw:
    f.write_text('{"maps": [\n' + ',\n'.join(dump(m) for m in maps) + '\n]}\n')
else:
    f.write_text(dump(raw) + '\n')
