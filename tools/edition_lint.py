"""Mechanical finish gate for a country's English edition (run before handing it over for review).

  python3 tools/edition_lint.py COUNTRY            # checks content/COUNTRY/en/*.json
  python3 tools/edition_lint.py COUNTRY --urls     # also prints source URLs that do not answer 2xx (slow)

Inline links [anchor](country/slug) get WARN lines: more than 2 in a paragraph, bullet or answer, the same
target twice in a section, a bare "here" / "this guide" / URL as anchor, a guide linking to itself.
It catches the repeatable mistakes found in earlier reviews; it does not judge facts. ERROR lines must be
fixed; WARN lines must be looked at and either fixed or explained in the article's review.notes.
Exit status is 1 when there is any ERROR.
"""
import glob, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inline_links import find_links, is_body_path, is_valid_target, strip_valid_links, walk_strings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BLOCKED = ('viator.com',)          # affiliate pages: never a fact source, and not fetchable from the build machines
ORG_WORD = r"(?:Tourism|Department|Ministry|Board|Parks?|Authority|Council|Office|Museum|Airports?|Railways?|Immigration|Government|Forestry|Agency|Corporation|Foundation|Trust|Commission|Institute|Bureau|Administration|Service|Center|Centre|Ferry|Ferries|Airline|Airways|Air|Express|Ekspres|Line)"
ATTR = re.compile(r"\b((?:[A-Z][A-Za-z&'-]*\s+(?:of\s+(?:the\s+)?)?){0,5}" + ORG_WORD + r"(?:\s+(?:of\s+(?:the\s+)?)?[A-Z][A-Za-z&'-]*){0,4}|[A-Z]{3,}(?:\s+[A-Z][a-z]+)?)"
                  r"\s+(?:lists|listed|says|said|describes|described|reports|reported|puts|put|gives|gave|shows|showed|"
                  r"states|stated|notes|noted|advises|advised|warns|warned|names|named|requires|required|recommends|recommended)\b")
ALIASES = {'foreign, commonwealth & development office': 'fcdo', 'foreign, commonwealth and development office': 'fcdo',
           'development office': 'fcdo', 'tourism authority of thailand': 'tat'}
DAYS = re.compile(r'\b(\d{1,2})[- ]days?\b', re.I)
NIGHTS = re.compile(r'\b(\d{1,2})[- ]nights?\b', re.I)
# reader voice (Bohol and Siquijor drafts, 2026-10): the same caution repeated at every step, and the
# research process told to the reader. Japan's guides use at most 5 of these phrases each.
HEDGE = re.compile(r"\b(?:in writing|itemi[sz]ed|obtain|confirm|verify|re-?check|before paying|ask (?:the|your)|"
                   r"request (?:a|the)|get (?:the|a|an) (?:written|current))\b", re.I)
HEDGE_MAX = 10
META = re.compile(r"\b(?:(?:the|its|this|that) (?:page|post|web ?page|website|site|listing|PDF|schedule)(?:'s)? "
                  r"(?:does not|doesn't|did not|is undated|is out of date|gives no|lists no|shows no|says nothing)|"
                  r"(?:page|post|schedule) calls itself|internal conflict|not (?:presented|treated) as current|"
                  r"we (?:found|could not|were unable)|(?:so )?we give no|we do not give|our tools|"
                  r"(?:is|are|remains?) (?:not established|not verified|unverified)(?: here)?|not (?:established|verified) here|"
                  r"(?:intentionally|deliberately) (?:a sequence|not a timetable)|"
                  r"could not be (?:confirmed|verified|opened)|"
                  r"verified|unstated|unpriced here|readable[^.!?\n]{0,60}\bportal|"
                  r"reproducible|remains unclear|planning amount)", re.I)
ACTUAL = re.compile(r"\bthe actual\b", re.I)
# internal worksheet wording found by the 26 October 2026 review: say "budget"/"plan" and state what the reader can rely on
WORKNOTE = re.compile(r"\b(?:the|this|that|our|all-in|cost|ground|main) model\b|\bmodel (?:trip|budget|chooses|uses|assumes|dates?|cost)\b|"
                      r"^\s*\|\s*Model\s*\||\bold (?:[A-Z]{3} [\d,.]+ )?(?:[\w-]+ )?quote\b|\bearlier check\b|"
                      r"\boriginal (?:two|three|four|five|six|seven|eight|nine|ten|twenty|\d+)[ -](?:[\w-]+ )?(?:nights?|days?|rooms?)\b|\bThis version\b|returned no readable|"
                      r"script-rendered|\bcaptcha\b|\bpages read\b|advice review|editorial (?:allocation|starting point|allowance|buffer)|"
                      r"carefully checked|Do not freeze|Personally reviewed|\w+\.json\b")
