"""Render one itinerary's route map to SVG (and PNG with Playwright) for a visual check.

    python3 tools/route_map_preview.py COUNTRY SLUG [LANG ...] [--out DIR]

Reads content/<country>/routemaps/<slug>.json through the site generator, so names and
labels are exactly what the page shows. Writes <out>/<country>-<slug>-<lang>.svg/.png
(default out: $MENAVELA_SCRATCH or /tmp). Look at every PNG before committing a map.
"""
import argparse, os, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'site'))
import generate as g  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('country'); ap.add_argument('slug'); ap.add_argument('langs', nargs='*', default=['en'])
ap.add_argument('--out', default=os.environ.get('MENAVELA_SCRATCH', '/tmp'))
args = ap.parse_args()
out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
g.COUNTRIES.clear(); g.COUNTRIES.update({s: c for s in g.SLUGS if (c := g.load_country(s))})
data = g.COUNTRIES[args.country]
files = []
for lang in args.langs:
    a = data['byLang'].get(lang, {}).get(args.slug)
    if not a:
        print(f'{lang}: no published page'); continue
    fig = g.route_map(lang, data, a)
    if not fig:
        sys.exit(f'no route map for {args.country}/{args.slug}')
    svg = fig[fig.index('<svg'):fig.index('</svg>') + 6]
    vw, vh = svg.split('viewBox="', 1)[1].split('"', 1)[0].split()[2:]
    svg = svg.replace('<svg ', f'<svg width="{vw}" height="{vh}" ', 1)
    f = out / f'{args.country}-{args.slug}-{lang}.svg'
    f.write_text(svg); files.append(str(f)); print(f)
js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});"
      "for(const f of process.argv.slice(1)){await p.goto('file://'+f);await (await p.$('svg')).screenshot({path:f.replace(/\\.svg$/,'.png')});}await b.close();})();")
npm_root = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()
r = subprocess.run(['node', '-e', js, *files], env={**os.environ, 'NODE_PATH': npm_root})
if r.returncode == 0:
    print('PNG written next to each SVG')
