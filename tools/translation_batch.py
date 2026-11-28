"""Translate a country in bulk by stable IDs (file + JSON path). Never calls a translation service.

  python3 tools/translation_batch.py extract COUNTRY LANG [--all] [--since REV] [--slugs a,b]
      Inline links: a string may contain [anchor text](country/slug). The markup stays in "english" so the
      translator sees it; translate only the anchor text and keep every target, in the same order
      (translation_check.py fails on a changed target or link count).
      Writes .work/translations/COUNTRY/LANG-result.json: [{"id", "english", "previousEnglish",
      "previousTranslation", "translation": ""}]. Selected by default: every string of an article whose
      overlay is missing, and of an overlay whose sourceModifiedAt differs from the English modifiedAt;
      the country page when its overlay is missing (with --since: its strings changed since REV).
      --since REV  for stale overlays, only strings whose English changed since git revision REV; an overlay
                   whose date still matches is treated as stale when its English changed since REV (same-day edits)
                   (e.g. the commit the overlays were translated from); unchanged ones keep their text.
      --all        every string of every article (a full retranslation).
  python3 tools/translation_batch.py split COUNTRY LANG N
      Splits the result file into N whole-article chunks LANG-part-NN.json of similar size.
  python3 tools/translation_batch.py apply COUNTRY LANG RESULT.json
      RESULT.json is the extracted list with every "translation" filled, or a plain {"id": translation} map.
      Fills every translation into content/COUNTRY/LANG/*.json (creating overlays as needed), touching
      only the articles named in RESULT.json, so chunks can be applied by several agents in parallel.
      Then run: MENAVELA_TRANSLATOR="<who>" python3 tools/translation_check.py --stamp COUNTRY LANG SLUG...
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import (ROOT, country_entries, country_skeleton, get_path, read_json, scalar_entries,  # noqa: E402
                           set_path, translated_skeleton)


def at_rev(rev, rel):
    proc = subprocess.run(['git', 'show', f'{rev}:{rel}'], cwd=ROOT, text=True, capture_output=True)
    return json.loads(proc.stdout) if proc.returncode == 0 else {}


def result_path(country, lang):
    return ROOT / '.work' / 'translations' / country / f'{lang}-result.json'


def extract(country, lang, everything=False, since=None, slugs=None):
    folder = ROOT / 'content' / country
    photos = read_json(folder / 'photos.json')
    old_photos = at_rev(since, f'content/{country}/photos.json') if since else {}
    records = []
    for en_path in sorted((folder / 'en').glob('*.json')):
        if slugs and en_path.stem not in slugs:
            continue
        en = read_json(en_path)
        tr_path = folder / lang / en_path.name
        tr = read_json(tr_path) if tr_path.exists() else {}
        if not everything and tr and tr.get('sourceModifiedAt') == en.get('modifiedAt'):
            # same-day edits keep the date: with --since, an English change since REV still counts as stale
            if not since or dict(scalar_entries(at_rev(since, f'content/{country}/en/{en_path.name}') or {}, old_photos)) \
                    == dict(scalar_entries(en, photos)):
                continue
        old_values = {}
        if since and tr and not everything:
            old_values = dict(scalar_entries(at_rev(since, f'content/{country}/en/{en_path.name}'), old_photos))
        for path, value in scalar_entries(en, photos):
            prev = get_path(tr, path, '')
            if old_values and old_values.get(path) == value and prev:
                continue
            records.append({'id': f'{en_path.name}#{path}', 'english': value,
                            'previousEnglish': old_values.get(path, ''), 'previousTranslation': prev, 'translation': ''})
    en_country, tr_country = folder / 'country.json', folder / lang / 'country.json'
    if en_country.exists() and not slugs:
        tr = read_json(tr_country) if tr_country.exists() else {}
        old_country = {}
        if tr and not everything:  # an existing country overlay is refreshed only with --since
            old_country = dict(country_entries(at_rev(since, f'content/{country}/country.json'))) if since else None
        for path, value in country_entries(read_json(en_country)) if old_country is not None else ():
            if old_country and old_country.get(path) == value and get_path(tr, path, ''):
                continue
            records.append({'id': f'country.json#{path}', 'english': value, 'previousEnglish': '',
                            'previousTranslation': get_path(tr, path, ''), 'translation': ''})
    target = result_path(country, lang)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n')
    print(f'{target.relative_to(ROOT)}: {len(records)} records, {sum(len(r["english"]) for r in records)} English characters, '
          f'{len({r["id"].split("#")[0] for r in records})} files')


def split(country, lang, parts):
    source = result_path(country, lang)
    by_file = {}
    for row in read_json(source):
        by_file.setdefault(row['id'].split('#', 1)[0], []).append(row)
    buckets, weights = [[] for _ in range(parts)], [0] * parts
    for _, rows in sorted(by_file.items(), key=lambda kv: -sum(len(r['english']) for r in kv[1])):
        i = min(range(parts), key=weights.__getitem__)
        buckets[i].extend(rows)
        weights[i] += sum(len(r['english']) for r in rows)
    for i, rows in enumerate(buckets, 1):
        if not rows:
            continue
        target = source.with_name(f'{lang}-part-{i:02d}.json')
        target.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + '\n')
        print(f'{target.relative_to(ROOT)}: {len(rows)} records, {weights[i - 1]} English characters')


def apply(country, lang, result):
    records = read_json(result)
    if isinstance(records, dict):  # {"file.json#path": translation}
        records = [{'id': k, 'english': '?', 'translation': v} for k, v in records.items()]
    if len({r['id'] for r in records}) != len(records):
        sys.exit('duplicate result IDs')
    empty = [r['id'] for r in records if not str(r.get('translation', '')).strip() and r.get('english', '').strip()]
    if empty:
        sys.exit(f'{len(empty)} records have no translation, e.g. {empty[:3]}')
    by_file = {}
    for r in records:
        name, path = r['id'].split('#', 1)
        by_file.setdefault(name, []).append((path, r['translation']))
    folder = ROOT / 'content' / country
    photos = read_json(folder / 'photos.json')
    (folder / lang).mkdir(exist_ok=True)
    for name, changes in sorted(by_file.items()):
        tr_path = folder / lang / name
        old = read_json(tr_path) if tr_path.exists() else {}
        if name == 'country.json':
            out = country_skeleton(read_json(folder / name), old)
        else:
            en = read_json(folder / 'en' / name)
            # review is left out on purpose: translation_check.py --stamp records translator and date.
            out = {'lang': lang, 'source': en['slug'], 'sourceModifiedAt': en['modifiedAt'], **translated_skeleton(en, old, photos)}
        for path, value in changes:
            if get_path(out, path, None) is None:
                sys.exit(f'{name}#{path}: no such slot in the English (re-extract)')
            set_path(out, path, value)
        tr_path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    slugs = ' '.join(sorted(Path(n).stem for n in by_file if n != 'country.json'))
    print(f'applied {len(records)} strings to {len(by_file)} {lang} files')
    print(f'next: MENAVELA_TRANSLATOR="<who>" python3 tools/translation_check.py --stamp {country} {lang} {slugs}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('action', choices=('extract', 'split', 'apply'))
    ap.add_argument('country')
    ap.add_argument('lang')
    ap.add_argument('arg', nargs='?', help='split: N parts; apply: result JSON')
    ap.add_argument('--all', action='store_true')
    ap.add_argument('--since')
    ap.add_argument('--slugs')
    a = ap.parse_args()
    if a.action == 'extract':
        extract(a.country, a.lang, a.all, a.since, set(a.slugs.split(',')) if a.slugs else None)
    elif a.action == 'split':
        split(a.country, a.lang, int(a.arg or 6))
    elif not a.arg:
        ap.error('apply needs RESULT.json')
    else:
        apply(a.country, a.lang, a.arg)


if __name__ == '__main__':
    main()
