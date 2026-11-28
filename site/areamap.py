"""Area maps for city guides: a city split into 3-6 coloured areas, with the main sights and stations.

Data lives in content/<country>/areamaps/<slug>.json (one file per guide; two maps in one guide go in
"maps": [...]):

    {
      "city": "tokyo",                                  # background from site/geo/cities/tokyo.json (tools/city_geo.py)
      "bbox": [lon_min, lat_min, lon_max, lat_max],
      "areas": [   # 3-6; drawn in order, so a small area goes after the large one it touches
        {"id": "east", "name": "East: Asakusa and Ueno", "color": "a", "shape": [[lon, lat], ...],
         "label": "n", "names": {"de": "Osten: Asakusa und Ueno"}}
      ],
      "points": [  # the main sights and the stations, airports, piers and bus terminals the text names
        {"id": "sensoji", "name": "Senso-ji", "at": [lon, lat], "kind": "sight", "area": "east", "label": "e",
         "osm": "way/123456"},
        {"id": "tokyo-st", "name": "Tokyo Station", "at": [lon, lat], "kind": "station", "osm": "node/123"}
      ],
      "lines": [  # optional city-map transport options; "areas": [] is allowed when lines are present
        {"mode": "train", "via": ["airport", "tokyo-st"], "name": "Airport train",
         "names": {"de": "Flughafenzug"}}
      ],
      "afterSection": 0,                                # the figure follows this section (0 = the first)
      "legend": "sw",                                   # optional corner: sw, se, nw, ne
      "width": 600                                      # optional, as in route maps
    }

Colours are symbols a-f, mapped to pale fills below; every area also carries its name on the map, so
the colours are never the only way to tell areas apart. An area's `label` is where its name sits inside
the outline: c (centre, the default), n, s, e, w; `labelAt` [lon, lat] overrides it. A point's `label`
is the side its text sits on (n, s, e, w, ne, nw, se, sw), as in route maps. Kinds: sight, station,
airport, port, bus. For crowded airport maps, a point's optional `labelAt` [lon, lat] sets its text anchor
inside the bbox, with a subtle leader back to its marker; `label` still chooses start/middle/end alignment.
A label is `names[lang]`, else the linked guide's name when that guide's English name
equals `name` (`guide` as in route maps), else `name`. Every point's coordinates come from OpenStreetMap
and its `osm` id ("node/1", "way/2", "relation/3") is kept so it can be checked again. Outlines are
approximate by design and the caption says so. `check()` is the input check that tools/validate.py runs.

Airport-to-city maps use the optional "lines" list. Each line joins the named point ids in "via", in
order, with straight segments, not an exact track or road. Modes and strokes come from the existing
route maps. Modes appear in the compact map legend; every option has its own name (translated through
"names") in a key below the SVG, so long service names do not cover stops on a small screen.
The points retain their OSM ids; line names repeat the guide's comparison table without new fares or
times. A city map with lines may have no coloured areas. Existing area maps still require 3-6 areas.

A region map is the same file at country scale, for the country-wide planning guides (best time, first
trip, where to stay): "scale": "country" instead of "city", the land from site/geo/land.json as in route
maps, 2-6 regions whose `shape` (plus `more` rings for islands and detached parts) is the union of their
provinces from Natural Earth's admin-1 file (tools/area_map_build.py, "provinces" in the spec), and points
of kind city (a place the guide names) and gateway (a city with an international airport). The caption
and credit are the region-map ones in site/ui.json.
"""
import html, json, math, re
from pathlib import Path

from routemap import ANCHOR, GEO, ISO, MODES, STROKE, W, Frame, label_xy, ring_path

CITIES = Path(__file__).resolve().parent / 'geo' / 'cities'
CONTENT = Path(__file__).resolve().parent.parent / 'content'
e = html.escape
# fill, outline, text: pale enough for labels to stay readable on top, dark text for contrast
COLORS = {'a': ('#f4c9a8', '#c9772f', '#7f4210'), 'b': ('#b9dcc2', '#3f8f5a', '#24603a'),
          'c': ('#cfcbef', '#6a62b5', '#433b8c'), 'd': ('#f1df98', '#ad8c17', '#5f4d06'),
          'e': ('#f2bccb', '#b8506a', '#83304a'), 'f': ('#d9c6a6', '#8a6d43', '#5a4527')}
