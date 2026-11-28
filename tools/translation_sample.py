"""Residual sample for a translation check: N random long strings of one language, as a patch_strings packet.

  python3 tools/translation_sample.py COUNTRY LANG [N] [SEED] [--skip slug,slug]

Takes strings whose English is 120+ characters, from every guide (not `sources`), shuffles them with SEED and
writes `.work/qa/COUNTRY/sample-LANG-SEED.json` = [{"file", "path", "text", "en"}]. Proofread it with
`.claude/skills/menavela-precheck-translation/briefs/sample.md` and apply fixes with `tools/patch_strings.py packet`.
Use a new seed for every sample and write it in the edition log: the reviewer draws with a seed you did not use.
Acceptance (skill menavela-review-translation 3b): at most 5 of 150 rows with a real error, at most 1 booking-critical.
"""
import json, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import ROOT, read_json, scalar_entries  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith('--')]
skip = set()
if '--skip' in sys.argv:
    skip = set(sys.argv[sys.argv.index('--skip') + 1].split(','))
    args = [a for a in args if a != sys.argv[sys.argv.index('--skip') + 1]]
if len(args) < 2:
    sys.exit(__doc__)
country, lang = args[0], args[1]
n = int(args[2]) if len(args) > 2 else 150
seed = int(args[3]) if len(args) > 3 else random.randrange(10000)
photos_p = ROOT / 'content' / country / 'photos.json'
photos = read_json(photos_p) if photos_p.exists() else {}
rows = []
for en_p in sorted((ROOT / 'content' / country / 'en').glob('*.json')):
    tr_p = ROOT / 'content' / country / lang / en_p.name
    if en_p.stem in skip or not tr_p.exists():
        continue
    en = dict(scalar_entries(read_json(en_p), photos))
    for path, text in scalar_entries(read_json(tr_p)):
        e = en.get(path, '')
        if len(e) >= 120 and not path.startswith('sources'):
            rows.append({'file': f'content/{country}/{lang}/{en_p.name}', 'path': path, 'text': text, 'en': e})
random.Random(seed).shuffle(rows)
out = ROOT / '.work' / 'qa' / country / f'sample-{lang}-{seed}.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(rows[:n], ensure_ascii=False, indent=1) + '\n')
print(f'{out.relative_to(ROOT)}: {min(n, len(rows))} of {len(rows)} long strings, seed {seed}')
