"""Claims ledger for the English precheck: every checkable sentence of an edition, with a verdict and evidence.

  python3 tools/claims.py extract COUNTRY [SLUG ...]          # create or refresh docs/precheck/COUNTRY/english-claims.json
  python3 tools/claims.py todo COUNTRY [SLUG] [--out FILE]    # claims that still need a verdict (FILE: a worker packet)
  python3 tools/claims.py merge COUNTRY VERDICTS.json         # apply a worker's {"id": {verdict, source, evidence, note}}
  python3 tools/claims.py check COUNTRY [SLUG ...]            # every claim has a valid verdict; exit 1 otherwise
  python3 tools/claims.py sample COUNTRY N [SEED]             # N random verified claims -> .work/precheck/COUNTRY/sample.json
  python3 tools/claims.py verify COUNTRY [N] [SEED]           # re-open N random sources and look for the evidence quote

A claim is one sentence of reader copy that contains a number, price, time, date, day or month, or a rule word
(only, must, required, permit, closed, until further notice, at least, book, ...). `extract` keeps the verdict
of every sentence that did not change; a sentence you rewrote becomes a new claim without a verdict, and the old
entry moves to `resolved` when its verdict was fixed, softened or removed.

Verdicts (field `verdict`):
  ok            the cited page states it as written       needs `source` (URL) and `evidence` (a quote from the page)
  fixed         the sentence was wrong and was rewritten    set on the OLD sentence before you rewrite it; the new
                                                            sentence then needs its own `ok`
  softened      exact detail dropped, advice kept           same as fixed
  removed       the claim was deleted                       same as fixed
  unverifiable  no official page states it (blocked page,   needs `note`; the reviewer decides; keep these few
                no page found); the sentence stays as is
  general       nothing checkable (a day number in an       needs nothing; do not use it for facts
                itinerary, "two bases", a cross-reference)
Workers never edit the ledger itself: each writes its verdicts to its own file and runs `merge` (serialised by
.work/claims.lock), so many workers can run in parallel. Run `extract` only from the orchestrator, after fixes.
`evidence` is copied from the page text (readpage.py output), at least 15 characters, the words that carry the
fact. The ledger is committed: the reviewer re-opens a random sample (`verify`) and checks the quotes.
"""
import fcntl, hashlib, json, random, re, subprocess, sys, unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import ROOT, read_json, scalar_entries  # noqa: E402
from inline_links import strip_valid_links  # noqa: E402