KINDS = ['sight', 'station', 'airport', 'port', 'bus', 'city', 'gateway']
PLACES = ('sight', 'city', 'gateway')   # labelled upright; the transport kinds are italic
NO_LEGEND = ('city',)                    # a named dot on a country map needs no legend row
SIDES = set(ANCHOR) | {'c'}
OSM_ID = re.compile(r'(node|way|relation)/\d+')
STYLE = ('<style>.am-sea{fill:#cfe6f3}.am-land{fill:#f7f0de;stroke:#b9ad8f;stroke-width:.8;stroke-linejoin:round}'
         '.am-water{fill:#cfe6f3;stroke:#a9c4d3;stroke-width:.6;stroke-linejoin:round}'
         '.am-area{fill-opacity:.55;stroke-width:1.6;stroke-dasharray:6 3;stroke-linejoin:round}'
         '.am-sight{fill:#22313a;stroke:#fff;stroke-width:2}.am-stop{fill:#fff;stroke:#22313a;stroke-width:2.2}'
         '.am-hub{fill:#22313a;stroke:#fff;stroke-width:1.6}.am-other{fill:#e6e1d3;stroke:#c3baa5;stroke-width:.8;stroke-linejoin:round}'
         'text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;fill:#22313a;paint-order:stroke;stroke:#f7f0de;stroke-width:4px;stroke-linejoin:round}'
         '.am-name{font-size:16px;font-weight:700}.am-point{font-size:13.5px}.am-station{font-size:13.5px;font-style:italic;fill:#3b4a54}'
         '.am-legend rect{fill:#fff;fill-opacity:.9}.am-legend text{font-size:12px;stroke:none}</style>')
POINT_R = 7   # how far a label sits from its marker


def maps_of(data):
    return data['maps'] if 'maps' in data else [data]


_cache = {}


def load(country, slug):
    """The guide's area maps (a list), or [] when it has none."""
    key = (country, slug)
    if key not in _cache:
        f = CONTENT / country / 'areamaps' / f'{slug}.json'
        _cache[key] = maps_of(json.loads(f.read_text())) if f.exists() else []
    return _cache[key]


def city_geo(city):
    f = CITIES / f'{city}.json'
    return json.loads(f.read_text()) if f.exists() else None


def marker(kind, x, y):
    if kind == 'sight':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="am-sight"/>'
    if kind == 'station':
        return f'<rect x="{x - 5.5:.1f}" y="{y - 5.5:.1f}" width="11" height="11" rx="2" class="am-stop"/>'
    if kind == 'city':
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="am-sight"/>'
    if kind in ('airport', 'gateway'):
        return f'<path d="M{x:.1f},{y - 8:.1f}L{x + 8:.1f},{y:.1f}L{x:.1f},{y + 8:.1f}L{x - 8:.1f},{y:.1f}Z" class="am-hub"/>'
    if kind == 'port':
        return f'<path d="M{x:.1f},{y - 7:.1f}L{x + 7:.1f},{y:.1f}L{x:.1f},{y + 7:.1f}L{x - 7:.1f},{y:.1f}Z" class="am-stop"/>'
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" class="am-stop"/>'   # bus terminal


def centroid(pts):
    """Area-weighted centroid of a screen polygon (falls back to the mean for a degenerate one)."""
    a = cx = cy = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        c = x0 * y1 - x1 * y0
        a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    if abs(a) < 1e-9:
        return sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    return cx / (3 * a), cy / (3 * a)


def inside(p, ring):
    """Ray casting; points on the edge count as inside closely enough for this check."""
    x, y = p; hit = False
    for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def text_width(s, size):
    return len(s) * size * 0.56


def wrap(s, limit, size):
    """One line, or two split at ': ' or the space nearest the middle when one line is wider than `limit`."""
    if text_width(s, size) <= limit or ' ' not in s:
        return [s]
    if ': ' in s:
        a, b = s.split(': ', 1)
        return [a + ':', b]
    mid = len(s) / 2
    cut = min((i for i, ch in enumerate(s) if ch == ' '), key=lambda i: abs(i - mid))
    return [s[:cut], s[cut + 1:]]


