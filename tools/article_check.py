"""Check one English article against the release gate before it is published (no build needed).

  python3 tools/article_check.py <country> <slug>

Runs the article and photo checks of validate.py for this article even while its status is
still a draft, and prints only the errors that concern it. Exit code 1 if any. This includes the
inline-link checks ([anchor](country/slug) only, body text only; the target must be an existing English
guide here, and a guide published in that language at release, see tools/inline_links.py).
"""
import os, sys
from pathlib import Path

country, slug = sys.argv[1:3]
os.environ['MENAVELA_CHECK'] = f'{country}/{slug}'
sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate

import json
reg = json.loads((validate.CONTENT / country / 'registry.json').read_text())
if not (validate.CONTENT / country / 'en' / f'{slug}.json').exists() or slug not in {r['slug'] for r in reg}:
    sys.exit(f'ERROR {country}/{slug}: file or registry row missing')
validate.check_articles()
key = f'{country}/{slug}:'
mine = [m for m in validate.errors if m.startswith(key) or (m.startswith(f'{country}:') and f'{slug}-' in m)]
print('\n'.join(f'ERROR {m}' for m in mine) or f'OK {country}/{slug}')
sys.exit(1 if mine else 0)
