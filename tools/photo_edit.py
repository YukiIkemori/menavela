"""Edit the alt text or caption of one approved photo in a country's ledger, under the photo lock.

  python3 tools/photo_edit.py <country> <photo-id> alt|caption "<new text>"
"""
import fcntl, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
country, pid, field, text = sys.argv[1:5]
if field not in ('alt', 'caption'):
    sys.exit('field must be alt or caption')
lock = ROOT / '.locks' / f'photos-{country}.lock'
lock.parent.mkdir(exist_ok=True)
with open(lock, 'w') as fh:
    fcntl.flock(fh, fcntl.LOCK_EX)
    path = ROOT / 'content' / country / 'photos.json'
    ledger = json.loads(path.read_text())
    if pid not in ledger:
        sys.exit(f'unknown photo {pid}')
    ledger[pid][field] = text
    path.write_text(json.dumps(dict(sorted(ledger.items())), ensure_ascii=False, indent=1) + '\n')
print(f'{pid}.{field} updated')
