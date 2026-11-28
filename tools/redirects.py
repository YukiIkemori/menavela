"""301 redirects for a country's old URLs, from content/COUNTRY/old-url-map.json ({"old-slug": "new-slug" or ""}).

  python3 tools/redirects.py COUNTRY            check only (exit 1 on any ERROR)
  python3 tools/redirects.py COUNTRY --write    rewrite this country's rules in site/firebase.json from the map, then check

"" maps an old slug to the country page. A value may also be an object of per-language targets with "*" for the
rest, e.g. {"en": "money-vietnam", "*": "first-trip-vietnam"}: used while a revived slug is live in English only, so
the old URL keeps its redirect in the languages whose translation is not live yet (a target equal to the old slug
means no rule in that language). Set the plain string back once every translation is live. null (JSON) means the old URL is deliberately NOT redirected: it answers
404 (Firebase Hosting cannot send 410); use it when no live guide covers the place or topic. Rules are grouped by destination, one regex per group, for all
15 languages. A live page is a guide whose registry status is published (a drafted or held guide answers 404, so
its URL may be redirected until it is published). Checks: every target is a live page; no old slug is a live page; no rule in
firebase.json matches any live page of the country (Firebase applies redirects before static files, so
that would hide a live page); every mapped slug is covered by a rule; old article URLs in the retired
archive snapshot (archive/retired-countries/*/COUNTRY/en.json) that are missing from the map are reported.
Run it before a country goes public, and leave it without errors.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import ROOT, read_json  # noqa: E402

FIREBASE = ROOT / 'site' / 'firebase.json'


def langs():
    return sorted(read_json(ROOT / 'site' / 'content.json'))


def per_lang(old, new):
    """{lang: target} for every language that redirects (a target equal to the old slug is left out)."""
    if isinstance(new, dict):
        out = {lang: new.get(lang, new.get('*')) for lang in langs()}
    else:
        out = {lang: new for lang in langs()}
    return {lang: t for lang, t in out.items() if t is not None and t != old}


def rules_for(country, mapping):
    groups = {}
    for old, new in mapping.items():
        by_target = {}
        for lang, t in per_lang(old, new).items():
            by_target.setdefault(t, []).append(lang)
        for t, ls in by_target.items():
            groups.setdefault((t, tuple(sorted(ls))), []).append(old)
    out = []
    for new, ls in sorted(groups, key=lambda k: (k[0], len(k[1]) != len(langs()), k[1])):
        alt = '|'.join(re.escape(s) for s in sorted(groups[(new, ls)]))
        out.append({'regex': f'^/({"|".join(ls)})/{country}/(?:{alt})(?:/.*)?$',
                    'destination': f'/:1/{country}/{new + "/" if new else ""}', 'type': 301})
    return out


def live_by_lang(folder, live):
    """Published guides per language: English, plus each language whose overlay is published for the current English."""
    out = {'en': set(live)}
    for lang in langs():
        if lang == 'en':
            continue
        ok = set()
        for slug in live:
            en, tr = folder / 'en' / f'{slug}.json', folder / lang / f'{slug}.json'
            if en.exists() and tr.exists():
                t = read_json(tr)
                if t.get('review', {}).get('status') == 'published' and t.get('sourceModifiedAt') == read_json(en).get('modifiedAt'):
                    ok.add(slug)
        out[lang] = ok
    return out


def is_country_rule(rule, country):
    return rule.get('destination', '').startswith(f'/:1/{country}/') and f')/{country}/(?:' in rule.get('regex', '')


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    country = sys.argv[1]
    folder = ROOT / 'content' / country
    map_path = folder / 'old-url-map.json'
    mapping = read_json(map_path) if map_path.exists() else {}
    mapping = {old: new for old, new in mapping.items() if old != new and not (isinstance(new, dict) and not per_lang(old, new))}  # same slug kept: no redirect needed
    gone = sorted(old for old, new in mapping.items() if new is None)  # null: deliberately no redirect (404)
    mapping = {old: new for old, new in mapping.items() if new is not None}
    registry = folder / 'registry.json'
    if registry.exists():
        live = {r['slug'] for r in read_json(registry) if r.get('status') == 'published'}
    else:
        live = {p.stem for p in (folder / 'en').glob('*.json')}
    text = FIREBASE.read_text()
    fb = json.loads(text)
    redirects = fb['hosting'].setdefault('redirects', [])
    if '--write' in sys.argv:
        if not mapping and not gone:
            sys.exit(f'{map_path.relative_to(ROOT)} is missing or empty')
        at = next((i for i, r in enumerate(redirects) if is_country_rule(r, country)), len(redirects))
        kept = [r for r in redirects if not is_country_rule(r, country)]
        at = len([r for r in redirects[:at] if not is_country_rule(r, country)])
        fb['hosting']['redirects'] = kept[:at] + rules_for(country, mapping) + kept[at:]
        FIREBASE.write_text(json.dumps(fb, ensure_ascii=False, indent=2) + '\n')
        redirects = fb['hosting']['redirects']
        print(f'wrote {len(rules_for(country, mapping))} {country} rules to site/firebase.json')
    errors, warns = [], []
    lives = live_by_lang(folder, live) if registry.exists() else {lang: live for lang in langs()}
    for old, new in sorted(mapping.items()):
        for lang, t in sorted(per_lang(old, new).items()):
            if old in lives[lang]:
                errors.append(f'old slug {old} is a live page in {lang}: remove it from the map for {lang}')
                break
        for t in sorted({t for t in per_lang(old, new).values() if t}):
            if t not in live:
                errors.append(f'{old} -> {t}: {t} is not a published guide of {country}')
        if isinstance(new, dict):
            if not per_lang(old, new) or (old in live and all(old in lives[l] for l in langs())):
                warns.append(f'{old}: every language is live now; set the map back to "{old}" and run --write')
    pages = [f'/{lang}/{country}/' for lang in langs()] + [f'/{lang}/{country}/{s}/' for lang in langs() for s in sorted(lives[lang])]
    compiled = []
    for r in redirects:
        if 'regex' in r and f'/{country}/' in r['regex']:
            compiled.append((re.compile(r['regex']), r))
    for page in pages:
        for rx, r in compiled:
            if rx.match(page):
                errors.append(f'rule to {r["destination"]} matches live page {page}')
                break
    for old in gone:
        if old in live:
            errors.append(f'old slug {old} is a live page: remove it from the map')
        if any(rx.match(f'/{lang}/{country}/{old}/') for lang in langs() for rx, _ in compiled):
            errors.append(f'{old}: mapped to null (404) but a rule in site/firebase.json still redirects it')
    for old in sorted(mapping):
        for lang in sorted(per_lang(old, mapping[old])):
            if not any(rx.match(f'/{lang}/{country}/{old}/') for rx, _ in compiled):
                errors.append(f'{old}: mapped but no rule for {lang} in site/firebase.json (run --write)')
                break
    olds = set()
    for f in sorted((ROOT / 'archive' / 'retired-countries').glob(f'*/{country}/en.json')):
        olds |= {pg['url'].strip('/').split('/')[2] for pg in read_json(f).get('pages', []) if pg['url'].count('/') == 4}
    missing = sorted(olds - set(mapping) - set(gone) - live)
    if missing:
        warns.append(f'{len(missing)} archived old URLs not in the map (they will 404): {", ".join(missing[:12])}'
                     + (' ...' if len(missing) > 12 else ''))
    for m in errors:
        print('ERROR', m)
    for m in warns:
        print('WARN', m)
    print(f'{country}: {len(mapping)} redirected old slugs, {len(gone)} left to 404, {len(compiled)} rules, {len(live)} live pages; '
          f'{len(errors)} errors, {len(warns)} warnings')
    sys.exit(1 if errors else 0)


if __name__ == '__main__':
    main()