def layout(m, lang, u, name_of, country):
    """Screen geometry and every label of one map: what render() draws and what overlaps() checks."""
    f = Frame(m['bbox'], m.get('width', W))

    def name(p):
        en = p.get('name') or (name_of(p['guide'], 'en') if p.get('guide') else None)
        if not en:
            raise ValueError(f'area map {country}: {p.get("id", "line")} needs a "name"')
        if p.get('names', {}).get(lang):
            return p['names'][lang]
        if p.get('guide') and name_of(p['guide'], 'en') == en:
            return name_of(p['guide'], lang) or en
        return en

    areas, labels = [], []
    for ar in m['areas']:
        pts = [f.xy(q) for q in ar['shape']]
        more = [[f.xy(q) for q in r] for r in ar.get('more', [])]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        lines = wrap(name(ar), max(150, (max(xs) - min(xs)) * 0.9), 16)
        if ar.get('labelAt'):
            x, y = f.xy(ar['labelAt'])
        else:
            x, y = centroid(pts)
            side = ar.get('label', 'c')
            if side == 'n': y = min(ys) + 22
            elif side == 's': y = max(ys) - 10 - 18 * (len(lines) - 1)
            elif side == 'e': x = max(xs) - 8 - max(text_width(t, 16) for t in lines) / 2
            elif side == 'w': x = min(xs) + 8 + max(text_width(t, 16) for t in lines) / 2
        top = y - 9 * (len(lines) - 1)
        for j, t in enumerate(lines):
            labels.append({'kind': 'area', 'text': t, 'x': x, 'y': top + 18 * j, 'anchor': 'middle', 'size': 16, 'color': ar['color']})
        areas.append((ar, pts, more))
    points, leaders = [], []
    for p in m['points']:
        x, y = f.xy(p['at'])
        lx, ly, anchor = label_xy(x, y, p.get('label', 'e'), POINT_R, 1)
        if p.get('labelAt'):
            lx, ly = f.xy(p['labelAt'])
            anchor = ANCHOR[p.get('label', 'e')][2]
        lb = {'kind': 'point' if p['kind'] in PLACES else 'station', 'text': name(p), 'x': lx, 'y': ly,
              'anchor': anchor, 'size': 13.5, 'id': p['id']}
        labels.append(lb)
        if p.get('labelAt'):
            x0, y0, x1, y1 = box_of(lb)
            end = (max(x0, min(x, x1)), max(y0, min(y, y1)))
            if math.hypot(x - end[0], y - end[1]) > 8:
                leaders.append(((x, y), end))
        points.append((p, x, y))
    used = [k for k in KINDS if k not in NO_LEGEND and any(p['kind'] == k for p in m['points'])]
    lw = 44 + round(6.6 * max(len(u['areaMapKinds'][k]) for k in used)) if used else 0
    lh = 12 + 20 * len(used)
    by_id = {p['id']: (x, y) for p, x, y in points}
    routes = []
    for line in m.get('lines', []):
        routes.append((line, [by_id[pid] for pid in line['via']]))
    line_modes = [mode for mode in MODES if any(line['mode'] == mode for line, _ in routes)]
    if line_modes:
        lw = max(lw, 70 + round(6.6 * max(len(u['routeModes'][mode]) for mode in line_modes)))
        lh += 20 * len(line_modes)
    if line_modes and used:
        lh += 4
    corner = m.get('legend', 'sw')
    lx = 12 if 'w' in corner else f.w - lw - 12
    ly = f.h - lh - 12 if 's' in corner else 12
    return {'frame': f, 'areas': areas, 'points': points, 'labels': labels,
            'lines': routes, 'lineModes': line_modes, 'leaders': leaders,
            'legend': (lx, ly, lw, lh, used), 'name': name}


def box_of(lb):
    w = text_width(lb['text'], lb['size'])
    x0 = {'start': lb['x'], 'end': lb['x'] - w, 'middle': lb['x'] - w / 2}[lb['anchor']]
    return (x0, lb['y'] - lb['size'] * 0.8, x0 + w, lb['y'] + lb['size'] * 0.25)


