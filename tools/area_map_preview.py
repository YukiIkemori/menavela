"""Render one guide's area maps to SVG and PNG (with Playwright) for a visual check.

    python3 tools/area_map_preview.py COUNTRY SLUG [LANG ...] [--mobile] [--out DIR]

Reads content/<country>/areamaps/<slug>.json through the site generator, so names and labels are exactly
what the page shows. Writes <out>/<country>-<slug>-<lang>[-N].svg/.png (default out: $MENAVELA_SCRATCH or
/tmp) and prints the layout warnings of site/areamap.overlaps() (labels on top of each other, off the map,
under the legend). --mobile also writes <...>-390.png: the figure with its caption at a 390 px phone width,
styled by site/assets/style.css. Look at every PNG in English, one long-label language (de or fi) and at
390 px before committing a map.
"""
import argparse, json, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'site'))
import generate as g  # noqa: E402
import areamap  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('country'); ap.add_argument('slug'); ap.add_argument('langs', nargs='*', default=['en'])
ap.add_argument('--mobile', action='store_true')
ap.add_argument('--out', default=os.environ.get('MENAVELA_SCRATCH', '/tmp'))
args = ap.parse_args()
out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
g.COUNTRIES.clear(); g.COUNTRIES.update({args.country: g.load_country(args.country)})   # labels of other countries' guides fall back to `name`
data = g.COUNTRIES[args.country]
maps = areamap.load(args.country, args.slug)
if not maps:
    sys.exit(f'no area map for {args.country}/{args.slug}')


def name_of(ref, code):
    cd, rs = (g.COUNTRIES.get(ref.split('/', 1)[0]), ref.split('/', 1)[1]) if '/' in ref else (data, ref)
    a = cd and (cd['byLang'].get(code, {}).get(rs) or (cd['bySlug'].get(rs) if code == 'en' else None))
    return a['name'] if a else None


css = (ROOT / 'site' / 'assets' / 'style.css').read_text()
svgs, pages = [], []
for lang in args.langs:
    if args.slug not in data['byLang'].get(lang, {}) and lang != 'en':
        print(f'{lang}: the guide is not live in this language; labels fall back to English')
    for n, m in enumerate(maps, 1):
        stem = f'{args.country}-{args.slug}-{lang}' + (f'-{n}' if len(maps) > 1 else '')
        for w in areamap.overlaps(m, lang, g.UI[lang], name_of, args.country):
            print(f'WARN {stem}: {w}')
        fig = areamap.render(m, args.country, lang, g.UI[lang], name_of, n)
        svg = fig[fig.index('<svg'):fig.index('</svg>') + 6]
        vw, vh = svg.split('viewBox="', 1)[1].split('"', 1)[0].split()[2:]
        f = out / f'{stem}.svg'
        f.write_text(svg.replace('<svg ', f'<svg width="{vw}" height="{vh}" ', 1)); svgs.append(str(f)); print(f)
        if args.mobile:
            h = out / f'{stem}-390.html'
            h.write_text(f'<!doctype html><meta charset="utf-8"><style>{css}</style><body><div class="guide-body" style="padding:0 19px">{fig}</div></body>')
            pages.append(str(h))
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
      "const p=await b.newPage({deviceScaleFactor:2});"
      "const q=await b.newPage({viewport:{width:390,height:900},deviceScaleFactor:2});"
      "const [svgs,pages]=JSON.parse(process.argv[1]);"
      "for(const f of svgs){await p.goto('file://'+f);await (await p.$('svg')).screenshot({path:f.replace(/\\.svg$/,'.png')});}"
      "for(const f of pages){await q.goto('file://'+f);await q.screenshot({path:f.replace(/\\.html$/,'.png'),fullPage:true});}"
      "await b.close();})();")
npm_root = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
r = subprocess.run(['node', '-e', js, json.dumps([svgs, pages])], env={**os.environ, 'NODE_PATH': npm_root})
if r.returncode == 0:
    print('PNG written next to each SVG' + (' and each 390 px page' if pages else ''))
