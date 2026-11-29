"""Route maps for itinerary guides: an inline SVG drawn from real coordinates.

Data lives in content/<country>/routemaps/<slug>.json (one file per itinerary guide):

    {
      "stops": [   # overnight bases in travel order; numbered 1, 2, 3 ...
        {"id": "taipei", "at": [121.517, 25.048], "guide": "taipei", "nights": [3, 1], "label": "n"},
        ...
      ],
      "via": [     # small open circles: day trips, stop-overs, hubs where you change
        {"id": "shifen", "at": [121.775, 25.042], "name": "Shifen", "label": "s"}
      ],
      "legs": [    # drawn in order; a path mixes stop/via ids and [lon, lat] waypoints
        {"mode": "train", "path": ["taipei", [121.81, 25.10], "hualien"]},
        {"mode": "train", "path": ["taipei", "shifen"], "daytrip": true}
      ],
      "bbox": [lon_min, lat_min, lon_max, lat_max],   # optional; default fits every point
      "legend": "sw",                                 # optional corner: sw, se, nw, ne
      "width": 600                                    # optional; a wider canvas makes labels smaller for a crowded route
    }

A label is `names[lang]`, else the linked guide's name in that language when that guide's English
name equals `name` (`guide` is a slug of the same country or "country/slug"), else `name`.
`label` is the side the text sits on: n, s, e, w, ne, nw, se, sw.
Modes: train, hsr (high-speed rail), road (bus, car, taxi, cable car), ferry, flight, walk (a trek).
A flight is an arc; "bend": -1 on the leg curves it the other way.
A point may set `indexGuide: false` when its linked guide is only a transport origin or
interchange; the point still renders normally, but does not enter the itinerary visit index.
Waypoints keep a line on land along the real corridor; positions are approximate by design,
and the caption says so. Land and lakes come from site/geo/land.json (Natural Earth).
"""
import html, json, math
from pathlib import Path

GEO = json.loads((Path(__file__).resolve().parent / 'geo' / 'land.json').read_text())
ISO = {'uae': 'ARE', 'oman': 'OMN', 'jordan': 'JOR', 'egypt': 'EGY', 'morocco': 'MAR', 'turkey': 'TUR',
       'saudi-arabia': 'SAU', 'qatar': 'QAT', 'bahrain': 'BHR'}
MODES = ['train', 'hsr', 'road', 'ferry', 'flight', 'walk']
STROKE = {
    'train': 'stroke="#1f6f8b" stroke-width="3.5"',
    'hsr': 'stroke="#b8323c" stroke-width="4.5"',
    'road': 'stroke="#d9741a" stroke-width="3.5" stroke-dasharray="1.5 6" stroke-linecap="round"',
    'ferry': 'stroke="#2f7fc1" stroke-width="3" stroke-dasharray="9 5"',
    'flight': 'stroke="#6b6f7a" stroke-width="2.2" stroke-dasharray="3 5"',
    'walk': 'stroke="#4f7a3a" stroke-width="3" stroke-dasharray="7 4 1.5 4" stroke-linecap="round"',
}
W = 600
PAD = 34
e = html.escape
# Inside the SVG so a map file opened on its own (tools/route_map_preview.py) looks like the page.
STYLE = ('<style>.rm-sea{fill:#cfe6f3}.rm-home{fill:#f7f0de;stroke:#b9ad8f;stroke-width:1;stroke-linejoin:round}'
         '.rm-land{fill:#e6e1d3;stroke:#c3baa5;stroke-width:.8;stroke-linejoin:round}.rm-lake{fill:#cfe6f3;stroke:#a9c4d3;stroke-width:.6}'
         '.rm-stop{fill:#22313a;stroke:#fff;stroke-width:2.5}.rm-via{fill:#fff;stroke:#3b4a54;stroke-width:2}'
         'text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif;fill:#22313a;paint-order:stroke;stroke:#f7f0de;stroke-width:4px;stroke-linejoin:round}'
         '.rm-num{font-size:12.5px;font-weight:700;fill:#fff;stroke:none}.rm-name{font-size:17px;font-weight:700}'
         '.rm-nights{font-size:13.5px;fill:#55636c}.rm-minor{font-size:13.5px;fill:#3b4a54}'
         '.rm-legend rect{fill:#fff;fill-opacity:.9}.rm-legend text{font-size:12px;stroke:none}</style>')