def overlaps(m, lang, u, name_of, country='?'):
    """Rough layout problems for the preview tool: labels on top of each other, off the canvas, or under the legend."""
    lay = layout(m, lang, u, name_of, country)
    f = lay['frame']; out = []
    boxes = [(lb, box_of(lb)) for lb in lay['labels']]
    for i, (a, ba) in enumerate(boxes):
        if ba[0] < 2 or ba[2] > f.w - 2 or ba[1] < 2 or ba[3] > f.h - 2:
            out.append(f'label "{a["text"]}" runs off the map')
        for b, bb in boxes[i + 1:]:
            if ba[0] < bb[2] and bb[0] < ba[2] and ba[1] < bb[3] and bb[1] < ba[3]:
                out.append(f'labels "{a["text"]}" and "{b["text"]}" overlap')
    for lb, b in boxes:
        for p, x, y in lay['points']:
            if lb.get('id') != p['id'] and b[0] < x + 6 and x - 6 < b[2] and b[1] < y + 6 and y - 6 < b[3]:
                out.append(f'label "{lb["text"]}" covers the marker of {p["id"]}')
    lx, ly, lw, lh, used = lay['legend']
    if used or lay['lineModes']:
        if lx < 2 or ly < 2 or lx + lw > f.w - 2 or ly + lh > f.h - 2:
            out.append('the legend runs off the map')
        for p, x, y in lay['points']:
            if lx - 6 <= x <= lx + lw + 6 and ly - 6 <= y <= ly + lh + 6:
                out.append(f'the legend covers {p["id"]}')
        for lb, b in boxes:
            if b[0] < lx + lw and lx < b[2] and b[1] < ly + lh and ly < b[3]:
                out.append(f'the legend covers the label "{lb["text"]}"')
    return out


