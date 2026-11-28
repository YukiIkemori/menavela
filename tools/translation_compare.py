"""Show one string in English and every language side by side (cross-language checks).

  python3 tools/translation_compare.py COUNTRY SLUG PATH [LANG ...]
  python3 tools/translation_compare.py indonesia east-java-volcanoes-5-days "sections[2].paragraphs[1]"

Use it when a sentence was misread in one language (the same English is often misread everywhere), and for every
sentence the English precheck listed as hard to translate. SLUG `country` shows the country page.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import ROOT, LANGS, read_json, scalar_entries, country_entries  # noqa: E402

if len(sys.argv) < 4:
    sys.exit(__doc__)
country, slug, path = sys.argv[1:4]
langs = sys.argv[4:] or LANGS
base = ROOT / 'content' / country
photos = read_json(base / 'photos.json') if (base / 'photos.json').exists() else {}
if slug == 'country':
    get = lambda p: dict(country_entries(read_json(p))).get(path, '(missing)')
    print('en:', get(base / 'country.json'))
    files = {l: base / l / 'country.json' for l in langs}
else:
    print('en:', dict(scalar_entries(read_json(base / 'en' / f'{slug}.json'), photos)).get(path, '(missing)'))
    get = lambda p: dict(scalar_entries(read_json(p))).get(path, '(missing)')
    files = {l: base / l / f'{slug}.json' for l in langs}
for l, p in files.items():
    print(f'\n{l}:', get(p) if p.exists() else '(no overlay)')
