"""Release gate for MenaVela. Run after generate.py; exits 1 on any error.

  python3 tools/validate.py [--origin https://menavela.com]
"""
import argparse, functools, hashlib, json, os, re, sys
from html import escape as html_escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from translation_check import check as check_translation
from site_translation_checks import site_checks
from inline_links import find_links, invalid_markup, is_body_path, is_valid_target, load_legacy, string_hash, walk_strings
from theme_data import cost_summary_errors, theme_match
from itinerary_stops import itinerary_stop_errors
DIST = ROOT / 'site' / 'dist'
CONTENT = ROOT / 'content'
LANGS = tuple(json.loads((ROOT / 'site' / 'content.json').read_text()))
POLICY = json.loads((ROOT / 'site' / 'country-policy.json').read_text())
CAL = json.loads((ROOT / 'site' / 'calendar.json').read_text())
ENTRY = json.loads((ROOT / 'site' / 'entry-table.json').read_text())
THEMES = json.loads((ROOT / 'site' / 'themes.json').read_text())
OTHER_VELA = re.compile(r'(?i)(?:asia|latam|africa)vel|(?:Asia|Latam|Africa) Vela')   # another sister site's name (any inflection: AsiaVelát, AsiaVeli) or domain
SISTER_LANGS = {lang for lang, copy in json.loads((ROOT / 'site' / 'ui.json').read_text()).items() if copy.get('sisterSites')}
SOURCES_ADVICE = {lang: copy['sourcesAdvice'] for lang, copy in json.loads((ROOT / 'site' / 'ui.json').read_text()).items() if copy.get('sourcesAdvice')}
CONTRIBUTORS = {p['id'] for p in json.loads((ROOT / 'site' / 'contributors.json').read_text())['people']}
COUNTRY_STATES = POLICY.get('countries', {})
PARTNERS = json.loads((ROOT / 'site' / 'partners.json').read_text())
PUBLIC_COUNTRIES = frozenset(country for country, state in COUNTRY_STATES.items() if state == 'public')
HIDDEN_COUNTRIES = frozenset(country for country, state in COUNTRY_STATES.items() if state == 'hidden')
RETIRED_COUNTRIES = frozenset(country for country, state in COUNTRY_STATES.items() if state == 'retired')
PAGE_COUNTRIES = PUBLIC_COUNTRIES | HIDDEN_COUNTRIES
NON_PUBLIC_COUNTRIES = HIDDEN_COUNTRIES | RETIRED_COUNTRIES
# Site-wide pages are built only once a country is public; before that, hidden reviewed guides may link to them.
PRELAUNCH_COMMON = frozenset({'editorial-policy', 'privacy', 'terms', 'contact', 'contributors'})
HOME_HERO = POLICY.get('homeHero')
RETIRED_ARCHIVE = ROOT / POLICY.get('retiredArchive', '')
FRONT_IMAGES = json.loads((ROOT / 'site' / 'image-licenses.json').read_text())
GEO = {'uae': ('United Arab Emirates', (51.5, 56.4, 22.6, 26.1)), 'oman': ('Oman', (51.9, 59.9, 16.6, 26.4)),
       'jordan': ('Jordan', (34.9, 39.3, 29.2, 33.4)), 'egypt': ('Egypt', (24.7, 36.9, 22.0, 31.7)),
       'morocco': ('Morocco', (-13.2, -1.0, 27.6, 35.95)), 'turkey': ('Türkiye', (25.6, 44.8, 35.8, 42.1)),
       'saudi-arabia': ('Saudi Arabia', (34.5, 55.7, 16.3, 32.2)),
       'qatar': ('Qatar', (50.7, 51.7, 24.5, 26.2)),
       'bahrain': ('Bahrain', (50.3, 50.9, 25.5, 26.3))}
# content/<region>/ (region-wide guides at /<lang>/<region>/<slug>/, hub /<lang>/<region>/) is checked like a public country,
# with a bounding box over the whole region; it is not in the country policy.
ASIA = POLICY.get('regionPages', {}).get('slug', 'middle-east')   # region-wide guides (AsiaVela's content/asia/)
SECTION_GEO = {ASIA: ('', (-18.0, 63.0, 12.0, 43.0))}
if set(COUNTRY_STATES) != set(GEO):
    raise ValueError(f'Country policy must list every country exactly once: {sorted(COUNTRY_STATES)}')
if set(COUNTRY_STATES.values()).difference({'public', 'hidden', 'retired'}):
    raise ValueError(f'Unknown country states: {sorted(set(COUNTRY_STATES.values()))}')
if PUBLIC_COUNTRIES and HOME_HERO not in PUBLIC_COUNTRIES:
    raise ValueError(f'Home hero must be a visible country: {HOME_HERO!r}')
if PUBLIC_COUNTRIES and HOME_HERO not in FRONT_IMAGES:
    raise ValueError(f'Home hero has no licensed image: {HOME_HERO!r}')
for country, image in FRONT_IMAGES.items():
    # The card label sits on the photo, so it names where the photo was taken.
    if not image.get('place') or image['place'] not in image.get('caption', ''):
        raise ValueError(f'Front image needs a place that appears in its caption: {country!r}')
FRONTS = 1 + len(LANGS) + len(LANGS) * len(PAGE_COUNTRIES)
LICENCE = re.compile(r'^(CC BY(-SA)? [0-9.]+( [A-Za-z-]+)?|CC0( 1\.0)?|Public domain|PDM|Public Domain Mark 1\.0|CC BY(-SA)? 3\.0 IGO)$')
errors = []
warnings = []
warnings_seen = set()
LEGACY_LINKS = load_legacy()   # strings with literal markdown from before inline links; tolerated while unchanged
legacy_tolerated = set()


def err(msg):
    errors.append(msg)


# Launch gate (MenaVela): a public country needs every account ID in site/partners.json (empty = not set yet).
if PUBLIC_COUNTRIES:
    _missing = [k for k, v in PARTNERS.items() if not k.startswith('_') and k != 'clarityProject' and (not v or (isinstance(v, dict) and not all(v.values())))]
    if _missing:
        err(f'site/partners.json: IDs not set before launch: {", ".join(_missing)}')


def warn(msg):
    if msg not in warnings_seen:
        warnings_seen.add(msg)
        warnings.append(msg)


def check_site_translations():
    """Existing number errors still fail; new site-copy checks roll out as warnings."""
    errs, warns = site_checks()
    for message in errs:
        err(message)
    for message in warns:
        warn(message)


def airport_errors(airport, migrated=False):
    """Validate the existing airport and optional gateway/alternative metadata."""
    if migrated and not airport:
        return []
    if not isinstance(airport, dict):
        return ['bad airport']
    problems = []
    if not (isinstance(airport.get('iata'), str) and re.fullmatch(r'[A-Z]{3}', airport['iata'])
            and all(isinstance(airport.get(k), str) and airport[k].strip() for k in ('name', 'address'))):
        problems.append('bad airport')
    if 'mode' in airport and airport['mode'] != 'gateway':
        problems.append('bad airport mode')
    if 'alternative' in airport:
        alt = airport['alternative']
        if airport.get('mode') != 'gateway':
            problems.append('airport alternative requires gateway mode')
        if not (isinstance(alt, dict) and isinstance(alt.get('iata'), str)
                and re.fullmatch(r'[A-Z]{3}', alt['iata'])
                and all(isinstance(alt.get(k), str) and alt[k].strip() for k in ('name', 'address', 'note'))):
            problems.append('incomplete airport alternative')
    return problems