JOINED_SPACING = re.compile(r"\b(?:exit|platform|route|address|road|street|train|bus)\d|"
                            r"\d(?:metres?|meters?|minutes?|hours?|address)\b", re.I)
SOURCE_PROCESS = re.compile(r"(?:/workspace/|\.work/|docs/precheck/|pages/[\w.-]+\.(?:txt|pdf|png|jpg)|"
                            r"normal (?:browser|web|read)|rendered body|body saved|actual primary|"
                            r"durable (?:body|snapshot|copy)|source (?:read|fetch) (?:method|attempt)|"
                            r"(?:snapshot|transcript) saved|saved (?:body|snapshot|copy))", re.I)
JOINED_WORDS = re.compile(r"\b[A-Z][a-z]+(?:[A-Z][a-z]+)+\b")
SOURCE_NAMES = {'EasyCard', 'iPhone', 'iPad', 'YouBike', 'MenaVela', 'Songsyue', 'FunPass'}
PRACTICAL_BOX_LEGACY = set()   # AsiaVela's pre-rule countries; MenaVela starts with the rule (no food/stay boxes on practical guides)
BOX_HEADINGS = {json.loads((ROOT / 'site' / 'ui.json').read_text())['en'][k].strip().lower()
                for k in ('foodHeading', 'stayHeading') if k in json.loads((ROOT / 'site' / 'ui.json').read_text())['en']}
DAY_TITLE = re.compile(r'^\s*Days?\s+\d', re.I)
PRIVATE = re.compile(r"[\w.+-]+@(?:gmail|yahoo|ymail|hotmail|outlook|live)\.[a-z.]+|(?<!\d)(?:\+63\s?9|09)\d{2}[\s-]?\d{3}[\s-]?\d{4}(?!\d)", re.I)
BARE_ANCHOR = re.compile(r'^\s*(?:here|this guide|click here|this|link|more|read more|https?://\S+|www\.\S+|\S+\.(?:com|net|org|jp|co|go)\S*)\s*[.!]?\s*$', re.I)
# review of 2 November 2026 (items 4 and 10): voice and hotel rules, warnings only while the old guides migrate
CHECKED_IN_BODY = re.compile(r"\b(?:when we (?:last )?checked|checked on)\b", re.I)
TOUR_HEDGE = re.compile(r"\b(?:check|confirm|verify|make sure)\b[^.!?]{0,80}\bbefore (?:you )?(?:book|booking|paying|you pay|reserving)\b|"
                        r"\bbefore (?:you )?(?:book|booking)\b[^.!?]{0,60}\b(?:check|confirm|verify|make sure)\b", re.I)
SOURCE_SUBJECT = re.compile(r"(?:^|(?<=[.!?]\s))(?:According to (?:the|its|their) [^,.]{0,60}|"
                            r"The (?:[A-Z][\w'&-]*\s+){0,4}(?:ministry|Ministry|official (?:site|page|website)|tourism board|board|department|"
                            r"authority|operator'?s? (?:site|page)|page|site|website|timetable page)\s+(?:calls|says|lists|describes|notes|states|gives|shows|puts)\b)")
issues = []


ROUTEMAP_SKIP = json.loads((ROOT / 'site' / 'routemap-skip.json').read_text())['skip']


def is_named_hotel(b):
    """A hotelBases entry that is one hotel (name and street address) rather than an area."""
    return bool(b.get('hotel') or b.get('band') or b.get('link') or re.search(r'\d', b.get('address', '')))


def report(level, slug, msg):
    issues.append(level)
    print(f'{level} {slug}: {msg}')


def strings(o, path=''):
    if isinstance(o, str):
        yield path, strip_valid_links(o)   # inline links are judged by their anchor text, not their target
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from strings(v, f'{path}.{k}' if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, f'{path}[{i}]')


def dhash_ledgers(country):
    mine, others = {}, {}
    for f in glob.glob(str(ROOT / 'content' / '*' / 'photos.json')):
        c = Path(f).parent.name
        for pid, p in json.loads(Path(f).read_text()).items():
            (mine if c == country else others)[pid if c == country else f'{c}/{pid}'] = p
    return mine, others


