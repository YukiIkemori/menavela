"""Make the 1200 x 630 JPEG share images (site/assets/og/<country>.jpg) for the home and country pages.

  python3 tools/make_og.py

Facebook, X, LinkedIn and chat apps show link previews at about 1.91:1 and handle JPEG everywhere,
so the front-page hero of each country (image-licenses.json) is centre-cropped to that shape.
Guide pages use their own hero photo instead. Existing files are left alone; delete one to remake it.
"""
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'site' / 'assets'
W, H = 1200, 630

made = 0
(ASSETS / 'og').mkdir(exist_ok=True)
for country, img in json.loads((ROOT / 'site' / 'image-licenses.json').read_text()).items():
    dest = ASSETS / 'og' / f'{country}.jpg'
    if dest.exists():
        continue
    im = Image.open(ASSETS / img['file']).convert('RGB')
    w, h = im.size
    cw, ch = (w, round(w * H / W)) if w / h < W / H else (round(h * W / H), h)
    left, top = (w - cw) // 2, (h - ch) // 2
    im.crop((left, top, left + cw, top + ch)).resize((W, H), Image.LANCZOS).save(dest, 'JPEG', quality=82, optimize=True, progressive=True)
    made += 1
print(f'{made} share images made')
