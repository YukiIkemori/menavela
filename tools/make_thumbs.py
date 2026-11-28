"""Make the 480 px card thumbnails (<id>-480.webp) that guide cards and front-page cards load.

  python3 tools/make_thumbs.py

Cards are about 420 px wide on desktop, so the 800 px versions they used to load sent several
times more bytes than needed. Front-page hero images also get an 800 px copy for phones.
Article hero photos and front-page images got a 1200 px copy (quality 70) while originals were
1600 px (2026-10-24 site audit). Since 2026-11-11 the originals themselves are at most 1200 px wide,
so no copy is made when the source is not wider than the copy would be.
Existing thumbnails are left alone; run again after adding articles.
"""
import json
import re
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'site' / 'assets'
WIDTH = 480
MODERN = re.compile(r'^(CC0|Public domain|CC BY(-SA)? 4\.0)$')


def thumb(src, width=WIDTH, quality=72):
    dest = src.with_name(src.stem + f'-{width}.webp')
    if dest.exists() or not src.exists():
        return 0
    im = Image.open(src)
    if im.width <= width:   # the original is already this size: a copy would only duplicate it
        return 0
    im.thumbnail((width, width * 2), Image.LANCZOS)
    im.save(dest, 'WEBP', quality=quality, method=6)
    return 1


made = 0
for country in sorted(p for p in (ROOT / 'content').iterdir() if (p / 'en').is_dir()):
    for f in (country / 'en').glob('*.json'):
        a = json.loads(f.read_text())
        if a.get('photos'):
            hero = ASSETS / 'photos' / country.name / f'{a["photos"][0]}.webp'
            made += thumb(hero)
            made += thumb(hero, 1200, 70)
            # Cards use the first photo under a CC 4.0, CC0 or public-domain licence (generate.card_photo).
            photos = json.loads((country / 'photos.json').read_text()) if (country / 'photos.json').exists() else {}
            card = next((p for p in a['photos'] if MODERN.match(photos.get(p, {}).get('license', ''))), None)
            if card and card != a['photos'][0]:
                made += thumb(ASSETS / 'photos' / country.name / f'{card}.webp')
for img in json.loads((ROOT / 'site' / 'image-licenses.json').read_text()).values():
    made += thumb(ASSETS / img['file'])
    made += thumb(ASSETS / img['file'], 800)  # phone-sized copy of the home and country-page hero
    made += thumb(ASSETS / img['file'], 1200, 70)
print(f'{made} thumbnails made')
