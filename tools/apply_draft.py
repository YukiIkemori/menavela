"""Merge a draft (a Python file defining UPDATE = {...}) into content/<country>/en/<slug>.json.
Keeps the article's existing "photos" list. Usage: apply_draft.py <country> <slug> <draft.py>"""
import json, runpy, sys
from pathlib import Path
country, slug, draft = sys.argv[1:4]
p = Path(__file__).resolve().parents[1] / 'content' / country / 'en' / f'{slug}.json'
a = json.loads(p.read_text())
upd = runpy.run_path(draft)['UPDATE']
upd.pop('photos', None)
a.update(upd)
a.pop('photoQueries', None)
p.write_text(json.dumps(a, ensure_ascii=False, indent=1) + '\n')
print(f'{slug}: {len(a["sections"])} sections, {len(a["food"])} food, {len(a["faqs"])} faqs, {len(a.get("photos", []))} photos, status {a["review"]["status"]}')