def hero_luminance(country, pid):
    try:
        from PIL import Image, ImageStat
        im = Image.open(ROOT / 'site' / 'assets' / 'photos' / country / f'{pid}-800.webp').convert('L')
        return ImageStat.Stat(im).mean[0]
    except Exception:
        return None


def main():
    country = sys.argv[1]
    files = sorted(glob.glob(str(ROOT / 'content' / country / 'en' / '*.json')))
    if not files:
        sys.exit(f'no articles in content/{country}/en')
    mine, others = dhash_ledgers(country)
    other_src = {p.get('source'): k for k, p in others.items() if p.get('source')}
    other_hash = [(k, int(p['dhash'], 16)) for k, p in others.items() if p.get('dhash')]
    urls = set()
    for f in files:
        a = json.loads(Path(f).read_text()); slug = a['slug']; n = len(a.get('sections', []))
        labels = [s.get('label', '') for s in a.get('sources', [])]
        # 1. affiliate pages listed as fact sources
        for i, s in enumerate(a.get('sources', [])):
            urls.add(s.get('url', ''))
            if any(d in s.get('url', '') for d in BLOCKED):
                report('ERROR', slug, f'sources[{i}] is an affiliate/blocked page ({s["url"][:70]}); offers are not fact sources')
            if not s.get('supports'):
                report('ERROR', slug, f'sources[{i}] has no "supports"')
            support = s.get('supports', '')
            if SOURCE_PROCESS.search(support):
                report('WARN', slug, f'sources[{i}].supports contains a file path or research process note: '
                       'describe the supported reader facts; keep provenance in the claims ledger')
            joined = JOINED_SPACING.search(support)
            words = [m.group(0) for m in JOINED_WORDS.finditer(support) if m.group(0) not in SOURCE_NAMES]
            if joined or words:
                example = joined.group(0) if joined else words[0]
                report('WARN', slug, f'sources[{i}].supports may be missing spaces ("{example}"): '
                       'write a readable description; retain genuinely official compound names')
        # 2. "fetched" claims about blocked domains in review notes
        for note in a.get('review', {}).get('notes', []):
            if re.search(r'\bfetched\b', note, re.I) and any(d.split('.')[0] in note.lower() for d in BLOCKED) \
                    and not re.search(r'block|search result|snippet', note, re.I):
                report('WARN', slug, f'review note claims a blocked page was fetched: "{note[:90]}"')
        # 3. attributions in reader copy that match no source label
        for path, text in strings(a):
            if path.startswith(('sources', 'review', 'photos', 'offers', 'related', 'keywords')):
                continue
            for m in ATTR.finditer(text):
                who = m.group(1).strip()
                key = re.sub(r"^the\s+|'s$", '', who.lower())
                key = ALIASES.get(key, key)
                if key in ('faq', 'faqs', 'the faq'):
                    continue
                def initials(l):
                    return ''.join(w[0] for w in re.findall(r"[A-Za-z]+", l.split(':')[0]) if w[0].isupper()).lower()
                if not any(key in l.lower() or l.lower().split(':')[0].strip() in key or key == initials(l) for l in labels):
                    report('WARN', slug, f'{path}: "{who} {text[m.end(1):m.end()].strip()}" but no source label names {who}')
        # 4. itinerary night arithmetic
        if a.get('kind') == 'itineraries':
            head = ' '.join([a.get('title', ''), a.get('duration', ''), a.get('answer', '')])
            d = DAYS.search(head); nights = [int(x) for x in NIGHTS.findall(a.get('duration', '') + ' ' + a.get('answer', ''))]
            if d and nights:
                total = max(nights) if 'nights' in a.get('duration', '') and '(' in a.get('duration', '') else max(nights)
                if total != int(d.group(1)) - 1 and sum(nights) != int(d.group(1)) - 1:
                    report('WARN', slug, f'{d.group(1)} days but nights stated as {nights}: check N days = N-1 nights everywhere')
            # every itinerary gets a route map (site/routemap.py) unless it is listed as city-only
            if not (ROOT / 'content' / country / 'routemaps' / f'{slug}.json').exists() and f'{country}/{slug}' not in ROUTEMAP_SKIP:
                report('WARN', slug, 'itinerary without a route map: add content/<country>/routemaps/<slug>.json '
                       '(see site/routemap.py, check it with tools/route_map_preview.py) or list it in site/routemap-skip.json')
        # 4b. inline links [anchor](country/slug): few, spread out, descriptive, never to the guide itself
        per_section = {}
        for path, text in walk_strings(a):
            links = [(x, t) for x, t in find_links(text) if is_valid_target(t)]
            if not links or not is_body_path(path):
                continue
            if len(links) > 2:
                report('WARN', slug, f'{path}: {len(links)} links in one paragraph/bullet/answer: at most 2, link the first useful mention only')
            for anchor, target in links:
                if BARE_ANCHOR.match(anchor):
                    report('WARN', slug, f'{path}: anchor "{anchor}" is not descriptive: name the guide or the decision it answers')
                if target == f'{country}/{slug}':
                    report('WARN', slug, f'{path}: the guide links to itself ({target})')
                group = re.match(r'sections\[\d+\]', path) or re.match(r'faqs', path)
                per_section.setdefault(group.group(0) if group else path, []).append(target)
        for where, ts in per_section.items():
            for t in sorted({t for t in ts if ts.count(t) > 1}):
                report('WARN', slug, f'{where}: {t} is linked {ts.count(t)} times in one section: link it once')
        # 5a. practical guides carry no hotel or food box (english-edition-rules.md section 9);
        # an error from Sri Lanka, Nepal and India on, a warning on the older editions until they are cleaned
        if a.get('kind') == 'planning':
            level = 'WARN' if country in PRACTICAL_BOX_LEGACY else 'ERROR'
            if a.get('hotelBases') and 'stay' not in slug and 'ryokan' not in slug and not slug.endswith('trip-cost'):
                report(level, slug, 'practical guide has hotelBases: remove them (only stay and trip-cost guides keep a hotel box)')
            if a.get('food') and not re.search(r'food|hawker', slug):
                report(level, slug, 'practical guide has a food box: remove it (only food guides keep one)')
        # 5. box placement indexes
        for key in ('staySection', 'foodSection'):
            if key in a and not (isinstance(a[key], int) and 0 <= a[key] < n):
                report('ERROR', slug, f'{key}={a[key]} is outside 0..{n - 1}')
        # 8. headings that repeat a box heading; an itinerary's food box between two days
        for i, s in enumerate(a.get('sections', [])):
            if s.get('title', '').strip().lower() in BOX_HEADINGS:
                report('ERROR', slug, f'sections[{i}].title "{s["title"]}" repeats a box heading: name the section by its content')
        if a.get('kind') == 'itineraries' and isinstance(a.get('foodSection'), int):
            days = [i for i, s in enumerate(a.get('sections', [])) if DAY_TITLE.match(s.get('title', ''))]
            fs_title = a['sections'][a['foodSection']].get('title', '') if a['foodSection'] < len(a.get('sections', [])) else ''
            if days and a['foodSection'] < max(days) and not re.search(r'food|eat|meal|hawker|market', fs_title, re.I):
                report('WARN', slug, f'foodSection={a["foodSection"]} puts the food box between day sections (last day is '
                       f'sections[{max(days)}]): move it after the day-by-day flow')
        # 7. reader voice: repeated cautions, research notes in reader copy, private contacts
        hedges = 0
        actuals = 0
        for path, text in strings(a):
            if path.startswith(('sources', 'review', 'photos', 'offers', 'related', 'keywords')):
                continue
            hedges += len(HEDGE.findall(text))
            actuals += len(ACTUAL.findall(text))
            for m in WORKNOTE.finditer(text):
                report('ERROR', slug, f'{path}: internal work-note wording in reader copy ("...{text[max(0, m.start() - 30):m.end() + 15]}..."); '
                       'write it for the reader (budget/plan, the date or the published fact), not our process')
            for m in META.finditer(text):
                report('WARN', slug, f'{path}: research note in reader copy ("...{text[max(0, m.start() - 30):m.end() + 15]}..."); '
                       'say what the reader can rely on, put the gap in review.notes')
            for m in PRIVATE.finditer(text):
                report('WARN', slug, f'{path}: mobile or webmail contact "{m.group(0)}": keep it only if the office publishes it as its own '
                       '(say whose it is); never a person\'s number')
            for m in JOINED_SPACING.finditer(text):
                report('WARN', slug, f'{path}: possibly missing a space ("{m.group(0)}")')
        # 9. review items 4 and 10 (2 November 2026): check dates in the body, hedging tour blurbs, named hotels,
        # sentences whose subject is the source. Warnings: the older guides migrate by country later.
        checked = sum(len(CHECKED_IN_BODY.findall(t)) for p_, t in strings(a)
                      if not p_.startswith(('sources', 'review', 'photos', 'offers', 'related', 'keywords')))
        if checked:
            report('WARN', slug, f'"when we checked"/"checked on" {checked} time(s) in the body: state the fact plainly, keep the date '
                   'in sources and the section asOf note unless the date changes the decision (rules section 5)')
        for i, o in enumerate(a.get('offers', [])):
            for key in ('title', 'fit'):
                if TOUR_HEDGE.search(o.get(key, '')):
                    report('WARN', slug, f'offers[{i}].{key} tells the reader to check or confirm before booking (and so do its '
                           'translations): say what the tour includes and its limits (rules section 15)')
        if slug.startswith('where-to-stay'):
            for i, b in enumerate(a.get('hotelBases', [])):
                hotels = b.get('hotels', [])
                if b.get('officialBookingUrl') or is_named_hotel(b):
                    continue
                if len(hotels) < 3 or {h.get('band') for h in hotels} != set(('budget', 'mid', 'upper')):
                    report('WARN', slug, f'hotelBases[{i}] ({b.get("name")}): {len(hotels)} named hotels; a stay guide names three '
                           'per district, one budget, one mid-range and one upper (rules section 9)')
        if a.get('kind') in ('itineraries', 'itinerary'):
            for i, b in enumerate(a.get('hotelBases', [])):
                if not b.get('officialBookingUrl') and not is_named_hotel(b):
                    report('WARN', slug, f'hotelBases[{i}] ({b.get("name")}) is an area, not a named hotel: each overnight stop '
                           'names one hotel with its street address (rules section 14)')
            if not a.get('hotelBases'):
                report('WARN', slug, 'itinerary without hotelBases: each overnight stop names one hotel (rules section 14)')
        for p_, t in strings(a):
            if p_.startswith(('sources', 'review', 'photos', 'related', 'keywords')):
                continue
            for m in SOURCE_SUBJECT.finditer(t):
                report('INFO', slug, f'{p_}: the source is the subject ("{t[m.start():m.end() + 25]}..."): write the fact and keep '
                       'who says it in sources, unless the attribution changes trust (rules section 15)')
        if hedges > HEDGE_MAX:
            report('WARN', slug, f'{hedges} caution phrases (confirm/verify/obtain/in writing/itemised...), more than {HEDGE_MAX}: '
                   'say each caution once, at the booking it changes')
        if actuals >= 3:
            report('WARN', slug, f'"the actual" appears {actuals} times: replace repeated process emphasis '
                   'with the specific station, fare or booking fact')
        # 6. hero brightness and photo reuse
        photos = a.get('photos', [])
        if photos:
            lum = hero_luminance(country, photos[0])
            if lum is not None and lum < 70:
                report('WARN', slug, f'hero {photos[0]} is dark (mean luminance {lum:.0f}); open it: the hero should be bright and representative')
        for pid in photos:
            p = mine.get(pid)
            if not p:
                report('ERROR', slug, f'photo {pid} missing from photos.json'); continue
            if p.get('source') in other_src:
                report('WARN', slug, f'{pid} uses the same Commons file as {other_src[p["source"]]}')
            if p.get('dhash'):
                h = int(p['dhash'], 16)
                for k, h2 in other_hash:
                    if (h ^ h2).bit_count() <= 6:
                        report('WARN', slug, f'{pid} looks near-identical to {k} (dhash); open both')
    if '--urls' in sys.argv:
        def chk(u):
            r = subprocess.run(['curl', '-sS', '-o', '/dev/null', '-L', '-m', '25', '-A', 'Mozilla/5.0', '-w', '%{http_code}', u],
                               capture_output=True, text=True)
            return u, (r.stdout or '000')
        with ThreadPoolExecutor(12) as ex:
            for u, code in ex.map(chk, sorted(x for x in urls if x and not any(d in x for d in BLOCKED))):
                if not code.startswith('2'):
                    print(f'URL {code} {u}  (403/000 often means bot protection, not a dead page: say so in review.notes)')
    print(f'{len(files)} articles: {issues.count("ERROR")} errors, {issues.count("WARN")} warnings, {issues.count("INFO")} info')
    sys.exit(1 if 'ERROR' in issues else 0)


if __name__ == '__main__':
    main()