# never fetched by verify (antaranews.com forbids AI crawling; viator.com is an affiliate page, not a fact source)
NO_FETCH = ('antaranews.com', 'viator.com')
VERDICTS = ('ok', 'fixed', 'softened', 'removed', 'unverifiable', 'general')
SKIP = ('sources', 'photos', 'keywords', 'related', 'offers', 'searchIntent', 'experience')   # experience: Yuki's own travel note
MONTHS = r'January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec'
DAYS = r'Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|weekdays?|weekends?|daily'
KINDS = [
    ('price', re.compile(r'(?:PHP|₱|IDR|Rp|¥|JPY|RM|MYR|THB|฿|VND|NPR|LKR|₫|KRW|₩|TWD|NT\$|SGD|S\$|USD|US\$|\$|€|EUR|£)\s?\d|\b\d[\d,.]*\s?(?:pesos|baht|ringgit|yen|rupiah|dong|won|rupees)\b|\bfree\b|\bfees?\b|\bfares?\b|\bcharges?\b', re.I)),
    ('time', re.compile(r'\b\d{1,2}[:.]\d{2}\b|\b\d{1,2}\s?(?:am|pm)\b|\bminutes?\b|\bhours?\b|\bmidnight\b|\bnoon\b', re.I)),
    ('date', re.compile(rf'\b(?:{MONTHS})\b|\b(?:{DAYS})\b|\b20\d\d\b|\b1[5-9]\d\d\b|\bseason\b', re.I)),
    ('rule', re.compile(r'\b(?:only|must|required?|requires|mandatory|permits?|licen[cs]e|visa|tickets?|closed|closes|closure|'
                        r'until further notice|at least|at most|no longer|banned|not allowed|prohibited|advisory|advises|'
                        r'reserv\w*|book(?:ed|ing)?|in advance|deadline|by about|cancel\w*|refund\w*|limit\w*|quota|maximum|minimum)\b', re.I)),
    ('number', re.compile(r'\d')),
]
SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9*("\'‘“])|(?<=[.!?]\))\s+|(?<=[.!?]\*\*)\s+')


def ledger_path(country):
    return ROOT / 'docs' / 'precheck' / country / 'english-claims.json'


def norm(s):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFKC', s)).strip().lower()


def key(slug, sentence):
    return slug + ':' + hashlib.sha1(norm(sentence).encode()).hexdigest()[:12]


def sentences(text):
    return [s.strip() for s in SPLIT.split(text) if s.strip()]


def current_claims(country, slugs=None):
    en_dir = ROOT / 'content' / country / 'en'
    photos_p = ROOT / 'content' / country / 'photos.json'
    photos = read_json(photos_p) if photos_p.exists() else {}
    out = []
    for p in sorted(en_dir.glob('*.json')):
        if slugs and p.stem not in slugs:
            continue
        for path, text in scalar_entries(read_json(p), photos):
            if path.startswith(SKIP):
                continue
            # [anchor](country/slug) is reduced to its anchor text, so adding or moving a link keeps every claim id
            for s in sentences(strip_valid_links(text)):
                kinds = [k for k, rx in KINDS if rx.search(s)]
                if kinds:
                    out.append({'id': key(p.stem, s), 'slug': p.stem, 'path': path, 'sentence': s, 'kind': kinds[0],
                                'verdict': '', 'source': '', 'evidence': '', 'note': ''})
    return out


def load(country):
    p = ledger_path(country)
    return read_json(p) if p.exists() else {'country': country, 'claims': [], 'resolved': []}


def save(country, led):
    p = ledger_path(country); p.parent.mkdir(parents=True, exist_ok=True)
    led['updated'] = date.today().isoformat()
    p.write_text(json.dumps(led, ensure_ascii=False, indent=1) + '\n')


def locked():
    (ROOT / '.work').mkdir(exist_ok=True)
    lock = open(ROOT / '.work' / 'claims.lock', 'w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    return lock


def extract(country, slugs):
    lock = locked()  # parallel workers extract their own slugs; serialise the read-modify-write
    led = load(country)
    old = {c['id']: c for c in led['claims']}
    new = current_claims(country, slugs)
    if slugs:  # keep the other articles' claims untouched
        new = [c for c in led['claims'] if c['slug'] not in slugs] + new
    keep = moved = lost = 0
    seen = set()
    for c in new:
        o = old.get(c['id'])
        if o and o['slug'] in (slugs or [o['slug']]) and o.get('verdict'):
            for f in ('verdict', 'source', 'evidence', 'note'):
                c[f] = o.get(f, '')
            keep += 1
        seen.add(c['id'])
    for cid, o in old.items():
        if cid in seen or (slugs and o['slug'] not in slugs):
            continue
        if o.get('verdict') in ('fixed', 'softened', 'removed'):
            led.setdefault('resolved', []).append(o); moved += 1
        elif o.get('verdict'):
            lost += 1
    dedup, ids = [], set()
    for c in new:
        if c['id'] not in ids:
            ids.add(c['id']); dedup.append(c)
    led['claims'] = dedup
    save(country, led)
    fcntl.flock(lock, fcntl.LOCK_UN)
    todo = sum(1 for c in dedup if not c['verdict'])
    print(f'{ledger_path(country).relative_to(ROOT)}: {len(dedup)} claims, {keep} verdicts kept, {todo} to do; '
          f'{moved} fixed/softened/removed moved to resolved; {lost} sentences changed after an ok/unverifiable verdict '
          f'(they need a verdict again)')


def problems(c):
    v = c.get('verdict', '')
    if v not in VERDICTS:
        return 'no verdict' if not v else f'unknown verdict "{v}"'
    if v == 'ok':
        if not str(c.get('source', '')).startswith('http'):
            return 'ok without a source URL'
        if len(c.get('evidence', '')) < 15:
            return 'ok without an evidence quote (15+ characters)'
    if v == 'ok' and len(c.get('evidence', '')) > 600:
        return 'ok with an evidence block over 600 characters: quote only the words that carry the fact'
    if v == 'unverifiable' and not c.get('note'):
        return 'unverifiable without a note'
    if v in ('fixed', 'softened', 'removed'):
        return f'{v}, but the sentence is still in the article: rewrite it, then run extract'
    return ''


def check(country, slugs=None):
    led = load(country)
    cur = {c['id'] for c in current_claims(country, slugs or None)}
    bad, by_v, by_slug = [], {}, {}
    for c in led['claims']:
        if slugs and c['slug'] not in slugs:
            continue
        by_v[c.get('verdict') or '-'] = by_v.get(c.get('verdict') or '-', 0) + 1
        s = by_slug.setdefault(c['slug'], {'n': 0, 'unverifiable': 0, 'general': 0})
        s['n'] += 1; s['unverifiable'] += c.get('verdict') == 'unverifiable'; s['general'] += c.get('verdict') == 'general'
        pr = problems(c)
        if pr:
            bad.append((c, pr))
    stale = len(cur - {c['id'] for c in led['claims']})
    for c, pr in bad[:40]:
        print(f'ERROR {c["slug"]} {c["path"]}: {pr}: "{c["sentence"][:90]}"')
    if len(bad) > 40:
        print(f'... and {len(bad) - 40} more')
    if stale:
        print(f'ERROR {stale} current sentences are not in the ledger: run extract')
    for slug, s in sorted(by_slug.items()):
        if s['n'] and s['unverifiable'] / s['n'] > 0.15:
            print(f'WARN {slug}: {s["unverifiable"]} of {s["n"]} claims unverifiable (over 15%): find official pages or cut the claims')
        if s['n'] and s['general'] / s['n'] > 0.25:
            print(f'WARN {slug}: {s["general"]} of {s["n"]} claims marked general (over 25%): general is only for sentences with nothing checkable')
    print(f'{country}: {len(led["claims"])} claims {by_v}; resolved {len(led.get("resolved", []))}; '
          f'{len(bad) + (1 if stale else 0)} problems')
    return 1 if bad or stale else 0


def todo(country, slug, out=None):
    led = load(country)
    rows = [c for c in led['claims'] if (not slug or c['slug'] == slug) and problems(c)]
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(json.dumps(rows, ensure_ascii=False, indent=1) + '\n')
        print(out, len(rows), 'claims to do')
        return
    for c in rows:
        print(f'{c["slug"]} {c["path"]} [{c["kind"]}] {problems(c)}: {c["sentence"]}')
    print(len(rows), 'to do')


def merge(country, verdicts_p):
    v = read_json(verdicts_p)
    if isinstance(v, list):
        v = {c['id']: c for c in v}
    (ROOT / '.work').mkdir(exist_ok=True)
    lock = open(ROOT / '.work' / 'claims.lock', 'w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    led = load(country)
    ids = {c['id']: c for c in led['claims']}
    done, unknown, bad = 0, [], []
    for cid, new in v.items():
        c = ids.get(cid)
        if not c:
            unknown.append(cid); continue
        for f in ('verdict', 'source', 'evidence', 'note'):
            if f in new:
                c[f] = new[f]
        done += 1
        pr = problems(c)
        if pr and not pr.startswith(('fixed', 'softened', 'removed')):
            bad.append((c, pr))
    save(country, led)
    fcntl.flock(lock, fcntl.LOCK_UN)
    for c, pr in bad:
        print(f'ERROR {c["slug"]} {c["path"]}: {pr}: "{c["sentence"][:90]}"')
    if unknown:
        print(f'WARN {len(unknown)} ids are not in the ledger (sentence changed since the packet was written?): {unknown[:5]}')
    print(f'merged {done} verdicts, {len(bad)} still invalid')
    return 1 if bad else 0


def sample(country, n, seed):
    led = load(country)
    rows = [c for c in led['claims'] if c.get('verdict') == 'ok']
    random.Random(seed).shuffle(rows)
    out = ROOT / '.work' / 'precheck' / country / f'sample-{seed}.json'
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows[:n], ensure_ascii=False, indent=1) + '\n')
    print(out.relative_to(ROOT), min(n, len(rows)), 'of', len(rows), 'ok claims; seed', seed)


def page_text(url):
    r = subprocess.run([sys.executable, str(ROOT / 'tools' / 'readpage.py'), url, '.', '400000'],
                       capture_output=True, text=True, timeout=90)
    return norm(r.stdout)


def verify(country, n, seed):
    led = load(country)
    rows = [c for c in led['claims'] if c.get('verdict') == 'ok']
    random.Random(seed).shuffle(rows)
    cache, found, missing = {}, 0, []
    for c in rows[:n]:
        url = c['source']
        if any(d in url for d in NO_FETCH):
            missing.append((c, 'not fetched (blocked domain): judge it by hand, and replace the source if it is a fact source'))
            continue
        if url not in cache:
            try:
                cache[url] = page_text(url)
            except subprocess.TimeoutExpired:
                cache[url] = ''
        ev = norm(c['evidence'])
        words = [w for w in re.findall(r'\w+', ev) if len(w) > 2]
        hit = ev in cache[url] or (len(words) >= 5 and sum(w in cache[url] for w in words) / len(words) >= 0.9)
        if hit:
            found += 1
        else:
            missing.append((c, 'page empty or blocked' if not cache[url] else 'quote not found'))
    for c, why in missing:
        print(f'CHECK {c["slug"]} {c["path"]}: {why}: {c["source"]}\n      evidence: "{c["evidence"][:120]}"\n      claim: "{c["sentence"][:120]}"')
    print(f'{country}: {found} of {min(n, len(rows))} evidence quotes found on their pages (seed {seed}); '
          'open each CHECK line by hand (script-rendered pages and PDFs often need it)')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('extract', 'todo', 'merge', 'check', 'sample', 'verify') or len(a) < 2:
        sys.exit(__doc__)
    cmd, country = a[0], a[1]
    if cmd == 'extract':
        extract(country, a[2:])
    elif cmd == 'todo':
        rest = [x for x in a[2:] if x != '--out']
        out = a[a.index('--out') + 1] if '--out' in a else None
        rest = [x for x in rest if x != out]
        todo(country, rest[0] if rest else None, out)
    elif cmd == 'merge':
        sys.exit(merge(country, a[2]))
    elif cmd == 'check':   # optional slugs: check only the guides in a partial rebuild
        sys.exit(check(country, a[2:]))
    elif cmd == 'sample':
        sample(country, int(a[2]), int(a[3]) if len(a) > 3 else random.randrange(10000))
    elif cmd == 'verify':
        verify(country, int(a[2]) if len(a) > 2 else 40, int(a[3]) if len(a) > 3 else random.randrange(10000))