def render(m, country, lang, u, name_of, n=1):
    """Return the <figure> for one area map in one language (n numbers the maps of one page)."""
    lay = layout(m, lang, u, name_of, country)
    f = lay['frame']; name = lay['name']
    region = m.get('scale') == 'country'
    geo = None if region else city_geo(m['city'])
    if geo is None and not region:
        raise ValueError(f'area map {country}: no site/geo/cities/{m["city"]}.json (build it with tools/city_geo.py)')
    tid = f'area-map-title-{n}'
    title = (u['regionMapTitle'] if region else u['routeMapTitle'] if lay['lines'] else u['areaMapTitle'])
    title_names = ([name(ar) for ar in m['areas']] or
                   [name(p) for p, _, _ in lay['points'] if p['kind'] == 'airport'] or
                   [name(line) for line, _ in lay['lines']])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f.w} {f.h}" overflow="hidden" role="img" aria-labelledby="{tid}">',
         f'<title id="{tid}">{e(title)}: ' + e(', '.join(title_names)) + '</title>',
         STYLE, f'<rect width="{f.w}" height="{f.h}" class="am-sea"/>']
    if region:
        for iso, rings in GEO['land'].items():
            d = ''.join(ring_path(f, r) for r in rings)
            if d:
                o.append(f'<path d="{d}" class="{"am-land" if iso in (ISO[country], "MINOR") else "am-other"}"/>')
        lakes = ''.join(ring_path(f, r) for r in GEO['lakes'])
        if lakes:
            o.append(f'<path d="{lakes}" class="am-water"/>')
    else:
        land = ''.join(ring_path(f, r) for r in geo.get('land', []))
        if land:
            o.append(f'<path d="{land}" class="am-land"/>')
        water = ''.join(ring_path(f, r) for r in geo.get('water', []))
        if water:
            o.append(f'<path d="{water}" class="am-water" fill-rule="evenodd"/>')   # inner rings (islands in a lake) stay land
    for ar, pts, more in lay['areas']:
        fill, line, _ = COLORS[ar['color']]
        d = ''.join('M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in r) + 'Z' for r in [pts] + more)
        o.append(f'<path d="{d}" class="am-area" fill="{fill}" stroke="{line}"/>')
    for line, pts in lay['lines']:
        d = 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
        o.append(f'<path d="{d}" class="am-line" fill="none" {STROKE[line["mode"]]}/>')
    for (x0, y0), (x1, y1) in lay['leaders']:
        o.append(f'<path d="M{x0:.1f},{y0:.1f}L{x1:.1f},{y1:.1f}" class="am-leader" '
                 'fill="none" stroke="#65747c" stroke-width="1" opacity=".75"/>')
    for p, x, y in lay['points']:
        o.append(marker(p['kind'], x, y))
    for lb in lay['labels']:
        if lb['kind'] == 'area':
            o.append(f'<text x="{lb["x"]:.1f}" y="{lb["y"]:.1f}" text-anchor="middle" class="am-name" style="fill:{COLORS[lb["color"]][2]}">{e(lb["text"])}</text>')
        else:
            cls = 'am-point' if lb['kind'] == 'point' else 'am-station'
            o.append(f'<text x="{lb["x"]:.1f}" y="{lb["y"]:.1f}" text-anchor="{lb["anchor"]}" class="{cls}">{e(lb["text"])}</text>')
    lx, ly, lw, lh, used = lay['legend']
    if used or lay['lineModes']:
        o.append(f'<g class="am-legend"><rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8"/>')
        for j, k in enumerate(used):
            yy = ly + 16 + j * 20
            o.append(marker(k, lx + 18, yy) + f'<text x="{lx + 34}" y="{yy + 4}">{e(u["areaMapKinds"][k])}</text>')
        yy = ly + 16 + 20 * len(used) + (4 if used else 0)
        for mode in lay['lineModes']:
            o.append(f'<path d="M{lx + 12},{yy} h34" fill="none" {STROKE[mode]}/>'
                     f'<text x="{lx + 56}" y="{yy + 4}">{e(u["routeModes"][mode])}</text>')
            yy += 20
        o.append('</g>')
    o.append('</svg>')
    if lay['lines']:
        o.append('<ul class="am-line-key" style="list-style:none;padding:0 19px;margin:12px 0;font-size:13px;line-height:1.5">')
        seen = set()
        for line, _ in lay['lines']:
            key = (line['mode'], name(line))
            if key in seen:
                continue   # one service may have several branches on the map
            seen.add(key)
            swatch = ('<svg viewBox="0 0 44 14" aria-hidden="true" focusable="false" '
                      'style="width:44px;height:14px;display:inline-block;border:0;border-radius:0;flex:none">'
                      f'<path d="M5,7 h34" fill="none" {STROKE[line["mode"]]}/></svg>')
            text = name(line) + ' — ' + u['routeModes'][line['mode']]
            o.append('<li style="display:flex;gap:8px;align-items:baseline">' + swatch + '<span>' + e(text) + '</span></li>')
        o.append('</ul>')
    credit = (f'<a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">{e(u["regionMapCredit" if region else "areaMapCredit"])}'
              f'<span class="sr-only"> — {e(u["newTab"])}</span></a>')
    fid = 'area-map' if n == 1 else f'area-map-{n}'
    caption = u['regionMapCaption' if region else 'airportMapCaption' if lay['lines'] else 'areaMapCaption']
    return f'<figure class="area-map" id="{fid}">' + ''.join(o) + f'<figcaption>{e(caption)} {credit}</figcaption></figure>'


def figures(country, slug, lang, u, name_of):
    """{section index: [figure html, ...]} for one guide in one language."""
    out = {}
    for n, m in enumerate(load(country, slug), 1):
        out.setdefault(m.get('afterSection', 0), []).append(render(m, country, lang, u, name_of, n))
    return out


def check(data, sections=None):
    """Input errors of one areamaps file (a list of strings); `sections` is the guide's section count."""
    errs = []
    if 'maps' in data and not data['maps']:
        return ['"maps" is empty']
    for i, m in enumerate(maps_of(data)):
        where = f'map {i + 1}' if 'maps' in data else 'map'

        def bad(msg):
            errs.append(f'{where}: {msg}')
        region = m.get('scale') == 'country'
        if 'scale' in m and not region:
            bad(f'scale {m["scale"]!r} is not "country"')
        geo = city_geo(m['city']) if isinstance(m.get('city'), str) and not region else None
        if geo is None and not region:
            bad(f'city {m.get("city")!r} has no site/geo/cities/<city>.json')
        box = m.get('bbox')
        if not (isinstance(box, list) and len(box) == 4 and box[0] < box[2] and box[1] < box[3]):
            bad('bbox must be [lon_min, lat_min, lon_max, lat_max]'); continue
        if geo:
            fb, gb = Frame(box, m.get('width', W)).box, geo['bbox']
            if not (gb[0] <= fb[0] and gb[1] <= fb[1] and fb[2] <= gb[2] and fb[3] <= gb[3]):
                bad(f'the background of {m["city"]} does not cover the map: run tools/city_geo.py fetch with this bbox again')

        def in_box(q):
            return isinstance(q, list) and len(q) == 2 and box[0] <= q[0] <= box[2] and box[1] <= q[1] <= box[3]
        areas, ids, colors = {}, set(), []
        lines = m.get('lines', [])
        if not isinstance(lines, list):
            bad('lines must be a list'); lines = []
        if region and lines:
            bad('lines are only supported on city maps')
        minimum = 2 if region else 3
        if not (not region and lines and m.get('areas') == []) and not minimum <= len(m.get('areas', [])) <= 6:
            bad('needs 2-6 regions' if region else 'needs 3-6 areas (or no areas with transport lines)')
        for ar in m.get('areas', []):
            aid = ar.get('id')
            if not aid or aid in ids: bad(f'area id {aid!r} is missing or repeated')
            ids.add(aid)
            if ar.get('color') not in COLORS: bad(f'area {aid}: color {ar.get("color")!r} is not one of a-f')
            colors.append(ar.get('color'))
            if not ar.get('name'): bad(f'area {aid}: no name')
            shape = ar.get('shape', [])
            if len(shape) < 3: bad(f'area {aid}: shape needs at least 3 points')
            if not all(in_box(q) for q in shape): bad(f'area {aid}: shape runs outside the bbox')
            more = ar.get('more', [])
            if not isinstance(more, list) or any(len(r) < 3 or not all(in_box(q) for q in r) for r in more):
                bad(f'area {aid}: every "more" ring needs 3 points inside the bbox')
            if ar.get('label', 'c') not in ('c', 'n', 's', 'e', 'w'): bad(f'area {aid}: label {ar.get("label")!r}')
            if ar.get('labelAt') is not None and not in_box(ar['labelAt']): bad(f'area {aid}: labelAt outside the bbox')
            areas[aid] = [shape] + (more if isinstance(more, list) else [])
        if len(set(colors)) != len(colors):
            bad('two areas share a color')
        for p in m.get('points', []):
            pid = p.get('id')
            if not pid or pid in ids: bad(f'point id {pid!r} is missing or repeated')
            ids.add(pid)
            if p.get('kind') not in KINDS: bad(f'point {pid}: kind {p.get("kind")!r} is not one of {", ".join(KINDS)}')
            if not p.get('name') and not p.get('guide'): bad(f'point {pid}: no name')
            if not in_box(p.get('at')): bad(f'point {pid}: outside the bbox'); continue
            if not OSM_ID.fullmatch(str(p.get('osm', ''))): bad(f'point {pid}: "osm" must be node/N, way/N or relation/N')
            if p.get('label', 'e') not in ANCHOR: bad(f'point {pid}: label {p.get("label")!r}')
            if p.get('labelAt') is not None and not in_box(p['labelAt']): bad(f'point {pid}: labelAt outside the bbox')
            if 'area' in p:
                if p['area'] not in areas: bad(f'point {pid}: unknown area {p["area"]!r}')
                elif not any(len(r) >= 3 and inside(p['at'], r) for r in areas[p['area']]):
                    bad(f'point {pid}: outside its area {p["area"]}')
        for aid in areas:
            if not any(p.get('area') == aid for p in m.get('points', [])):
                bad(f'area {aid}: no point (each area shows its main sight or station)')
        point_ids = {p.get('id') for p in m.get('points', [])}
        for j, line in enumerate(lines, 1):
            if not isinstance(line, dict):
                bad(f'line {j}: must be an object'); continue
            if line.get('mode') not in MODES:
                bad(f'line {j}: mode {line.get("mode")!r} is not one of {", ".join(MODES)}')
            if not isinstance(line.get('name'), str) or not line['name'].strip():
                bad(f'line {j}: no name')
            if 'names' in line and (not isinstance(line['names'], dict) or
                                    not all(isinstance(k, str) and isinstance(v, str) and v.strip()
                                            for k, v in line['names'].items())):
                bad(f'line {j}: names must map language codes to nonempty strings')
            via = line.get('via')
            if not isinstance(via, list) or len(via) < 2 or not all(isinstance(pid, str) for pid in via):
                bad(f'line {j}: via needs at least two point ids'); continue
            if any(pid not in point_ids for pid in via):
                bad(f'line {j}: via names an unknown point')
            if any(a == b for a, b in zip(via, via[1:])):
                bad(f'line {j}: consecutive via points must differ')
        if m.get('legend', 'sw') not in ('sw', 'se', 'nw', 'ne'): bad(f'legend corner {m.get("legend")!r}')
        k = m.get('afterSection', 0)
        if not isinstance(k, int) or k < 0 or (sections is not None and k >= sections):
            bad(f'afterSection {k!r} is not a section of the guide')
    return errs