def plural(lang, n):
    if lang == 'fr':
        return 'one' if n <= 1 else 'other'
    if lang in ('pl', 'cs'):
        if n == 1:
            return 'one'
        if 2 <= n % 10 <= 4 and not (lang == 'pl' and 12 <= n % 100 <= 14):
            return 'few'
        return 'other'
    if lang == 'ro':
        return 'one' if n == 1 else ('few' if n == 0 or 1 <= n % 100 <= 19 else 'other')
    return 'one' if n == 1 else 'other'


def nights_parts(u, lang, nights):
    # A base visited twice ("nights": [3, 1]) reads "3 nights + 1 night": each stay takes its own plural form.
    forms = u['routeNights']
    return [forms.get(plural(lang, n), forms['other']).replace('{n}', str(n)) for n in (nights if isinstance(nights, list) else [nights])]


def nights_text(u, lang, nights):
    return ' + '.join(nights_parts(u, lang, nights))


def nights_lines(u, lang, nights, x, anchor, width):
    """The nights under a name: one line, or one line per stay ("3 nights +" / "1 night") when one line would run off the map."""
    one = nights_text(u, lang, nights)
    w = len(one) * 7.2   # rough width of .rm-nights text
    lo = {'start': x, 'end': x - w, 'middle': x - w / 2}[anchor]
    if lo >= 4 and lo + w <= width - 4:
        return [one]
    parts = nights_parts(u, lang, nights)
    return [t + ' +' for t in parts[:-1]] + parts[-1:]