def link_errors(data, label, lang, available, drafted=None):
    """Inline-link rules for one English article or overlay: [text](country/slug) only, in body fields only,
    and the target must be a guide that is live in `lang` (`available` = {"country/slug"}).

    `drafted` (translations only): guides that exist in English but are not live in `lang`. generate.py
    renders such a link as plain text, so it is a warning: an English-only change (unpublishing a guide
    for safety, say) must not block the deploy until 14 translations are edited."""
    for path, s in walk_strings(data):
        if path.startswith('review') or '](' not in s:
            continue
        bad = invalid_markup(s)
        if bad and string_hash(s) in LEGACY_LINKS:
            legacy_tolerated.add(string_hash(s)); bad = []
        for m in bad:
            err(f'{label}: {path}: {m}; external URLs, #anchors and /paths are not links, write [text](country/slug)')
        valid = [t for _, t in find_links(s) if is_valid_target(t)]
        if valid and not is_body_path(path):
            err(f'{label}: {path}: link markup in a heading, title or other non-body field')
        for t in valid:
            if t in available:
                continue
            if drafted is not None and t in drafted:
                warn(f'{label}: {path}: link target {t} is not live in {lang}; shown as plain text')
            else:
                err(f'{label}: {path}: link target {t} is not a guide published in {lang}')


def check_retired_archive():
    if not RETIRED_COUNTRIES and not POLICY.get('retiredArchive'):
        return set()   # MenaVela has never retired a country
    manifest_path = RETIRED_ARCHIVE / 'manifest.json'
    urls_path = RETIRED_ARCHIVE / 'retired-urls.json'
    if not manifest_path.exists() or not urls_path.exists():
        err(f'retired archive missing at {RETIRED_ARCHIVE}')
        return set()
    manifest = json.loads(manifest_path.read_text())
    if set(manifest.get('countries', {})) != RETIRED_COUNTRIES:
        err('retired archive countries differ from country policy')
    for row in manifest.get('files', []):
        path = RETIRED_ARCHIVE / row['path']
        if not path.exists():
            err(f'retired archive file missing: {row["path"]}')
            continue
        data = path.read_bytes()
        if len(data) != row['bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
            err(f'retired archive checksum mismatch: {row["path"]}')
    urls = json.loads(urls_path.read_text())
    if len(urls) != len(set(urls)) or len(urls) != manifest.get('pageCount'):
        err('retired URL inventory count or uniqueness mismatch')
    for url in urls:
        parts = url.strip('/').split('/')
        if len(parts) < 2 or parts[0] not in LANGS or parts[1] not in RETIRED_COUNTRIES:
            err(f'invalid retired URL: {url}')
    return set(urls)


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links, self.srcs, self.meta, self.canon, self.ldjson, self._ld, self.anchors, self.ids, self.lang = [], [], {}, [], [], False, [], set(), None
        self.alternates = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a: self.ids.add(a['id'])
        if tag == 'html': self.lang = a.get('lang')
        if tag == 'a' and a.get('href'): self.links.append(a['href']); self.anchors.append(a)
        if tag == 'option' and a.get('value'): self.links.append(a['value'])
        if tag in ('img', 'script', 'link') and (a.get('src') or (tag == 'link' and a.get('rel') == 'stylesheet')):
            self.srcs.append(a.get('src') or a.get('href'))
        if tag == 'img' and a.get('srcset'):
            self.srcs += [x.strip().split(' ')[0] for x in a['srcset'].split(',')]
        if tag == 'img':
            # alt="" is allowed: decorative images (home country cards, whose link names the country) say nothing.
            if 'alt' not in a: err(f'img without alt: {a.get("src")}')
            for k in ('width', 'height'):
                if not a.get(k): err(f'img without {k}: {a.get("src")}')
        if tag == 'meta' and a.get('name'): self.meta[a['name']] = a.get('content', '')
        if tag == 'meta' and a.get('property'): self.meta[a['property']] = a.get('content', '')
        if tag == 'link' and a.get('rel') == 'canonical': self.canon.append(a['href'])
        if tag == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'): self.alternates[a['hreflang']] = a['href']
        if tag == 'script' and a.get('type') == 'application/ld+json': self._ld = True; self.ldjson.append('')

    def handle_endtag(self, tag):
        if tag == 'script': self._ld = False

    def handle_data(self, data):
        if self._ld: self.ldjson[-1] += data


def check_articles():
    published = {}
    for folder in sorted(p for p in CONTENT.iterdir() if (p / 'registry.json').exists()):
        country = folder.name
        if country in RETIRED_COUNTRIES:
            continue
        ledger = json.loads((folder / 'photos.json').read_text()) if (folder / 'photos.json').exists() else {}
        owners = {}
        for row in json.loads((folder / 'registry.json').read_text()):
            f = folder / 'en' / f"{row['slug']}.json"
            if not f.exists():   # planned but not yet drafted
                if row.get('status') == 'published': err(f"{country}/{row['slug']}: registry says published but the file is missing")
                continue
            a = json.loads(f.read_text())
            s = f"{country}/{a['slug']}"
            if a.get('review', {}).get('status') != 'published' and s != os.environ.get('MENAVELA_CHECK'):
                continue
            published[s] = a
            migrated = bool(a['review'].get('migratedFrom'))   # imported unchanged; shortfalls are listed in review.belowStandard
            suffix, (x0, x1, y0, y1) = GEO.get(country) or SECTION_GEO[country]
            for k in ('title', 'description', 'intro', 'answer', 'duration', 'base', 'season', 'searchIntent', 'publishedAt', 'modifiedAt') + (() if migrated else ('province',)):
                if not a.get(k): err(f'{s}: missing {k}')
            if not migrated and not 50 <= len(a.get('description', '')) <= 170: err(f'{s}: description length {len(a.get("description", ""))}')
            if migrated and len(a.get('description', '')) < 50: err(f'{s}: description too short')
            if len(a.get('title', '')) > 75: err(f'{s}: title longer than 75 characters')
            if not migrated and len(a.get('sections', [])) < 4: err(f'{s}: fewer than 4 sections')
            # an unknown kind drops the guide from the country page and the theme hubs ("itinerary" did, 2026-11-02 audit A038)
            if a.get('kind', 'destination') not in ('planning', 'destination', 'itineraries'): err(f'{s}: kind {a.get("kind")!r} is not planning, destination or itineraries')
            practical = a.get('kind') == 'planning'   # entry, SIM, money and similar guides need no food or hotel section
            if not migrated and len(a.get('food', [])) < 3 and not (practical and not a.get('food')): err(f'{s}: fewer than 3 food items')
            for f in a.get('food', []):
                for k in (('name', 'description') if migrated else ('name', 'description', 'whereToLook', 'mealPlan')):
                    if not f.get(k): err(f'{s}: food item missing {k}')
            if not migrated and len(a.get('faqs', [])) < 4: err(f'{s}: fewer than 4 FAQs')
            checked = [x for x in a.get('sources', []) if x.get('checkedOn')]
            if not migrated and len(checked) < 3: err(f'{s}: fewer than 3 checked sources')
            # "Facts checked" on the page must not be older than a source the page lists as checked later: a recheck
            # moves review.factCheckedOn together with the source's checkedOn (english-edition-rules, two dates).
            fact_checked = a['review'].get('factCheckedOn')
            if not migrated and not fact_checked: err(f'{s}: published without review.factCheckedOn')
            newest = max((x['checkedOn'] for x in checked), default='')
            if fact_checked and newest > fact_checked:
                err(f'{s}: review.factCheckedOn {fact_checked} is older than a source checked on {newest}')
            for src in a.get('sources', []):
                if not (src.get('url', '').startswith('http') and (migrated or src.get('supports')) and (migrated or src.get('linkOnly') or re.match(r'\d{4}-\d{2}-\d{2}$', src.get('checkedOn') or ''))):
                    err(f'{s}: incomplete source {src.get("label")}')
            if not a.get('hotelBases') and not practical: err(f'{s}: no hotel bases')
            for b in a.get('hotelBases', []):
                hotel_country = b.get('country', country)
                if hotel_country not in GEO:
                    err(f'{s}: unsupported hotel base country {hotel_country!r}')
                    hotel_country = country
                hotel_suffix = GEO[hotel_country][0]
                if not (b.get('name') and b.get('address', '').endswith(hotel_suffix)): err(f'{s}: bad hotel base {b}')
                if b.get('officialBookingUrl') and not b['officialBookingUrl'].startswith('https://'):
                    err(f'{s}: bad official accommodation URL {b["officialBookingUrl"]}')
            ap = a.get('airport') or {}
            for problem in airport_errors(ap, migrated):
                err(f'{s}: {problem}')
            lon, lat = (a.get('coordinates') or [(x0 + x1) / 2, (y0 + y1) / 2])
            if not (x0 <= lon <= x1 and y0 <= lat <= y1): err(f'{s}: coordinates outside {suffix}')
            for o in a.get('offers', []):
                if 'section' in o and (type(o['section']) is not int or not 0 <= o['section'] < len(a.get('sections', []))):
                    err(f'{s}: bad offer section {o.get("id")}: {o["section"]!r}')
                u = urlparse(o.get('url', ''))
                if u.scheme != 'https' or u.netloc != 'www.viator.com' or not re.search(r'/d\d+-[0-9A-Za-z_]+$', u.path) and o.get('type') == 'tour':
                    err(f'{s}: bad Viator URL {o.get("url")}')
                if not re.match(r'^[a-z0-9-]+$', o.get('id', '')): err(f'{s}: bad offer id')
            photos = a.get('photos', [])
            if not migrated and len(photos) < 4: err(f'{s}: fewer than 4 photos')
            if migrated and not photos: err(f'{s}: no photos')
            if len(set(photos)) != len(photos): err(f'{s}: repeated photo')
            for pid in photos:
                p = ledger.get(pid)
                if not p: err(f'{s}: photo {pid} not in ledger'); continue
                if not migrated and p['article'] != a['slug']: err(f'{s}: photo {pid} belongs to {p["article"]}')
                if not migrated: owners.setdefault(pid, []).append(a['slug'])
                for k in (('alt', 'author', 'license', 'licenseUrl', 'source', 'changes') if migrated else ('alt', 'author', 'license', 'licenseUrl', 'source', 'sourceTitle', 'visuallyReviewed', 'changes')):
                    if not p.get(k): err(f'{s}: photo {pid} missing {k}')
                if not migrated and not LICENCE.match(p.get('license', '')): err(f'{s}: photo {pid} licence {p.get("license")}')
                for suffix in ('', '-800'):
                    if not (ROOT / 'site' / 'assets' / 'photos' / country / f'{pid}{suffix}.webp').exists(): err(f'{s}: missing file {pid}{suffix}.webp')
            x = a.get('experience')
            if x:   # a contributor's travel note (the founder's by default): their own diary, their own photo
                if not (x.get('text') and re.match(r'^\d{4}-\d{2}$', x.get('visited', '')) and isinstance(x.get('section'), int)): err(f'{s}: experience needs text, visited (YYYY-MM) and section')
                if x.get('by', 'yuki-ikemori') not in CONTRIBUTORS: err(f'{s}: experience by unknown contributor {x.get("by")}')
                if x.get('photo'):
                    if not x.get('alt'): err(f'{s}: experience photo needs alt')
                    if x['photo'].get('by') and x['photo']['by'] not in CONTRIBUTORS: err(f'{s}: experience photo by unknown contributor {x["photo"]["by"]}')
                    for suffix in ('', '-800'):
                        if not (ROOT / 'site' / 'assets' / 'photos' / country / f'{x["photo"]["id"]}{suffix}.webp').exists(): err(f'{s}: missing file {x["photo"]["id"]}{suffix}.webp')
        for pid, arts in owners.items():
            if len(arts) > 1: err(f'{country}: photo {pid} used by {arts}')
        seen = {}
        for pid, p in ledger.items():
            for key in (p['sourceTitle'], p.get('sourceSha1')):
                if key and key in seen: err(f'{country}: {pid} duplicates source of {seen[key]}')
                if key: seen[key] = pid
        items = [(k, int(v['dhash'], 16)) for k, v in ledger.items() if v.get('dhash')]
        for i, (k1, h1) in enumerate(items):
            for k2, h2 in items[i + 1:]:
                if ledger[k1]['article'] != ledger[k2]['article'] and (h1 ^ h2).bit_count() < 8:
                    err(f'{country}: {k1} and {k2} look near-identical (dhash)')
    # Inline links in English. When one article is being checked before publication (article_check.py), a
    # link to any existing English guide is accepted; validate.py at release requires it to be published.
    available = set(published)
    if os.environ.get('MENAVELA_CHECK'):
        available |= {f'{f.parent.parent.name}/{f.stem}' for f in CONTENT.glob('*/en/*.json') if f.parent.parent.name not in RETIRED_COUNTRIES}
    for s, a in published.items():
        link_errors(a, s, 'en', available)
    return published


def check_links(published, live, fallback=None):
    """Inline links in every translation that is live, and no link markup in country pages."""
    fallback = fallback or {}
    drafted = {f'{f.parent.parent.name}/{f.stem}' for f in CONTENT.glob('*/en/*.json')}
    for lang in sorted(set(live) | set(fallback)):
        available = set(live.get(lang, ())) | set(fallback.get(lang, ()))
        for s in sorted(available):
            country, slug = s.split('/')
            f = CONTENT / country / lang / f'{slug}.json'
            data = published[s]   # a stale overlay (or hidden country) serves the English text
            if f.exists():
                tr = json.loads(f.read_text())
                if tr.get('review', {}).get('status') == 'published' and tr.get('sourceModifiedAt') == data['modifiedAt']:
                    data = tr
            link_errors(data, f'{lang}/{s}', lang, available, drafted)
    for f in sorted(CONTENT.glob('*/country.json')) + sorted(CONTENT.glob('*/*/country.json')):
        for path, text in walk_strings(json.loads(f.read_text())):
            if '](' in text:
                err(f'{f.relative_to(CONTENT)}: {path}: link markup is not allowed on country pages')
    for f in sorted(CONTENT.glob('*/routes.json')):   # "Where to go next" boxes (route_links in site/generate.py)
        country = f.parent.name
        for slug, targets in json.loads(f.read_text()).items():
            if f'{country}/{slug}' not in published: err(f'{f.relative_to(CONTENT)}: {slug} is not a published guide')
            for t in targets:
                k = t if '/' in t else f'{country}/{t}'
                if k not in published or k == f'{country}/{slug}': err(f'{f.relative_to(CONTENT)}: {slug} -> {t} is not another published guide')
    if legacy_tolerated:
        print(f'note  {len(legacy_tolerated)} unchanged legacy strings with literal [text](url) markup tolerated (tools/inline_links_legacy.json); they render as plain text')


def changed_guides(paths):
    """PR mode: {"country/slug"} whose English or overlay changed, or None (check everything) when a change
    could affect every overlay (tools, generator, UI copy, anything outside content/<country>/<lang>/<slug>.json)."""
    only = set()
    for path in paths:
        parts = path.split('/')   # repository-relative paths; MenaVela lives at the repository root
        if parts[0] != 'content':
            if parts[0] in ('docs', '.work', '.claude'):
                continue   # notes the build never reads
            if path.endswith('.md') and 'site' not in parts and 'tools' not in parts:
                continue
            if path.startswith('.github/') and 'menavela' not in path:
                continue
            return None
        rest = parts[1:]
        if len(rest) == 3 and rest[2].endswith('.json') and rest[1] not in ('routemaps', 'areamaps'):
            only.add(f'{rest[0]}/{rest[2][:-5]}')   # content/<country>/<lang or en>/<slug>.json
        # other content files (registry, photos, country.json, maps) are covered by the whole-site checks
    return only


# Cache of per-overlay translation check results (the slow part of validate.py, ~90% of its time).
# translation_check.check(country, lang, slug) is a pure function of the English file, the overlay file and
# the translation_* / inline_links code and data plus site/content.json (checker_files), so a result is reused only when the hash of exactly those
# inputs is unchanged; any edit to a guide, an overlay or a checker re-runs the check. CI keeps the file
# between runs with actions/cache; without MENAVELA_CHECK_CACHE nothing is cached.
CHECK_CACHE_PATH = os.environ.get('MENAVELA_CHECK_CACHE')
_check_cache, _check_cache_used = {}, {}
_check_stats = {'hit': 0, 'run': 0}


def checker_files():
    """Every file translation_check.check() reads besides the two content files (test_validate_cache.py
    keeps this in step with its imports): the translation_* and inline_links modules and their data."""
    tools = ROOT / 'tools'
    return sorted(f for pattern in ('translation*.py', 'translation*.json', 'inline_links*.py', 'inline_links*.json')
                  for f in tools.glob(pattern) if not f.name.startswith('test_')) + [ROOT / 'site' / 'content.json']


def _checker_hash():
    h = hashlib.sha256()
    for f in checker_files():
        h.update(f.name.encode() + b'\0' + f.read_bytes() + b'\0')
    return h.hexdigest()


def load_check_cache():
    global _check_cache
    if not CHECK_CACHE_PATH or not Path(CHECK_CACHE_PATH).exists():
        return
    try:
        data = json.loads(Path(CHECK_CACHE_PATH).read_text())
    except (OSError, ValueError):
        return
    if data.get('checker') == _checker_hash():
        _check_cache = data.get('results', {})


def save_check_cache(partial=False):
    """Keeps only the entries this run used (stale hashes drop out); a partial (PR-mode) run keeps the rest too."""
    if not CHECK_CACHE_PATH:
        return
    Path(CHECK_CACHE_PATH).parent.mkdir(parents=True, exist_ok=True)
    results = {**_check_cache, **_check_cache_used} if partial else _check_cache_used
    Path(CHECK_CACHE_PATH).write_text(json.dumps({'checker': _checker_hash(), 'results': results}))
    print(f'note  translation checks: {_check_stats["run"]} run, {_check_stats["hit"]} reused from cache (inputs unchanged)')


def cached_translation_check(country, lang, slug):
    if not CHECK_CACHE_PATH:
        return check_translation(country, lang, slug)
    h = hashlib.sha256()
    for f in (CONTENT / country / 'en' / f'{slug}.json', CONTENT / country / lang / f'{slug}.json'):
        h.update(f.read_bytes() + b'\0')
    key = f'{country}/{lang}/{slug}:{h.hexdigest()}'
    if key in _check_cache:
        _check_stats['hit'] += 1
        errs, warns = _check_cache[key]
    else:
        _check_stats['run'] += 1
        errs, warns = check_translation(country, lang, slug)
    _check_cache_used[key] = [list(errs), list(warns)]
    return errs, warns


def check_translations(published, only=None):
    """Published overlays must pass the translation checks and match the current English version.

    Returns (live, fallback). fallback = {lang: ["country/slug"]}: a public guide whose English changed
    after translation; generate.py serves the English text there (noindex) until it is re-translated.
    only: set of "country/slug" whose overlays get the full (slow) translation checks; None = all.
    """
    live, fallback = {}, {}
    for s, en in published.items():
        country, slug = s.split('/')
        for f in sorted((CONTENT / country).glob(f'*/{slug}.json')):
            lang = f.parent.name
            if lang in ('en', 'routemaps', 'areamaps'):   # routemaps/ and areamaps/<slug>.json are maps, not overlays
                continue
            tr = json.loads(f.read_text())
            if tr.get('review', {}).get('status') != 'published':
                if country in HIDDEN_COUNTRIES:
                    if not (CONTENT / country / lang / 'country.json').exists(): err(f'{lang}/{country}: no country.json')
                    live.setdefault(lang, []).append(s)
                continue
            if tr.get('sourceModifiedAt') != en['modifiedAt']:
                if country in HIDDEN_COUNTRIES:
                    print(f'note  {lang}/{s}: hidden URL retained with current English fallback until translation is updated')
                    if not (CONTENT / country / lang / 'country.json').exists(): err(f'{lang}/{country}: no country.json')
                    live.setdefault(lang, []).append(s)
                else:
                    print(f'note  {lang}/{s}: English changed since translation; English text served at this URL (noindex) until updated')
                    fallback.setdefault(lang, []).append(s)
                continue
            if tr['review'].get('migratedOn'):   # imported unchanged from MonoNippon: structure only
                for k in ('title', 'description', 'intro', 'answer'):
                    if not tr.get(k): err(f'{lang}/{s}: missing {k}')
                for k in ('sections', 'faqs', 'food', 'offers'):
                    if len(tr.get(k, [])) != len(en.get(k, [])): err(f'{lang}/{s}: {k} count differs from English')
            elif only is None or s in only:
                errs, warns = cached_translation_check(country, lang, slug)
                for m in errs: err(f'{lang}/{s}: {m}')
                for m in warns: warn(f'{lang}/{s}: {m}')
            if not (CONTENT / country / lang / 'country.json').exists(): err(f'{lang}/{country}: no country.json')
            live.setdefault(lang, []).append(s)
    # generate.py serves the fallback only where the language has a live guide of that country
    for lang, rows in list(fallback.items()):
        fallback[lang] = [s for s in rows if any(x.split('/')[0] == s.split('/')[0] for x in live.get(lang, ()))]
        if not fallback[lang]: del fallback[lang]
    return live, fallback


def check_itinerary_stops(published):
    """Published itineraries need map or explicit stops; explicit targets must be published."""
    for key, article in published.items():
        if article.get('kind') != 'itineraries':
            continue
        country, slug = key.split('/')
        path = CONTENT / country / 'routemaps' / f'{slug}.json'
        route = json.loads(path.read_text()) if path.exists() else None
        for message in itinerary_stop_errors(country, article, route, published):
            err(f'{key}: {message}')


def check_areamaps(published):
    """content/<country>/areamaps/<slug>.json: input check of each area map (site/areamap.py) against its published guide."""
    sys.path.insert(0, str(ROOT / 'site'))
    import areamap
    for f in sorted(CONTENT.glob('*/areamaps/*.json')):
        a = published.get(f'{f.parent.parent.name}/{f.stem}')
        if a is None: err(f'{f.relative_to(CONTENT)}: no published guide {f.stem}'); continue
        for msg in areamap.check(json.loads(f.read_text()), len(a['sections'])):
            err(f'{f.relative_to(CONTENT)}: {msg}')


def calendar_source_errors(row, langs=LANGS):
    """Each event needs dated source pages with labels in all site languages (`langs`: English only before launch)."""
    from datetime import date
    source = row.get('source')
    sources = [source] if isinstance(source, dict) else source if isinstance(source, list) else []
    if not sources:
        return ['missing or empty source']
    problems = []
    for i, item in enumerate(sources):
        where = f'source[{i}]'
        if not isinstance(item, dict):
            problems.append(f'{where}: expected source object')
            continue
        url = item.get('url')
        try:
            parsed = urlparse(url) if isinstance(url, str) else None
            if not (parsed and parsed.scheme in ('https', 'http') and parsed.hostname
                    and not any(c.isspace() for c in url)):
                problems.append(f'{where}: bad URL')
        except ValueError:
            problems.append(f'{where}: bad URL')
        checked = item.get('checkedOn')
        try:
            if not isinstance(checked, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', checked):
                raise ValueError
            date.fromisoformat(checked)
        except ValueError:
            problems.append(f'{where}: bad checkedOn')
        labels = item.get('label')
        if not isinstance(labels, dict) or any(
                not isinstance(labels.get(lang), str) or not labels[lang].strip() for lang in langs):
            problems.append(f'{where}: labels must be written in all {len(langs)} languages')
    return problems


def check_calendar(published):
    """site/calendar.json: rows point at public countries and published guides; returns the languages with a complete page."""
    from datetime import date
    ids = [r['id'] for r in CAL['rows']]
    if len(ids) != len(set(ids)): err('calendar: duplicate row ids')
    # Rows of hidden countries are prepared before launch (MenaVela, 2026-11-29): the generator builds the calendar and
    # the entry table only from public countries' rows. While no country is public no page exists, so the 14 translations
    # may still be on their way; from the first public country on, every row needs every language.
    prelaunch = not PUBLIC_COUNTRIES
    for r in CAL['rows']:
        where = f'calendar {r["id"]}'
        for problem in calendar_source_errors(r, ('en',) if prelaunch else LANGS):
            err(f'{where}: {problem}')
        if r['country'] not in PAGE_COUNTRIES: err(f'{where}: country {r["country"]} is not public or hidden')
        if f'{r["country"]}/festivals-and-events-{r["country"]}' not in published: err(f'{where}: no published country calendar')
        if r['status'] not in ('confirmed', 'provisional', 'expected'): err(f'{where}: status {r["status"]}')
        if len(r['start']) != len(r['end']) or r['start'] > r['end']: err(f'{where}: dates {r["start"]}..{r["end"]}')
        try:
            [date.fromisoformat(x if len(x) == 10 else x + '-01') for x in (r['start'], r['end'])]
        except ValueError: err(f'{where}: bad date')
        if not str(CAL['year']) in (r['start'][:4], r['end'][:4]): err(f'{where}: not in {CAL["year"]}')
        for w in r['where']:
            if '/' in w and w not in published: err(f'{where}: place {w} is not a published guide')
        if r.get('guide') and r['guide'] not in published: err(f'{where}: guide {r["guide"]} is not a published guide')
        if r.get('thisYear'):
            ty = r['thisYear']
            try:
                ts, te = date.fromisoformat(ty['start']), date.fromisoformat(ty['end'])
                if ts > te or te.year >= CAL['year']: err(f'{where}: thisYear must be a date range before {CAL["year"]}')
            except (KeyError, TypeError, ValueError): err(f'{where}: bad thisYear')
    entry_complete = check_entry(published)
    en = CAL['langs']['en']
    complete = []
    for lang, copy in CAL['langs'].items():
        missing = [k for k in en if not copy.get(k)] + [r['id'] for r in CAL['rows'] if not r['name'].get(lang)]
        if not missing: complete.append(lang)
        elif lang == 'en' or len(missing) < len(CAL['rows']): err(f'calendar {lang}: incomplete ({missing[:5]})')
    return complete, entry_complete


def check_entry(published):
    """site/entry-table.json: one row per public country, pointing at its published entry guide; returns complete languages."""
    countries = [r['country'] for r in ENTRY['rows']]
    if len(countries) != len(set(countries)) or not set(PUBLIC_COUNTRIES) <= set(countries) <= set(PAGE_COUNTRIES):
        err('entry table: rows must cover every public country once (rows of hidden countries may be prepared)')
    for r in ENTRY['rows']:
        if f'{r["country"]}/{r["guide"]}' not in published: err(f'entry table {r["country"]}: guide {r["guide"]} not published')
        if r['kind'] not in ('free', 'mixed', 'visa'): err(f'entry table {r["country"]}: kind {r["kind"]}')
    en = ENTRY['langs']['en']
    complete = []
    for lang, copy in ENTRY['langs'].items():
        missing = [k for k in en if not copy.get(k)] + [f'{r["country"]}.{k}' for r in ENTRY['rows'] for k in ('visa', 'before', 'passport') if r[k] and not r[k].get(lang)]
        cells = sum(1 for r in ENTRY['rows'] for k in ('visa', 'before', 'passport') if r[k])
        if not missing: complete.append(lang)
        elif PUBLIC_COUNTRIES or lang == 'en' or len(missing) < cells: err(f'entry table {lang}: incomplete ({missing[:5]})')
    return complete


def check_costs(published, live):
    theme = next(t for t in THEMES['themes'] if t['id'] == 'budget')
    guides = {s: a for s, a in published.items() if s.split('/')[0] in PUBLIC_COUNTRIES and theme_match(theme, a)}
    countries = [s.split('/')[0] for s in guides]
    if len(countries) != len(set(countries)):
        err('budget theme: more than one published trip-cost guide per country')
    for s, a in guides.items():
        for message in cost_summary_errors(a): err(f'{s}: {message}')
    for lang, available in {'en': published, **live}.items():
        expected = {s for s in guides if s in available}
        if not expected:
            continue
        page = DIST / lang / theme['path'] / 'index.html'
        if not page.exists():
            err(f'budget theme {lang}: page missing'); continue
        html = page.read_text()
        table = re.search(r'<section class="budget-compare">(.*?)</section>', html, re.S)
        paths = re.findall(r'<a href="/[^/]+/([^/]+/[^/]+)/">', table[1]) if table else []
        cards = re.findall(r'<a class="guide-card" href="/[^/]+/([^/]+/[^/]+)/">', html)
        if set(paths) != expected or len(paths) != len(expected):
            err(f'budget theme {lang}: table differs from published trip-cost guides')
        if set(cards) != expected or len(cards) != len(expected):
            err(f'budget theme {lang}: table and guide list disagree')
        if {s.split('/')[0] for s in paths} != {s.split('/')[0] for s in expected}:
            err(f'budget theme {lang}: comparison country set differs from published trip-cost guides')


@functools.lru_cache(maxsize=None)
def dist_exists(rel):
    """Whether DIST/rel exists. dist/ does not change while it is checked, and every page links the same few
    hundred targets: asking the file system each time was ~3.5 million stat calls per run (2026-11-16)."""
    return (DIST / rel).exists()


@functools.lru_cache(maxsize=None)
def dist_link_ok(rel):
    target = DIST / rel
    return target.is_file() or (target / 'index.html').exists()


def check_dist(origin, published, live, retired_urls, cal_langs=(), entry_langs=(), fallback=None):
    fallback = fallback or {}
    pages = sorted(DIST.rglob('index.html'))
    origin_netloc = urlparse(origin).netloc
    public_published = [s for s in published if s.split('/')[0] in PUBLIC_COUNTRIES]
    public_live = {lang: [s for s in rows if s.split('/')[0] in PUBLIC_COUNTRIES] for lang, rows in live.items()}
    langs = (['en'] if public_published else []) + sorted(lang for lang, rows in public_live.items() if rows)
    cal_pages = [l for l in langs if l in cal_langs]
    entry_pages = [l for l in langs if l in entry_langs]
    # Theme hubs exist per language only where the theme has a published guide there; every live language needs their copy.
    theme_pages = [(lang, t['path']) for t in THEMES['themes'] for lang in langs if (DIST / lang / t['path'] / 'index.html').exists()]
    for lang in langs:
        if not THEMES['label'].get(lang): err(f'themes: no label for {lang}')
        for t in THEMES['themes']:
            if not all(t['langs'].get(lang, {}).get(k) for k in ('label', 'title', 'description')): err(f'themes: {t["id"]} copy missing for {lang}')
    # Region hubs (/<lang>/<country>/<region>/): generate.py makes one for a region with four or more destination guides.
    region_pages = []
    for c in PUBLIC_COUNTRIES:
        # a region whose slug is also a guide's keeps its anchor on the country page (that path is the guide)
        slugs = {r['slug'] for r in json.loads((CONTENT / c / 'country.json').read_text()).get('regions', [])} - {s.split('/', 1)[1] for s in published if s.split('/')[0] == c}
        region_pages += [(lang, c, r) for lang in langs for r in sorted(slugs) if (DIST / lang / c / r / 'index.html').exists()]
    for lang, c, r in region_pages:
        cards = (DIST / lang / c / r / 'index.html').read_text().count('class="guide-card"')
        if cards < 4: err(f'/{lang}/{c}/{r}/: region hub with {cards} cards')
    # The Asia-wide hub exists in each live language with an Asia-wide guide.
    asia_hubs = [lang for lang in langs if (lang == 'en' and any(s.split('/')[0] == ASIA for s in published)) or any(s.split('/')[0] == ASIA for s in live.get(lang, []))]
    for lang in asia_hubs:
        if not (DIST / lang / ASIA / 'index.html').exists(): err(f'/{lang}/{ASIA}/: hub missing')
    expected = len(asia_hubs) + FRONTS + len(published) + sum(len(v) for v in live.values()) + sum(len(v) for v in fallback.values()) + 5 * len(langs) + len(cal_pages) + len(entry_pages) + len(theme_pages) + len(region_pages)   # editorial policy, privacy, terms, contact, contributors, festival calendar, entry table, theme and region hubs per language
    if len(pages) != expected: err(f'page count {len(pages)} != expected {expected}')
    sitemap, sitemap_files = set(), sorted(DIST.rglob('sitemap*.xml'))
    for sitemap_file in sitemap_files:
        xml = sitemap_file.read_text()
        locations = set(re.findall(r'<loc>([^<]+)</loc>', xml))
        alternate_urls = set(re.findall(r'<xhtml:link\b[^>]*\bhref="([^"]+)"', xml))
        if '<urlset' in xml:
            sitemap.update(locations)
        elif '<sitemapindex' not in xml:
            err(f'{sitemap_file.relative_to(DIST)}: unrecognised sitemap format')
        for url in locations | alternate_urls:
            path_parts = urlparse(url).path.strip('/').split('/')
            if len(path_parts) > 1 and path_parts[1] in NON_PUBLIC_COUNTRIES:
                err(f'{sitemap_file.relative_to(DIST)}: non-public country URL {url}')
    robots = (DIST / 'robots.txt').read_text()
    disallows = [value.strip() for value in re.findall(r'^\s*Disallow\s*:\s*(.*)$', robots, re.M) if value.strip()]
    if disallows: err(f'robots.txt has blocking rules {disallows}')
    if public_published and f'Sitemap: {origin}/sitemap.xml' not in robots: err('robots.txt lacks sitemap')
    indexable, alternates, robots_by_url = set(), {}, {}
    tags = {'no': 'nb', 'pt': 'pt-PT'}
    hreflang_tags = {**tags, 'pt': 'pt'}   # hreflang uses plain "pt" (2026-11-11); html lang stays pt-PT
    for page in pages:
        rel = '/' + str(page.parent.relative_to(DIST)).replace('.', '') + '/'
        rel = rel.replace('//', '/')
        html = page.read_text()
        p = Page(); p.feed(html)
        where = rel
        path_parts = rel.strip('/').split('/')
        if rel == '/' or (len(path_parts) == 1 and path_parts[0] in LANGS):
            hero = re.search(r'<section class="landing-hero".*?</section>', html, re.S)
            expected_hero = '/assets/' + FRONT_IMAGES[HOME_HERO]['file'] if HOME_HERO in FRONT_IMAGES else None
            if expected_hero and (not hero or expected_hero not in hero.group()): err(f'{where}: home hero is not {HOME_HERO}')
            for country in NON_PUBLIC_COUNTRIES:
                if not PUBLIC_COUNTRIES and country == HOME_HERO:
                    continue   # before launch every country is hidden: the noindex home page previews the launch hero
                hidden_image = FRONT_IMAGES.get(country, {}).get('file')
                if hero and hidden_image and f'/assets/{hidden_image}' in hero.group(): err(f'{where}: home hero uses non-public country {country}')
        if 'letmeallez.js' in html or 'scripts.stay22.com' in html: err(f'{where}: Stay22 page script (removed 2026-10-24; links only)')
        code = rel.strip('/').split('/')[0] or 'en'
        # Guide pages end with two collapsed lists (sources, photo credits); the advice line sits outside them (2026-10-30).
        if '<article class="guide"' in html:
            refs = re.findall(r'<details class="refs"( open)?>.*?</details>', html, re.S)
            advice = html_escape(SOURCES_ADVICE.get(code, ''))
            if 'id="sources"' not in html or len(refs) != 2 or any(refs): err(f'{where}: sources and photo credits are not two closed details.refs')
            elif advice and (advice not in html or any(advice in m for m in re.findall(r'<details class="refs">.*?</details>', html, re.S))): err(f'{where}: sources advice is not visible outside details')
        if len(p.canon) != 1 or p.canon[0] != origin + rel: err(f'{where}: canonical {p.canon}')
        if not p.lang: err(f'{where}: no html lang')
        if p.lang != tags.get(code, code): err(f'{where}: html lang {p.lang}')
        # The only allowed references to the other Vela sites are in the footer's sister-site block (Yuki 11/29); any other
        # mention of one (name in any inflection, or domain) is a copy leftover from the site this one was built from.
        sister_free = re.sub(r'<div class="footer-sister">.*?</div></div>', '', html, flags=re.S)
        for bad in ('chatgpt.site', 'mononippon.com'):
            if bad in sister_free: err(f'{where}: references {bad}')
        for leftover in sorted(set(m.group(0) for m in OTHER_VELA.finditer(sister_free))):
            err(f'{where}: names another sister site outside the sister block: {leftover}')
        if code in SISTER_LANGS and f'href="https://asiavela.com/{code}/"' not in html: err(f'{where}: no sister-site link to AsiaVela')
        if code in SISTER_LANGS and 'href="https://latamvela.com/' not in html: err(f'{where}: no sister-site link to LatamVela')
        robots_meta = p.meta.get('robots', '')
        robots_by_url[origin + rel] = robots_meta
        hidden_country = path_parts[1] if len(path_parts) > 1 and path_parts[1] in HIDDEN_COUNTRIES else None
        retired_country = path_parts[1] if len(path_parts) > 1 and path_parts[1] in RETIRED_COUNTRIES else None
        if retired_country:
            err(f'{where}: retired country page was generated')
        if hidden_country:
            if 'noindex' not in robots_meta: err(f'{where}: hidden country is indexable')
            if p.alternates: err(f'{where}: hidden country has hreflang alternates')
            if origin + rel in sitemap: err(f'{where}: hidden country is in sitemap')
        if robots_meta.startswith('index'):
            indexable.add(origin + rel)
            alternates[origin + rel] = p.alternates
            if not p.meta.get('description'): err(f'{where}: no description')
            # Link previews (Facebook, X, LINE, Slack): every indexable page shares a large image that exists.
            for k in ('og:title', 'og:description', 'og:image', 'og:image:alt', 'twitter:image'):
                if not p.meta.get(k): err(f'{where}: no {k}')
            if p.meta.get('og:url') != origin + rel: err(f'{where}: og:url {p.meta.get("og:url")}')
            if p.meta.get('twitter:card') != 'summary_large_image': err(f'{where}: twitter:card {p.meta.get("twitter:card")}')
            img = p.meta.get('og:image', '')
            if not img.startswith(origin + '/assets/') or not dist_exists(img[len(origin) + 1:]): err(f'{where}: og:image missing {img}')
            if origin + rel not in (p.alternates.get(hreflang_tags.get(code, code)), p.alternates.get('x-default') if rel == '/' else None): err(f'{where}: hreflang does not list itself')
            if 'x-default' not in p.alternates: err(f'{where}: no x-default')
        elif 'noindex' not in robots_meta:
            err(f'{where}: robots meta missing')
        for block in p.ldjson:
            try:
                json.loads(block)
                if robots_meta.startswith('index'):
                    for country in NON_PUBLIC_COUNTRIES:
                        if re.search(rf'{re.escape(origin)}/[a-z-]+/{re.escape(country)}(?:/|")', block):
                            err(f'{where}: structured data links to non-public country {country}')
            except Exception: err(f'{where}: invalid JSON-LD')
        for href in p.links:
            if href.startswith('#'):
                if href[1:] not in p.ids: err(f'{where}: broken anchor {href}')
            else:
                parsed_href = urlparse(href)
                same_origin = parsed_href.scheme in ('http', 'https') and parsed_href.netloc == origin_netloc
                if not href.startswith('/') and not same_origin:
                    continue
                path = (parsed_href.path if same_origin else href).split('#')[0]
                if not dist_link_ok(path.lstrip('/')) and not (hidden_country and not PUBLIC_COUNTRIES and path.strip('/').split('/')[-1] in PRELAUNCH_COMMON):
                    err(f'{where}: broken link {href}')
                target_parts = path.strip('/').split('/')
                if robots_meta.startswith('index') and len(target_parts) > 1 and target_parts[1] in NON_PUBLIC_COUNTRIES:
                    err(f'{where}: indexable page links to non-public country {href}')
        for src in p.srcs:
            if src and src.startswith('/') and not dist_exists(src.split('?')[0].lstrip('/')): err(f'{where}: missing asset {src}')   # ?v= is the cache-busting hash
        def id_ok(q, key, value):
            # An empty partner ID is allowed only on hidden-country pages (pre-launch review); a public country
            # still fails the build while an ID is empty (partners check).
            return q.get(key) == [value] or (bool(hidden_country) and not value)
        for a in p.anchors:
            u = urlparse(a['href'])
            target_parts = u.path.strip('/').split('/')
            if 'destination-card' in a.get('class', '').split() and len(target_parts) > 1 and target_parts[1] in NON_PUBLIC_COUNTRIES:
                err(f'{where}: destination card links to non-public country {a["href"]}')
            if u.netloc == 'www.viator.com' and not u.query and 'sponsored' in a.get('rel', '') and re.search(r'/d\d+-', u.path):
                continue   # a cited product page: plain reference, no tracking, flagged sponsored
            # Provider privacy notices are ordinary references, not commission links.
            if u.netloc == 'www.viator.com' and u.path != '/support/privacyPolicy':
                q = parse_qs(u.query)
                if not id_ok(q, 'pid', PARTNERS['viator']['pid']) or not id_ok(q, 'mcid', PARTNERS['viator']['mcid']) or q.get('medium') != ['link'] or not q.get('campaign'): err(f'{where}: Viator parameters {a["href"]}')
                if 'sponsored' not in a.get('rel', ''): err(f'{where}: Viator link without sponsored')
            if u.netloc == '12go.asia' and (parse_qs(u.query).get('z') or 'sponsored' in a.get('rel', '')):   # a cited 12Go page stays a plain reference
                q = parse_qs(u.query)
                if not id_ok(q, 'z', PARTNERS['twelveGoId']) or not re.match(r'^/(en|de|fr|es|it)/travel/[a-z-]+/[a-z-]+$', u.path): err(f'{where}: 12Go parameters {a["href"]}')
                if 'sponsored' not in a.get('rel', ''): err(f'{where}: 12Go link without sponsored')
            if u.netloc == 'www.klook.com':
                q = parse_qs(u.query)
                if not id_ok(q, 'aid', PARTNERS['klookAid']) or not q.get('query'): err(f'{where}: Klook parameters {a["href"]}')
                if 'sponsored' not in a.get('rel', ''): err(f'{where}: Klook link without sponsored')
            if u.netloc == 'www.getyourguide.com':
                q = parse_qs(u.query)
                if not id_ok(q, 'partner_id', PARTNERS['getYourGuidePartnerId']) or not q.get('cmp') or not q.get('q'): err(f'{where}: GetYourGuide parameters {a["href"]}')
                if 'sponsored' not in a.get('rel', ''): err(f'{where}: GetYourGuide link without sponsored')
            if u.netloc == 'www.stay22.com' and u.path != '/privacy':
                q = parse_qs(u.query)
                if not id_ok(q, 'aid', PARTNERS['stay22Aid']) or not q.get('address') or not q.get('campaign'): err(f'{where}: Stay22 parameters {a["href"]}')
                if 'flight' in u.path or 'expedia' in u.path:
                    if not re.match(r'^[A-Z]{3}$', (q.get('toiata') or [''])[0]): err(f'{where}: Stay22 flight without IATA')
                for key in ('checkin', 'checkout'):   # documented Allez parameters (YYYY-MM-DD); dates come in pairs
                    if q.get(key) and not re.match(r'^\d{4}-\d{2}-\d{2}$', q[key][0]): err(f'{where}: Stay22 {key} not YYYY-MM-DD')
                if bool(q.get('checkin')) != bool(q.get('checkout')): err(f'{where}: Stay22 checkin without checkout or the reverse')
                if 'sponsored' not in a.get('rel', ''): err(f'{where}: Stay22 link without sponsored')
            if a.get('target') == '_blank' and 'noopener' not in a.get('rel', ''): err(f'{where}: target _blank without noopener')
    for url, alts in alternates.items():
        for h, target in alts.items():
            if target not in indexable: err(f'{url}: hreflang {h} points to non-indexable {target}')
            elif alternates[target] != alts: err(f'{url}: hreflang set differs from {target}')
    if indexable != sitemap: err(f'sitemap mismatch: only-indexable={sorted(indexable - sitemap)} only-sitemap={sorted(sitemap - indexable)}')
    report = json.loads((DIST / 'build-report.json').read_text())
    report_indexable = {origin + path for path in report.get('indexable', [])}
    if report_indexable != indexable: err('build-report indexable URLs differ from generated pages')
    if set(report.get('articles', {})) != PUBLIC_COUNTRIES: err('build-report article countries differ from public policy')
    common_urls = {origin + '/'} | {f'{origin}/{lang}/' for lang in langs} | {f'{origin}/{lang}/{p}/' for lang in langs for p in ('editorial-policy', 'privacy', 'terms', 'contact', 'contributors')}
    common_urls |= {f'{origin}/{lang}/{CAL["path"]}/' for lang in cal_pages} | {f'{origin}/{lang}/{ENTRY["path"]}/' for lang in entry_pages}
    common_urls |= {f'{origin}/{lang}/{path}/' for lang, path in theme_pages} | {f'{origin}/{lang}/{ASIA}/' for lang in asia_hubs}
    for url in common_urls if PUBLIC_COUNTRIES else ():   # before launch nothing is indexable (no public country)
        if url not in indexable: err(f'{url}: common page not indexable')
    if cal_pages and not (DIST / 'data' / f'{CAL["path"]}-{CAL["year"]}.csv').exists(): err('calendar CSV missing')
    for country in HIDDEN_COUNTRIES:
        for lang in LANGS:
            url = f'{origin}/{lang}/{country}/'
            if url not in robots_by_url: err(f'{lang}/{country}: hidden country page missing')
            elif 'noindex' not in robots_by_url[url]: err(f'{lang}/{country}: hidden country page not noindex')
    for country in PUBLIC_COUNTRIES:
        for lang in LANGS:
            url = f'{origin}/{lang}/{country}/'
            if url not in indexable: err(f'{lang}/{country}: visible country page not indexable')
    for path in retired_urls:
        target = DIST / path.strip('/')
        if target.is_file() or (target / 'index.html').exists(): err(f'{path}: retired URL still generated')
    for s in published:
        country, slug = s.split('/')
        url = f'{origin}/en/{country}/{slug}/'
        if country in HIDDEN_COUNTRIES:
            if url not in robots_by_url: err(f'{s}: hidden article page missing')
            elif url in indexable: err(f'{s}: hidden article is indexable')
        elif url not in indexable: err(f'{s}: article not indexable')
    for lang, rows in live.items():
        for s in rows:
            country, _ = s.split('/')
            url = f'{origin}/{lang}/{s}/'
            if country in HIDDEN_COUNTRIES:
                if url not in robots_by_url: err(f'{lang}/{s}: hidden translation page missing')
                elif url in indexable: err(f'{lang}/{s}: hidden translation is indexable')
            elif url not in indexable: err(f'{lang}/{s}: translation not indexable')
    # Firebase applies redirects before static files: a redirect that matches a generated page hides it
    # (2 Nov 2026: a new redirect replaced a live guide for about 1.5 hours).
    hosting = json.loads((ROOT / 'site' / 'firebase.json').read_text())['hosting']
    rules = [(r, re.compile(r['regex'])) for r in hosting.get('redirects', []) if 'regex' in r]
    for r in hosting.get('redirects', []):
        if 'regex' not in r: err(f'firebase.json: redirect {r.get("source")} has no regex (validate.py checks regex redirects only)')
    page_paths = ['/' + str(pg.parent.relative_to(DIST)).replace('.', '') + '/' for pg in pages]
    for rule, rx in rules:
        hit = next((pp.replace('//', '/') for pp in page_paths if rx.search(pp.replace('//', '/')) or rx.search(pp.replace('//', '/').rstrip('/'))), None)
        if hit: err(f'firebase.json: redirect {rule["regex"]} -> {rule["destination"]} matches the generated page {hit}')
    alt_urls = {u for v in alternates.values() for u in v.values()} if fallback else set()
    for lang, rows in fallback.items():
        for s in rows:
            url = f'{origin}/{lang}/{s}/'
            if url not in robots_by_url: err(f'{lang}/{s}: English-fallback page missing')
            elif url in indexable or url in sitemap: err(f'{lang}/{s}: English-fallback page is indexable or in the sitemap')
            elif url in alt_urls: err(f'{lang}/{s}: English-fallback page is an hreflang alternate')
    return len(pages), len(indexable)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--origin', default='https://menavela.com')
    ap.add_argument('--changed', help='file listing the paths a PR changed (repo-relative, one per line): the slow '
                    'per-overlay translation checks then run only for the guides whose English or overlay changed. '
                    'Any change outside content/ checks everything. The deploy always checks everything.')
    args = ap.parse_args()
    origin = args.origin.rstrip('/')
    only = changed_guides(Path(args.changed).read_text().split()) if args.changed else None
    if only is not None:
        print(f'note  PR mode: full translation checks for {len(only)} changed guide(s); all other checks run on the whole site')
    retired_urls = check_retired_archive()
    published = check_articles()
    load_check_cache()
    live, fallback = check_translations(published, only)
    save_check_cache(partial=only is not None)
    check_links(published, live, fallback)
    check_areamaps(published)
    check_itinerary_stops(published)
    cal_langs, entry_langs = check_calendar(published)
    check_site_translations()
    check_costs(published, live)
    n, idx = check_dist(origin, published, live, retired_urls, cal_langs, entry_langs, fallback)
    for message in warnings[:100]:
        print(f'warn  {message}')
    if warnings:
        print(f'{len(warnings)} translation warnings' + (' (first 100 shown)' if len(warnings) > 100 else ''))
    if errors:
        print('\n'.join(f'ERROR {m}' for m in errors[:200])); print(f'{len(errors)} errors'); sys.exit(1)
    print(f'MenaVela validated: {n} pages, {idx} indexable, {len(published)} published articles; translations: ' + (', '.join(f'{l} {len(v)}' for l, v in sorted(live.items())) or 'none') + '.')
    if fallback:
        print(f'note  {sum(len(v) for v in fallback.values())} translated URLs serve the English text (noindex) until re-translated: '
              + ', '.join(f'{l} {len(v)}' for l, v in sorted(fallback.items())))