def clip(ring, box):
    """Sutherland-Hodgman: clip a closed ring to an axis-aligned box (x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    edges = [(lambda p: p[0] >= x0, lambda a, b: (x0, a[1] + (b[1] - a[1]) * (x0 - a[0]) / (b[0] - a[0]))),
             (lambda p: p[0] <= x1, lambda a, b: (x1, a[1] + (b[1] - a[1]) * (x1 - a[0]) / (b[0] - a[0]))),
             (lambda p: p[1] >= y0, lambda a, b: (a[0] + (b[0] - a[0]) * (y0 - a[1]) / (b[1] - a[1]), y0)),
             (lambda p: p[1] <= y1, lambda a, b: (a[0] + (b[0] - a[0]) * (y1 - a[1]) / (b[1] - a[1]), y1))]
    out = ring
    for ins, cut in edges:
        if not out:
            break
        src, out = out, []
        for i, cur in enumerate(src):
            prev = src[i - 1]
            if ins(cur):
                if not ins(prev):
                    out.append(cut(prev, cur))
                out.append(cur)
            elif ins(prev):
                out.append(cut(prev, cur))
    return out


class Frame:
    def __init__(self, box, width=W):
        lon0, lat0, lon1, lat1 = box
        self.k = math.cos(math.radians((lat0 + lat1) / 2))
        w = (lon1 - lon0) * self.k; h = lat1 - lat0
        # keep the picture between 3:2 landscape and 1:2 portrait by widening the box
        if h / w > 2:
            grow = (h / 2 - w) / self.k / 2; lon0 -= grow; lon1 += grow
        elif w / h > 1.5:
            grow = (w / 1.5 - h) / 2; lat0 -= grow; lat1 += grow
        self.box = (lon0, lat0, lon1, lat1)
        self.w = width
        self.s = (width - 2 * PAD) / ((lon1 - lon0) * self.k)
        self.h = round((lat1 - lat0) * self.s + 2 * PAD)

    def xy(self, p):
        return (PAD + (p[0] - self.box[0]) * self.k * self.s, PAD + (self.box[3] - p[1]) * self.s)


def ring_path(f, ring):
    margin = 40 / f.s / f.k
    b = f.box
    pts = clip([tuple(p) for p in ring], (b[0] - margin, b[1] - margin, b[2] + margin, b[3] + margin))
    if len(pts) < 3:
        return ''
    # Points closer than 2 px are dropped and the rest written as relative steps on a 0.1 px grid: the coast
    # outlines were most of an itinerary page's HTML (up to 100 KB, 2026-10-25 audit).
    out, last = [], None
    for p in pts:
        x, y = (round(v, 1) for v in f.xy(p))
        if last is None:
            out.append(f'M{num(x)},{num(y)}l'); last = (x, y)
        elif abs(x - last[0]) + abs(y - last[1]) >= 2:
            dx, dy = round(x - last[0], 1), round(y - last[1], 1)
            out.append(num(dx) + ('' if dy < 0 else ',') + num(dy) + ' '); last = (x, y)
    return ''.join(out).rstrip() + 'z' if len(out) >= 3 else ''


def num(v):
    """Shortest SVG number: 3 not 3.0, .5 not 0.5, -.5 not -0.5."""
    t = f'{v:.1f}'.rstrip('0').rstrip('.')
    return '0' if t in ('', '-0') else t.replace('0.', '.', 1) if t.startswith(('0.', '-0.')) else t


def smooth(points):
    """Catmull-Rom through screen points, as cubic Bezier path data."""
    p = points
    d = f'M{p[0][0]:.1f},{p[0][1]:.1f}'
    for i in range(len(p) - 1):
        p0 = p[i - 1] if i else p[i]
        p1, p2 = p[i], p[i + 1]
        p3 = p[i + 2] if i + 2 < len(p) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f' C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}'
    return d


def arc(a, b, bend=1):
    """A flight: one gentle curve between two screen points."""
    mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    dx, dy = b[0] - a[0], b[1] - a[1]
    cx, cy = mx - dy * 0.18 * bend, my + dx * 0.18 * bend
    return f'M{a[0]:.1f},{a[1]:.1f} Q{cx:.1f},{cy:.1f} {b[0]:.1f},{b[1]:.1f}'


ANCHOR = {'n': (0, -1, 'middle'), 's': (0, 1, 'middle'), 'e': (1, 0, 'start'), 'w': (-1, 0, 'end'),
          'ne': (0.8, -0.7, 'start'), 'nw': (-0.8, -0.7, 'end'), 'se': (0.8, 0.7, 'start'), 'sw': (-0.8, 0.7, 'end')}


def label_xy(x, y, side, r, lines):
    dx, dy, anchor = ANCHOR[side]
    lx = x + dx * (r + 5)
    if dy < 0:
        top = y - r - 6 - (lines - 1) * 16 if dx == 0 else y - 4 - (lines - 1) * 16
    elif dy > 0:
        top = y + r + 17 if dx == 0 else y + 16
    else:
        top = y + 5 - (lines - 1) * 8
    return lx, top, anchor


def fit(x, lx, anchor, r, text, size, width):
    """Keep a label inside the viewBox: flip a side label that would run past the edge to the other side of its
    marker, and slide a centred one inwards (long fi/hu labels were clipped, 2026-11-02 audit)."""
    w = len(text) * size * 0.56
    if anchor == 'start' and lx + w > width - 4 and x - (lx - x) - w >= 4:
        return x - (lx - x), 'end'
    if anchor == 'end' and lx - w < 4 and x + (x - lx) + w <= width - 4:
        return x + (x - lx), 'start'
    if anchor == 'middle':
        return min(max(lx, w / 2 + 4), width - w / 2 - 4), anchor
    return lx, anchor


def points_of(route):
    pts = [s['at'] for s in route['stops']] + [v['at'] for v in route.get('via', [])]
    for leg in route['legs']:
        pts += [p for p in leg['path'] if isinstance(p, list)]
    return pts


def stop_name(p, country, lang, name_of):
    """A stop's label in `lang`. A guide's translated name is used only when the guide is about exactly this place
    (its English name equals the stop's); "Taitung, Zhiben and the east coast" is not a map label."""
    en = p.get('name') or (name_of(p['guide'], 'en') if p.get('guide') else None)
    if not en:
        raise ValueError(f'route map {country}: {p["id"]} needs a "name" (its guide is not published)')
    if p.get('names', {}).get(lang):
        return p['names'][lang]
    if p.get('guide') and name_of(p['guide'], 'en') == en:
        return name_of(p['guide'], lang) or en
    return en


_BASE = {}   # (box, width, home country) -> land and lake <path>s; the same map is drawn in every language


def base_layers(f, home):
    """Coast and lake outlines clipped to the frame. Clipping was ~half of the build's CPU time when it was
    redone for each of the 14 languages of every itinerary; the result does not depend on the language."""
    key = (tuple(f.box), f.w, home)
    if key not in _BASE:
        out = []
        for iso, rings in GEO['land'].items():
            d = ''.join(ring_path(f, r) for r in rings)
            if d:
                out.append(f'<path d="{d}" class="{"rm-home" if iso in (home, 'MINOR') else "rm-land"}"/>')
        lakes = ''.join(ring_path(f, r) for r in GEO['lakes'])
        if lakes:
            out.append(f'<path d="{lakes}" class="rm-lake"/>')
        _BASE[key] = out
    return _BASE[key]


def render(route, country, lang, u, name_of):
    """Return the <figure> for one itinerary in one language. `name_of(guide_ref, lang)` gives a guide's name or None."""
    pts = points_of(route)
    if route.get('bbox'):
        box = route['bbox']
    else:
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        mx = max(0.25, (max(xs) - min(xs)) * 0.12); my = max(0.2, (max(ys) - min(ys)) * 0.08)
        box = (min(xs) - mx * 1.6, min(ys) - my, max(xs) + mx * 1.6, max(ys) + my)
    f = Frame(box, route.get('width', W))
    home = ISO[country]
    places = {s['id']: s for s in route['stops']}
    places.update({v['id']: v for v in route.get('via', [])})

    def name(p):
        return stop_name(p, country, lang, name_of)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f.w} {f.h}" overflow="hidden" role="img" aria-labelledby="route-map-title">',
         f'<title id="route-map-title">{e(u["routeMapTitle"])}: ' + e(' → '.join(name(s) for s in route['stops'])) + '</title>',
         STYLE, f'<rect width="{f.w}" height="{f.h}" class="rm-sea"/>']
    o += base_layers(f, home)
    for leg in route['legs']:
        bad = [p for p in leg['path'] if isinstance(p, str) and p not in places]
        if leg['mode'] not in MODES or bad or len(leg['path']) < 2:
            raise ValueError(f'route map {country}: bad leg {leg}')
    used, drawn = [], set()
    for leg in route['legs']:
        mode = leg['mode']
        # an out-and-back on the same line is drawn once: two dotted lines on top of each other read as solid
        key = (mode, tuple(tuple(p) if isinstance(p, list) else p for p in leg['path']))
        if (mode, key[1][::-1]) in drawn or key in drawn:
            continue
        drawn.add(key)
        screen = [f.xy(places[p]['at'] if isinstance(p, str) else p) for p in leg['path']]
        # a leg hidden under the markers (a few km at country scale) does not earn a legend row
        if mode not in used and sum(math.dist(a, b) for a, b in zip(screen, screen[1:])) > 24:
            used.append(mode)
        d = arc(screen[0], screen[-1], leg.get('bend', 1)) if mode == 'flight' and len(screen) == 2 else smooth(screen)
        extra = ' stroke-opacity="0.75" stroke-dasharray="6 5"' if leg.get('daytrip') and mode in ('train', 'hsr') else ''
        o.append(f'<path d="{d}" fill="none" {STROKE[mode]}{extra}/>')
    text = []
    for v in route.get('via', []):
        x, y = f.xy(v['at'])
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="rm-via"/>')
        lx, ly, anchor = label_xy(x, y, v.get('label', 'e'), 5, 1)
        lx, anchor = fit(x, lx, anchor, 5, name(v), 13.5, f.w)
        text.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="rm-minor">{e(name(v))}</text>')
    for i, s in enumerate(route['stops'], 1):
        x, y = f.xy(s['at'])
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" class="rm-stop"/><text x="{x:.1f}" y="{y + 4.5:.1f}" text-anchor="middle" class="rm-num">{i}</text>')
        side = s.get('label', 'e')
        nl = nights_lines(u, lang, s['nights'], x + ANCHOR[side][0] * 16, ANCHOR[side][2], f.w) if s.get('nights') else []
        lx, ly, anchor = label_xy(x, y, side, 11, 1 + len(nl))
        lx, anchor = fit(x, lx, anchor, 11, max([name(s)] + nl, key=len), 17, f.w)
        text.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="{anchor}" class="rm-name">{e(name(s))}</text>')
        for j, t in enumerate(nl, 1):
            text.append(f'<text x="{lx:.1f}" y="{ly + 16 * j:.1f}" text-anchor="{anchor}" class="rm-nights">{e(t)}</text>')
    o += text
    # legend: only the modes this route uses
    rows = [m for m in MODES if m in used]
    lw, lh = 70 + round(6.6 * max(len(u['routeModes'][m]) for m in rows)), 16 + 22 * len(rows)
    corner = route.get('legend', 'sw')
    lx = 12 if 'w' in corner else f.w - lw - 12
    ly = f.h - lh - 12 if 's' in corner else 12
    o.append(f'<g class="rm-legend"><rect x="{lx}" y="{ly}" width="{lw}" height="{lh}" rx="8"/>')
    for j, m in enumerate(rows):
        yy = ly + 19 + j * 22
        o.append(f'<path d="M{lx + 12},{yy} h34" fill="none" {STROKE[m]}/><text x="{lx + 56}" y="{yy + 4}">{e(u["routeModes"][m])}</text>')
    o.append('</g></svg>')
    return (f'<figure class="route-map" id="route-map">' + ''.join(o)
            + f'<figcaption>{e(u["routeMapCaption"])} {e(u["routeMapCredit"])}</figcaption></figure>')
