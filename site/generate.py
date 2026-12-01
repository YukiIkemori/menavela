"""MenaVela static site generator.

Builds the 15-language fronts, every *published* article, the editorial policy page,
sitemap.xml and robots.txt into site/dist (wiped on every run).

Only pages registered as indexable get `index,follow`, hreflang alternates and a sitemap
entry. Everything else is generated with `noindex,follow`.
"""
import argparse, copy, hashlib, html, json, os, re, shutil, sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlencode, urlparse

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
sys.path.insert(0, str(ROOT / 'tools'))
from inline_links import LINK_RE, is_body_path, is_valid_target, strip_valid_links, targets, walk_strings  # noqa: E402
from theme_data import cost_row, theme_match
from translation_numbers import style as num_style  # noqa: E402
from itinerary_stops import itinerary_stop_targets  # noqa: E402
import routemap  # noqa: E402
import areamap  # noqa: E402
OUT = SITE / 'dist'
CONTENT = ROOT / 'content'
LANGS = json.loads((SITE / 'content.json').read_text())
# Content hash in the CSS/JS URLs: browsers cache assets for an hour, so a new page must not
# be paired with yesterday's stylesheet (new boxes rendered without their rules).
def asset_url(name):
    return f'/assets/{name}?v=' + hashlib.sha256((SITE / 'assets' / name).read_bytes()).hexdigest()[:10]
CSS_URL, JS_URL = asset_url('style.css'), asset_url('site.js')
# Self-hosted fonts (assets/fonts/, declared in style.css): preload the latin files so text does not wait for the CSS to name them.
FONT_PRELOAD = ''.join(f'<link rel="preload" href="/assets/fonts/{f}-latin.woff2" as="font" type="font/woff2" crossorigin>' for f in ('dm-sans', 'playfair-display'))
# Polish, Czech, Hungarian and Romanian need the latin-ext files on every page (ł, ř, ő, ș ...): preload those too, or some
# letters switch typeface mid-render (2026-11-12 SEO audit I-1).
EXT_LANGS = ('pl', 'cs', 'hu', 'ro')
FONT_PRELOAD_EXT = FONT_PRELOAD + ''.join(f'<link rel="preload" href="/assets/fonts/{f}-latin-ext.woff2" as="font" type="font/woff2" crossorigin>' for f in ('dm-sans', 'playfair-display'))
UI = json.loads((SITE / 'ui.json').read_text())
# Every travel-note contributor in one file: the contributors page, the note boxes, the founder box and Person JSON-LD.
CONTRIB = json.loads((SITE / 'contributors.json').read_text())
PEOPLE = {p['id']: p for p in CONTRIB['people']}
FOUNDER = next(p for p in CONTRIB['people'] if p.get('founder'))


def note_author(x):
    # Who wrote an experience note (experience.by; the founder by default).
    return PEOPLE[x.get('by', FOUNDER['id'])]


def note_photo_credit(x, lang):
    # "Photo: <name>" for a note's own photo: photo.by when someone else took it, else the note's author.
    # ui.json's notePhoto carries the founder's name as the template, in each language's wording.
    who = PEOPLE[x['photo']['by']] if x['photo'].get('by') else note_author(x)
    return UI[lang]['notePhoto'].replace(FOUNDER['name'], who['name'])
# Region-wide festival calendar: one page per language whose copy and event names are complete (calendar_page).
CAL = json.loads((SITE / 'calendar.json').read_text())
# Entry rules at a glance for UK and EU passports, one row per country from its entry guide (entry_page).
ENTRY = json.loads((SITE / 'entry-table.json').read_text())
AMERICAS = json.loads((SITE / 'entry-americas.json').read_text())
STAY_BOXES = json.loads((SITE / 'stay-boxes.json').read_text())
TWELVEGO = json.loads((SITE / 'twelvego.json').read_text())   # 12Go route buttons after the section that describes the journey
KLOOK = json.loads((SITE / 'klook.json').read_text())   # Klook ticket buttons after the section that names the ticket   # generated Stay22 boxes on festival, event and arrival guides
THEMES = json.loads((SITE / 'themes.json').read_text())   # cross-country theme hubs linked from the home page
# Budget comparison table, itinerary trip-length filter and practical-guide fact labels (external review 2026-10-29).
COMPARE = json.loads((SITE / 'compare.json').read_text())
CONTACT = json.loads((SITE / 'contact.json').read_text())
PRIVACY = json.loads((SITE / 'privacy.json').read_text())
CLARITY = json.loads((SITE / 'clarity.json').read_text())
PARTNERS = json.loads((SITE / 'partners.json').read_text())   # account IDs (empty = not set yet; see the file's note)
CLARITY_PROJECT = PARTNERS['clarityProject']
ALERTS = json.loads((SITE / 'alerts.json').read_text())['alerts']   # service alerts above the short answer
OFFICIAL = json.loads((SITE / 'official-sources.json').read_text())   # official-source box on entry, health and safety guides
TERMS = json.loads((SITE / 'terms.json').read_text())   # terms of use page
# Reader layer per site language (review item 6, 2026-11-02): passports, departure airport, home currency, own foreign
# ministry and the strings for the generated reader lines (official box, entry 'yours' line, budget line).
READERS = json.loads((SITE / 'readers.json').read_text())
# Calendar rows that also get schema.org Event JSON-LD (attendable events at a named place; see the file's note).
EVENT_ROWS = json.loads((SITE / 'event-markup.json').read_text())['rows']
# ISO 3166-1 alpha-2 code per country slug, for PostalAddress.addressCountry in structured data.
COUNTRY_ISO = {'uae': 'AE', 'oman': 'OM', 'jordan': 'JO', 'egypt': 'EG', 'morocco': 'MA', 'turkey': 'TR',
               'saudi-arabia': 'SA', 'qatar': 'QA', 'bahrain': 'BH'}
ORIGIN = 'https://menavela.com'
SLUGS = ['uae', 'oman', 'jordan', 'egypt', 'morocco', 'turkey', 'saudi-arabia', 'qatar', 'bahrain']
CITIES = [['Dubai', 'Abu Dhabi', 'Sharjah'], ['Muscat', 'Nizwa', 'Wahiba Sands'], ['Petra', 'Amman', 'Wadi Rum'], ['Cairo', 'Luxor', 'Aswan'], ['Marrakesh', 'Fes', 'Chefchaouen'], ['Istanbul', 'Cappadocia', 'Antalya'],
          ['Riyadh', 'AlUla', 'Jeddah'], ['Doha', 'Al Zubarah', 'Khor Al Adaid'], ['Manama', 'Muharraq', 'Qal’at al-Bahrain']]
COLORS = ['#b8484f', '#2f6f8f', '#a65f38', '#8c6f1f', '#547c64', '#985582', '#3b796f', '#844969', '#ae6548']
POLICY = json.loads((SITE / 'country-policy.json').read_text())
COUNTRY_STATES = POLICY.get('countries', {})
if set(COUNTRY_STATES) != set(SLUGS):
    raise ValueError(f'Country policy must list every country exactly once: {sorted(COUNTRY_STATES)}')
if set(COUNTRY_STATES.values()).difference({'public', 'hidden', 'retired'}):
    raise ValueError(f'Unknown country states: {sorted(set(COUNTRY_STATES.values()))}')
PUBLIC_SLUGS = [slug for slug in SLUGS if COUNTRY_STATES[slug] == 'public']
HIDDEN_SLUGS = [slug for slug in SLUGS if COUNTRY_STATES[slug] == 'hidden']
RETIRED_SLUGS = [slug for slug in SLUGS if COUNTRY_STATES[slug] == 'retired']
PAGE_SLUGS = [slug for slug in SLUGS if COUNTRY_STATES[slug] != 'retired']
# Home cards and country lists (Yuki, 2026-10-31): grouped by region in the order of country-policy.json homeRegions.
# SLUGS stays the creation order because COLORS and CITIES follow it. A public country missing from homeRegions goes last.
HOME_REGIONS = POLICY.get('homeRegions', [])
REGION_OF = {s: r for r in HOME_REGIONS for s in r['countries']}
DISPLAY_SLUGS = [s for r in HOME_REGIONS for s in r['countries'] if s in PUBLIC_SLUGS] + [s for s in PUBLIC_SLUGS if s not in REGION_OF]
# Region-wide pages (inherited from AsiaVela's /asia/, monthly "where to go in the Middle East" guides): content/<REGION>/
# has the shape of a country folder and its guides render at /<lang>/<REGION>/<slug>/ with a hub at /<lang>/<REGION>/.
# It is not a country: no country card, no place in SLUGS, the country counts, the nav country list or the calendar.
# country-policy.json regionPages.slug is the folder and URL segment, regionPages.monthPrefix the month-guide slug prefix,
# regionPages.name
# is the breadcrumb name per language.
REGION = POLICY.get('regionPages', {}).get('slug', 'middle-east')
REGION_NAME = POLICY.get('regionPages', {}).get('name', {})
MONTH_PREFIX = POLICY.get('regionPages', {}).get('monthPrefix', 'where-to-go-in-the-middle-east-')


def place_name(lang, slug):
    """A country's name in `lang`, or the Region-wide section's."""
    if slug == REGION:
        return REGION_NAME.get(lang) or REGION_NAME.get('en', 'Middle East')
    return LANGS[lang]['countries'][SLUGS.index(slug)]


def n_countries(n):
    """English count for code-built copy (llms.txt, root intro): a first launch may have one public country."""
    return f'{n} country' if n == 1 else f'{n} countries'


def fill_counts(data, counts):
    """Put the live counts into the {countries}/{events}/{others} slots of a data page's copy, so they follow the public countries."""
    for lang, copy in data['langs'].items():
        # Romanian puts "de" between a number of 20 or more (ending 00 or 20-99) and its noun: "21 de țări".
        c = {k: f'{n} de' if lang == 'ro' and (n % 100 == 0 or n % 100 >= 20) else n for k, n in counts.items()}
        for k, v in copy.items():
            if isinstance(v, str):
                copy[k] = v.format(**c)


fill_counts(ENTRY, {'countries': sum(r['country'] in PUBLIC_SLUGS for r in ENTRY['rows'])})
_cal_rows = [r for r in CAL['rows'] if r['country'] in PUBLIC_SLUGS]
fill_counts(CAL, {'countries': len({r['country'] for r in _cal_rows}), 'events': len(_cal_rows), 'others': len(_cal_rows) - 3})   # frontText names three events
RETIRED_ARCHIVE = ROOT / POLICY.get('retiredArchive', '')
if RETIRED_SLUGS:
    _archive_manifest = RETIRED_ARCHIVE / 'manifest.json'
    if not _archive_manifest.exists():
        raise ValueError(f'Retired-country archive is missing: {RETIRED_ARCHIVE}')
    if set(json.loads(_archive_manifest.read_text()).get('countries', {})) != set(RETIRED_SLUGS):
        raise ValueError('Retired-country archive does not match country policy')
HOME_HERO = POLICY.get('homeHero')
HERO_CARD_GUIDE = POLICY.get('homeHeroCardGuide')   # the hero country's tile on the home page uses this guide's photo
if PUBLIC_SLUGS and HOME_HERO not in PUBLIC_SLUGS:
    raise ValueError(f'Home hero must be a visible country: {HOME_HERO!r}')
IMAGES = json.loads((SITE / 'image-licenses.json').read_text())
PHOTO_COPY = json.loads((SITE / 'photo-copy.json').read_text())
if PUBLIC_SLUGS and HOME_HERO not in IMAGES:
    raise ValueError(f'Home hero has no licensed image: {HOME_HERO!r}')
RESIZED = {'en': 'Resized; displayed crops.', 'de': 'Verkleinert; beschnitten dargestellt.', 'fr': 'Images redimensionnées et recadrées à l’affichage.', 'it': 'Immagini ridimensionate e ritagliate nella visualizzazione.', 'es': 'Imágenes redimensionadas y recortadas al mostrarse.', 'sv': 'Storleken ändrad; beskurna vid visning.', 'nl': 'Verkleind; bij weergave bijgesneden.', 'da': 'Størrelsen ændret; beskåret ved visning.', 'no': 'Størrelsen endret; beskåret ved visning.', 'fi': 'Kokoa muutettu; rajattu näytettäessä.', 'pl': 'Zmieniono rozmiar; kadrowane podczas wyświetlania.', 'pt': 'Imagens redimensionadas e recortadas na apresentação.', 'cs': 'Změna velikosti; oříznutí při zobrazení.', 'hu': 'Átméretezve; megjelenítéskor körbevágva.', 'ro': 'Imagini redimensionate și decupate la afișare.'}
LANGTAG = {'no': 'nb', 'pt': 'pt-PT'}
# Sister sites (footer block). The last field lists the languages that are live (indexed) there; update it when LatamVela
# publishes a translated language (latamvela site/country-policy.json liveLanguages).
SISTER_SITES = (('asiavela', 'asiavela.com', 'Asia', set(LANGS)), ('menavela', 'menavela.com', 'Mena', set(LANGS)),
                ('latamvela', 'latamvela.com', 'Latam', set(LANGS)))
# hreflang: plain "pt" so Brazilian and other Portuguese searchers match too (2026-11-11 SEO audit); html lang stays pt-PT.
HREFLANG = {**LANGTAG, 'pt': 'pt'}
MONTHS = {
    'en': 'January February March April May June July August September October November December',
    'de': 'Januar Februar März April Mai Juni Juli August September Oktober November Dezember',
    'fr': 'janvier février mars avril mai juin juillet août septembre octobre novembre décembre',
    'it': 'gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre',
    'es': 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre',
    'sv': 'januari februari mars april maj juni juli augusti september oktober november december',
    'nl': 'januari februari maart april mei juni juli augustus september oktober november december',
    'da': 'januar februar marts april maj juni juli august september oktober november december',
    'no': 'januar februar mars april mai juni juli august september oktober november desember',
    'fi': 'tammikuuta helmikuuta maaliskuuta huhtikuuta toukokuuta kesäkuuta heinäkuuta elokuuta syyskuuta lokakuuta marraskuuta joulukuuta',
    'pl': 'stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia',
    'pt': 'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro',
    'cs': 'ledna února března dubna května června července srpna září října listopadu prosince',
    'hu': 'január február március április május június július augusztus szeptember október november december',
    'ro': 'ianuarie februarie martie aprilie mai iunie iulie august septembrie octombrie noiembrie decembrie',
}
# Month names standing alone (headings, "July–August"): Finnish, Polish and Czech MONTHS above are genitive forms.
MONTHS_NOM = {'fi': 'tammikuu helmikuu maaliskuu huhtikuu toukokuu kesäkuu heinäkuu elokuu syyskuu lokakuu marraskuu joulukuu',
              'pl': 'styczeń luty marzec kwiecień maj czerwiec lipiec sierpień wrzesień październik listopad grudzień',
              'cs': 'leden únor březen duben květen červen červenec srpen září říjen listopad prosinec'}
DATEFMT = {'en': '{d} {m} {y}', 'de': '{d}. {m} {y}', 'fr': '{d1} {m} {y}', 'it': '{d} {m} {y}', 'es': '{d} de {m} de {y}', 'sv': '{d} {m} {y}',
           'nl': '{d} {m} {y}', 'da': '{d}. {m} {y}', 'no': '{d}. {m} {y}', 'fi': '{d}. {m} {y}', 'pl': '{d} {m} {y}', 'pt': '{d} de {m} de {y}',
           'cs': '{d}. {m} {y}', 'hu': '{y}. {m} {d}.', 'ro': '{d} {m} {y}'}
# Text fields a translation overlay replaces wholesale; list items below are merged by position.
TR_FIELDS = ('name', 'province', 'title', 'description', 'keywords', 'searchIntent', 'intro', 'answer', 'duration', 'base', 'season', 'sections', 'faqs', 'cta', 'stayText')
TR_ITEMS = {'food': ('name', 'description', 'whereToLook', 'mealPlan', 'caution'), 'hotelBases': ('name', 'note'),
            'offers': ('title', 'location', 'fit'), 'sources': ('label', 'supports')}
STAY22_AID = PARTNERS['stay22Aid']
# No Stay22 page script (letmeallez.js): it stored visitor IDs before consent and turned place names into
# unlabelled Sparklinks (2026-10-24 audit, Yuki chose removal). The labelled allez links carry aid= on their own.
VIATOR = PARTNERS['viator']
TWELVEGO_ID = PARTNERS['twelveGoId']   # 12Go affiliate ID: the z parameter
TWELVEGO_PLACES = {"Cairo": "cairo", "Luxor": "luxor", "Aswan": "aswan", "Alexandria": "alexandria", "Hurghada": "hurghada", "Casablanca": "casablanca", "Marrakech": "marrakesh", "Fes": "fes", "Chefchaouen": "chefchaouen", "Amman": "amman", "Petra": "petra", "Aqaba": "aqaba", "Wadi Rum": "wadi-rum", "Dubai": "dubai", "Abu Dhabi": "abu-dhabi", "Rabat": "rabat", "Tangier": "tangier", "Essaouira": "essaouira", "Ouarzazate": "ouarzazate", "Istanbul": "istanbul", "Çanakkale": "canakkale", "Pamukkale": "pamukkale", "Fethiye": "fethiye"}   # English place -> 12Go route slug (add only places 12Go really serves; site/twelvego.json)
KLOOK_AID = PARTNERS['klookAid']   # Klook affiliate ID
GYG_PARTNER = PARTNERS['getYourGuidePartnerId']   # GetYourGuide affiliate partner ID
GA_ID = PARTNERS['ga4MeasurementId']   # Google Analytics 4 (empty: no GA tag)
CONSENT_KEY = 'av-consent'   # localStorage: "granted" or "denied"; read by assets/site.js too
# Basic consent mode: gtag.js is not requested at all until the visitor accepts in the banner (assets/site.js calls
# avLoadGA), so nothing reaches Google before a choice (2026-10-24 audit; it used to send cookieless pings).
GA_SNIPPET = (f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
              f"window.avGAID='{GA_ID}';window.avLoadGA=function(){{window['ga-disable-{GA_ID}']=false;if(window.avGA)return;window.avGA=1;"
              f"gtag('consent','default',{{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'granted'}});"
              f"gtag('js',new Date());gtag('config','{GA_ID}');var g=document.createElement('script');g.async=1;"
              f"g.src='https://www.googletagmanager.com/gtag/js?id={GA_ID}';document.head.appendChild(g);}};"
              f"try{{if(localStorage.getItem('{CONSENT_KEY}')==='granted')avLoadGA()}}catch(err){{}}</script>") if GA_ID else ''
e = html.escape
PAGES = {}        # path -> html
INDEXABLE = {}    # path -> lastmod


# ---------------------------------------------------------------- data

def fmt_date(lang, iso):
    d = date.fromisoformat(iso)
    return DATEFMT[lang].format(d=d.day, d1='1er' if d.day == 1 else d.day, m=MONTHS[lang].split()[d.month - 1], y=d.year)


def month_name(lang, m):
    return (MONTHS_NOM.get(lang) or MONTHS[lang]).split()[m - 1]


def fmt_day_month(lang, d, d2=None):
    """'4 February' without the year; with d2 in the same month, the compact range '4–11 February'."""
    f = DATEFMT[lang].replace(' de {y}', '').replace(' {y}', '').replace('{y}. ', '')
    m = MONTHS[lang].split()[d.month - 1]
    if d2 is None:
        return f.format(d=d.day, d1='1er' if d.day == 1 else d.day, m=m)
    first = '1er' if lang == 'fr' and d.day == 1 else d.day
    span = f'{first}.–{d2.day}.' if '{d}.' in f and lang != 'hu' else f'{first}–{d2.day}'
    return f.replace('{d}.' if '{d}.' in f and lang != 'hu' else ('{d1}' if '{d1}' in f else '{d}'), span).format(m=m)


def merge(en, tr, lang):
    """English article + translation overlay. Facts (URLs, coordinates, photos, addresses) always come from English."""
    a = copy.deepcopy(en)
    for k in TR_FIELDS:
        if k in tr:
            a[k] = tr[k]
    for k, fields in TR_ITEMS.items():
        if tr.get(k):
            if len(tr[k]) != len(en.get(k, [])):
                raise ValueError(f'{lang}/{en["slug"]}: {k} has {len(tr[k])} items, English has {len(en.get(k, []))}')
            for item, t in zip(a[k], tr[k]):
                item.update({f: t[f] for f in fields if t.get(f)})
                if 'caution' in fields and item.get('caution') and not t.get('caution'):
                    raise ValueError(f'{lang}/{en["slug"]}: untranslated caution')
    for i, base in enumerate(tr.get('hotelBases') or []):
        hotels = base.get('hotels') or []
        if not hotels:
            continue
        en_hotels = a['hotelBases'][i].get('hotels', [])
        if len(hotels) != len(en_hotels):
            raise ValueError(f'{lang}/{en["slug"]}: hotelBases[{i}].hotels has {len(hotels)} items, English has {len(en_hotels)}')
        for item, t in zip(en_hotels, hotels):
            item.update({f: t[f] for f in ('note', 'rate') if t.get(f)})
    for f in ('name', 'onward'):
        if tr.get('airport', {}).get(f):
            a['airport'][f] = tr['airport'][f]
    if en.get('airport', {}).get('alternative'):
        alternative = tr.get('airport', {}).get('alternative') or {}
        for f in ('name', 'note'):
            if alternative.get(f):
                a['airport']['alternative'][f] = alternative[f]
    if en.get('experience') and tr.get('experience'):
        a['experience'].update({k: tr['experience'][k] for k in ('text', 'alt') if tr['experience'].get(k)})
    if en.get('pick') and tr.get('pick'):   # the "MenaVela pick" box: title, paragraphs and photo alts are translated
        tp = tr['pick']
        if tp.get('title'):
            a['pick']['title'] = tp['title']
        if tp.get('paragraphs'):
            if len(tp['paragraphs']) != len(en['pick']['paragraphs']):
                raise ValueError(f'{lang}/{en["slug"]}: pick.paragraphs has {len(tp["paragraphs"])} items, English has {len(en["pick"]["paragraphs"])}')
            a['pick']['paragraphs'] = tp['paragraphs']
        for ph, t in zip(a['pick']['photos'], tp.get('photos') or []):
            if t.get('alt'):
                ph['alt'] = t['alt']
    a['photoText'] = tr.get('photos', {})
    a['lang'] = lang
    return a


def shown_modified(a):
    """The update date readers, JSON-LD and the sitemap see: never before the publish date (2026-11-12 SEO audit D-1).
    A guide last edited on the 8th and published on the 9th reads as updated on the 9th. The stored modifiedAt
    is left as it is (translations pair on it); dates are plain calendar dates, so no UTC/JST shift is involved."""
    return max(a['modifiedAt'], a.get('publishedAt') or a['modifiedAt'])


def tr_ready(en, tr):
    r = tr.get('review', {})
    return r.get('status') == 'published' and tr.get('sourceModifiedAt') == en['modifiedAt']


def load_country(slug):
    folder = CONTENT / slug
    if not (folder / 'registry.json').exists():
        return None
    meta = json.loads((folder / 'country.json').read_text()) if (folder / 'country.json').exists() else {}
    photos = json.loads((folder / 'photos.json').read_text()) if (folder / 'photos.json').exists() else {}
    routes = json.loads((folder / 'routes.json').read_text()) if (folder / 'routes.json').exists() else {}
    routemaps = {f.stem: json.loads(f.read_text()) for f in sorted((folder / 'routemaps').glob('*.json'))}
    articles, guide_names = [], {}
    for row in json.loads((folder / 'registry.json').read_text()):
        guide_names[row['slug']] = row['name']
        f = folder / 'en' / f"{row['slug']}.json"
        if not f.exists():   # planned but not yet drafted
            continue
        a = json.loads(f.read_text())
        guide_names[row['slug']] = a['name']
        if a.get('review', {}).get('status') == 'published':
            articles.append(a)
    by_lang = {'en': {a['slug']: a for a in articles}}
    metas = {'en': meta}
    fallback = {}   # lang -> slug -> English article served at the translated URL (noindex), see below
    for lang in LANGS:
        if lang == 'en' or not (folder / lang).is_dir() or lang not in UI:
            continue
        rows, stale = {}, {}
        for a in articles:
            f = folder / lang / f"{a['slug']}.json"
            if f.exists():
                tr = json.loads(f.read_text())
                if tr_ready(a, tr):
                    rows[a['slug']] = merge(a, tr, lang)
                # Keep every existing translation URL for a hidden country, but do not
                # merge an overlay from an older English structure.  Hidden pages are
                # noindex, and serving the current English article is safer than pairing
                # stale translated list items with different facts or sources.
                elif slug in HIDDEN_SLUGS:
                    rows[a['slug']] = merge(a, {}, lang)
                # A public guide whose English changed after it was translated keeps its URL in this
                # language with the current English text, noindex, out of hreflang, listings and search,
                # until the translation is updated. An English-only fix (a safety one, too) can then
                # deploy without first re-translating 14 languages, and the old URL does not turn 404.
                elif tr.get('review', {}).get('status') == 'published':
                    stale[a['slug']] = dict(merge(a, {}, lang), enFallback=True)
        cm = folder / lang / 'country.json'
        if rows and cm.exists():
            m = copy.deepcopy(meta); t = json.loads(cm.read_text())
            m.update({k: t[k] for k in ('title', 'description', 'heading', 'intro', 'sections', 'label') if k in t})
            for r, tr_r in zip(m.get('regions', []), t.get('regions', [])):
                r.update({k: tr_r[k] for k in ('name', 'intro')})
            by_lang[lang] = rows; metas[lang] = m
            if stale:
                fallback[lang] = stale
    return {'slug': slug, 'meta': meta, 'metas': metas, 'photos': photos, 'routes': routes, 'routemaps': routemaps, 'articles': articles,
            'bySlug': by_lang['en'], 'byLang': by_lang, 'fallback': fallback, 'guideNames': guide_names}


def photo_text(data, pid, a):
    p = data['photos'][pid]
    return {**p, **a.get('photoText', {}).get(pid, {})}


def photo_changes(changes, lang):
    """Localize only the shared modification note; retain other provenance verbatim."""
    return PHOTO_COPY[lang]['changes'] if changes == PHOTO_COPY['en']['changes'] else changes


def photo_src(country, pid, width=None):
    base = f"/assets/photos/{country}/{pid}"
    return f"{base}-{width}.webp" if width else f"{base}.webp"


def image_object(country, p):
    """A guide photo as schema.org ImageObject with its credit and licence from the photo ledger (Google Images image
    metadata: creator, credit line, licence and the source page where the licence can be read)."""
    src = ORIGIN + photo_src(country, p['id'])
    out = {'@type': 'ImageObject', 'url': src, 'contentUrl': src, 'width': p['width'], 'height': p['height']}
    if p.get('caption') or p.get('alt'):
        out['caption'] = p.get('caption') or p['alt']
    if p.get('author'):
        out['creator'] = {'@type': 'Person', 'name': p['author'], **({'url': p['authorUrl']} if p.get('authorUrl') else {})}
        out['creditText'] = f"{p['author']} / {p['license']}" if p.get('license') else p['author']
        out['copyrightNotice'] = p['author']
    if p.get('licenseUrl'):
        out['license'] = p['licenseUrl']
    if p.get('source'):
        out['acquireLicensePage'] = p['source']
    return out


def photo_srcset(country, p):
    """480 px card copy (where one exists), the 800 px copy, then the original (at most 1200 px wide since 2026-11-11).
    A -1200 copy is listed only if one exists; originals were cut from 1600 to 1200 px, so the old hero copies were removed."""
    mid = [f'{photo_src(country, p["id"], 1200)} 1200w'] if (SITE / photo_src(country, p['id'], 1200).lstrip('/')).exists() else []
    # The 480 px card thumbnail too, where one exists, for narrow phones (2026-11-11 audit, Lighthouse "properly size images").
    small = [f'{photo_src(country, p["id"], 480)} 480w'] if (SITE / photo_src(country, p['id'], 480).lstrip('/')).exists() else []
    return ', '.join(small + [f'{photo_src(country, p["id"], 800)} 800w'] + mid + [f'{photo_src(country, p["id"])} {p["width"]}w'])


# Card and link-preview photos use only CC 4.0, CC0 or public-domain images (2026-11-02 review, item 7):
# a breach of an older CC licence ends it at once, while 4.0 gives 30 days to fix the credit.
MODERN_LICENCE = re.compile(r'^(CC0|Public domain|CC BY(-SA)? 4\.0)$')


def card_photo(data, a):
    """The first photo of a guide under a modern licence, with its translated text; None when it has none."""
    pid = next((p for p in a.get('photos', []) if MODERN_LICENCE.match(data['photos'][p]['license'])), None)
    return photo_text(data, pid, a) if pid else None


# Photos shown on guide cards while a page is built: (guide name, photo dict, country). shell() credits them in the footer.
CARD_CREDITS = []


def card_credits(lang, body):
    """'Photos: <guide>: <author> · <licence> / ...' for every card photo on the page."""
    seen = {}
    for name, p, country in CARD_CREDITS:
        src = p['file'] if 'file' in p else photo_src(country, p['id'], 800)
        if (src.rsplit('.', 1)[0].split('/')[-1] in body) and src not in seen:
            seen[src] = (f'{e(name)}{colon(lang)} <a href="{e(p.get("authorUrl") or p["source"])}" rel="license">{e(p["author"])}</a> · '
                         f'<a href="{e(p.get("licenseUrl") or p.get("license_url"))}" rel="license">{e(p["license"])}</a>')
    CARD_CREDITS.clear()
    return f'<p class="credits card-credits">{e(UI[lang]["credits"])}{colon(lang)} ' + ' / '.join(seen.values()) + f'. {e(RESIZED[lang])}</p>' if seen else ''


def ai_bar(lang, key, alternates):
    """Quiet AI note in the footer of every page (Yuki 11/3: not in the first view); a translated page also says it was translated by AI and links the English page."""
    if lang not in UI_LANGS or not UI[lang].get('aiNotice'):
        return ''
    u = UI[lang]
    tr = ''
    if lang != 'en':
        en = f' <a href="/en/{key}" lang="en" hreflang="en">{e(u["englishVersion"])}</a> ·' if key is not None and 'en' in (alternates or ()) else ''
        tr = f' {e(u["aiTranslated"])}{en}'
    return (f'<p class="footer-ai" data-pagefind-ignore>{e(u["aiNotice"])}{tr} '
            f'<a href="/{lang}/editorial-policy/">{e(u["editorial"])}</a></p>')


# ---------------------------------------------------------------- links

# Viator locale path per site language (e.g. 'de': 'de-DE'), filled in only once the URL form is confirmed
# from a link generated in the Viator partner tool; a language not listed keeps the English product page.
VIATOR_LOCALES = {}


def viator_url(url, lang, country, article, offer_id, placement):
    if not url.startswith('https://www.viator.com/'):
        raise ValueError(f'Unexpected Viator URL: {url}')
    campaign = '-'.join([lang, country, article, offer_id, placement])
    base = url.split('?')[0]
    if VIATOR_LOCALES.get(lang):
        base = base.replace('https://www.viator.com/', f'https://www.viator.com/{VIATOR_LOCALES[lang]}/', 1)
    return base + '?' + urlencode({**VIATOR, 'campaign': campaign})


def viator_city(url):
    """The place segment of a Viator product URL (/tours/Chiang-Mai/... -> 'Chiang Mai'), without the
    'SAR', 'Prefecture', 'Island' and 'machi' suffixes, for a GetYourGuide/Klook search; '' if none."""
    m = re.search(r'viator\.com/(?:[a-z]{2}(?:-[A-Z]{2})?/)?tours/([^/]+)/', url or '')
    if not m:
        return ''
    place = re.sub(r'-(SAR|Prefecture|Island|machi)$', '', m.group(1))
    return place.replace('-', ' ')


def gyg_url(query, lang, country, article, index, placement='contextual'):
    """A GetYourGuide search for `query` (English place name), with the partner ID and a campaign like the Stay22 one."""
    cmp = f"{lang}_{country.replace('-', '_')}_{article.replace('-', '_')}_gyg_{index}_{placement}"
    return 'https://www.getyourguide.com/s/?' + urlencode({'q': query, 'partner_id': GYG_PARTNER, 'utm_medium': 'online_publisher', 'cmp': cmp})


PARTNER_LOCALES = ('de', 'fr', 'es', 'it')   # languages 12Go and Klook serve under /<lang>/; the rest open in English


def twelvego_url(origin, destination, lang='en'):
    """A 12Go route page (/<lang>/travel/<from>/<to>) with the affiliate ID; 12Go lists buses, trains and ferries for it."""
    loc = lang if lang in PARTNER_LOCALES else 'en'
    return f'https://12go.asia/{loc}/travel/{TWELVEGO_PLACES[origin]}/{TWELVEGO_PLACES[destination]}?' + urlencode({'z': TWELVEGO_ID})


def search_alias(lang, a):
    """Stay guides also answer "hotel" searches: Pagefind indexes this attribute (hidden from readers, no extra text)."""
    if not a['slug'].startswith('where-to-stay'):
        return ''
    return f' data-pagefind-index-attrs="data-search-alias" data-search-alias="{e(UI[lang]["hotelButton"] + " " + a["name"])}"'


def klook_url(query, lang='en'):
    """A Klook search with the affiliate ID; Klook picks the reader's language and currency."""
    loc = f'{lang}/' if lang in PARTNER_LOCALES else ''
    return f'https://www.klook.com/{loc}search/result/?' + urlencode({'query': query, 'aid': KLOOK_AID})


def stay22_url(lang, country, article, category, address, index=0, iata=None, hotelname=None, link=None,
               checkin=None, checkout=None, placement='contextual'):
    """A Stay22 Allez deep link (https://dev.stay22.com/docs/allez/parameters). A named hotel adds `hotelname`
    (fuzzy match, kept together with its street `address`) and, when known, `link` (the hotel's own booking-site
    page); event stays with known dates pass `checkin`/`checkout` (YYYY-MM-DD). Without dates the reader picks
    them on Stay22; itinerary buttons get dates from site.js on click (data-nights)."""
    params = {'aid': STAY22_AID, 'address': address}
    if hotelname:
        params['hotelname'] = hotelname
    if link:
        params['link'] = link
    for key, value in (('checkin', checkin), ('checkout', checkout)):
        if value:
            date.fromisoformat(value)   # fails the build on a malformed date
            params[key] = value
    params.update({'lang': lang, 'campaign': f"{lang}_{country.replace('-', '_')}_{article.replace('-', '_')}_{category}_{index}_{placement}"})
    if category == 'flight':
        params.update({'category': 'flight', 'toiata': iata})
    return f"https://www.stay22.com/allez/{'expedia' if category == 'flight' else 'booking'}?" + urlencode(params)


HOTEL_BANDS = ('budget', 'mid', 'upper')


def hotel_url(lang, country, article, base, index, placement='contextual'):
    """Stay22 link for one hotelBases entry or one hotel inside its `hotels` list. A named stop sends its English
    `hotelName` when the display name carries a place or description ("Ambassador, Bishkek"), else its name."""
    named = base.get('hotel') or base.get('band')
    return stay22_url(lang, country, article, 'hotel', base['address'], index, hotelname=(base.get('hotelName') or base['name']) if named else None,
                      link=base.get('link'), checkin=base.get('checkin'), checkout=base.get('checkout'), placement=placement)


def hotel_button(lang, country, article, base, index, label, placement='contextual'):
    """A disclosed Stay22 button; an itinerary stop's `nights` lets site.js add dates on click."""
    html = ext(hotel_url(lang, country, article, base, index, placement), label, 'button', True, lang)
    if base.get('nights') and not base.get('checkin'):
        html = html.replace('<a ', f'<a data-stay-nights="{int(base["nights"])}" ', 1)
    return html


def ext(href, label, cls='', sponsored=False, lang='en'):
    rel = 'sponsored noopener' if sponsored else 'noopener'
    c = f' class="{cls}"' if cls else ''
    return f'<a{c} href="{e(href)}" target="_blank" rel="{rel}">{label}<span class="sr-only"> — {e(UI[lang]["newTab"])}</span></a>'


BODY_ISO_DATE_RE = re.compile(r'(?<![\w/-])\d{4}-\d{2}-\d{2}(?![\w/-])')
BODY_URL_RE = re.compile(r'((?:[a-z][a-z0-9+.-]*://|mailto:|tel:|data:|//|www\.)[^\s<>"\[\]]+)', re.I)


def body_dates(s, lang):
    """Format ISO dates in prose for every language (German only until 2 November 2026, review item 6), without
    rewriting URLs or Markdown link targets."""

    def dated(match):
        try:
            return fmt_date(lang, match.group())
        except ValueError:
            return match.group()

    def plain(segment):
        return ''.join(part if i % 2 else BODY_ISO_DATE_RE.sub(dated, part)
                       for i, part in enumerate(BODY_URL_RE.split(segment)))

    parts, start = [], 0
    for match in LINK_RE.finditer(s):
        parts.extend((plain(s[start:match.start()]), f'[{plain(match[1])}]({match[2]})'))
        start = match.end()
    return ''.join(parts) + plain(s[start:])


def text(s, lang):
    """Escape, then allow **bold** and [anchor](country/slug) links to the same guide in `lang` only.

    Any other [..](..) markup (external URL, #anchor, /path) stays literal text; validate.py fails on it.
    Bold inside an anchor and a link inside bold both work; bold must not start inside a link and end
    outside it (`**[a**](x/y)`), which would produce mis-nested HTML.
    """
    def link(m):
        anchor, target = m.groups()
        if not is_valid_target(target):
            return m.group(0)
        # A guide that is not live in this language (e.g. unpublished in English for safety while an older
        # translation still links to it) becomes plain text instead of a link to a 404.
        if LIVE_LINKS and target not in LIVE_LINKS.get(lang, ()):
            return anchor
        return f'<a href="/{lang}/{target}/">{anchor}</a>'
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', LINK_RE.sub(link, e(body_dates(s, lang))))


def section_paragraph(s, lang):
    """Render a standalone pipe table, or preserve the ordinary paragraph output."""
    lines = [line.strip() for line in s.strip().splitlines()]
    if len(lines) >= 3 and all(line.startswith('|') and line.endswith('|') for line in lines):
        rows = [[cell.strip() for cell in line[1:-1].split('|')] for line in lines]
        width = len(rows[0])
        if (width >= 2 and all(len(row) == width for row in rows)
                and all(rows[0]) and all(re.fullmatch(r':?-{3,}:?', cell) for cell in rows[1])):
            alignments = ['center' if cell.startswith(':') and cell.endswith(':')
                          else 'right' if cell.endswith(':') else 'left' for cell in rows[1]]

            def table_row(row, header=False):
                tag = 'th' if header else 'td'
                scope = ' scope="col"' if header else ''
                return '<tr>' + ''.join(
                    f'<{tag}{scope} class="align-{alignments[i]}">{text(cell, lang)}</{tag}>'
                    for i, cell in enumerate(row)) + '</tr>'

            return ('<div class="article-table-wrap"><table><thead>' + table_row(rows[0], header=True)
                    + '</thead><tbody>' + ''.join(table_row(row) for row in rows[2:])
                    + '</tbody></table></div>')
    return f'<p>{text(s, lang)}</p>'


# ---------------------------------------------------------------- shell

def lang_href(code, country, key, alternates):
    if key is not None and code in alternates:
        return f'/{code}/{key}'
    if country == REGION and code not in region_hub_langs():   # the Region-wide hub exists only where it has a guide
        return f'/{code}/'
    return f'/{code}/' + (f'{country}/' if country else '')


def language_select(lang, country=None, key=None, alternates=()):
    opts = ''.join(f'<option value="{lang_href(code, country, key, alternates)}"' + (' selected' if code == lang else '') + f'>{e(d["native"])}</option>' for code, d in LANGS.items())
    return f'<label class="lang-label"><span>{e(LANGS[lang]["language"])}</span><select id="language-select" aria-label="{e(LANGS[lang]["language"])}">{opts}</select></label>'


SEARCH_ICON = '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><circle cx="10.5" cy="10.5" r="6.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="m15.5 15.5 5 5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'


def search_button(lang):
    """Header search toggle; assets/site.js loads the Pagefind index (built after generate.py) on first open."""
    label = e(UI.get(lang, UI['en'])['search'])
    return f'<button type="button" class="search-toggle" aria-expanded="false" aria-controls="site-search" aria-label="{label}">{SEARCH_ICON}<span>{label}</span></button>'


def search_panel(lang):
    u = UI.get(lang, UI['en'])
    return (f'<div class="search-panel" id="site-search" data-clarity-mask="true" role="search" hidden data-lang="{lang}" data-none="{e(u["searchNone"])}" data-more="{e(u["searchMore"])}" data-error="{e(u["searchError"])}" data-retry="{e(u["searchRetry"])}" data-loading="{e(u["searchLoading"])}">'
            f'<input type="search" class="search-input" placeholder="{e(u["searchPlaceholder"])}" aria-label="{e(u["search"])}" autocomplete="off">'
            '<ol class="search-results" aria-live="polite"></ol><button type="button" class="search-more" hidden></button></div>')


def colon(lang):
    """A label's colon: French typography puts a narrow no-break space before it ("Source pour :")."""
    return '\u202f:' if lang == 'fr' else ':'


# llms.txt (2026-11-26, Yuki): a plain-text map of the English site for AI assistants (llmstxt.org format). Google does
# not use it; ChatGPT-type answer engines may. Built from the pages actually generated, so it lists only indexable
# pages with their own <title> and meta description, and needs no upkeep. Other languages get their front page only.
LLMS_PLANNING = ('first-trip-', 'entry-', 'best-time-', 'budget-', 'where-to-stay-', 'health-and-safety-', 'payments-', 'transport-')


def llms_txt():
    def entry(path):
        page = PAGES.get(path, '')
        if path not in INDEXABLE or not page:
            return None
        t = re.search(r'<title>(.*?)</title>', page, re.S)
        d = re.search(r'<meta name="description" content="([^"]*)"', page)
        title = html.unescape(t.group(1)).removesuffix(' | MenaVela').strip() if t else path
        desc = html.unescape(d.group(1)).strip() if d else ''
        return f'- [{title}]({ORIGIN}{path})' + (f': {desc}' if desc else '')

    def section(head, paths):
        rows = [r for r in map(entry, paths) if r]
        return [f'## {head}', '', *rows, ''] if rows else []

    others = [l for l in LANGS if l != 'en']
    out = ['# MenaVela', '',
           f'> Independent travel guides to {n_countries(len(PUBLIC_SLUGS))} in the Middle East and North Africa: entry and visa rules, trip costs, where to stay, '
           'day-by-day itineraries, festivals and destination guides. English is the source edition; most guides are also '
           f'published in up to {len(others)} other European languages at the same path under the language prefix.', '',
           'Each guide shows an "Updated" date (last change to the text) and a "Facts checked" date (last check of prices, '
           'timetables and rules against the official sources linked on the page). Budgets are all-in estimates with their basis. '
           'Entry rules change: the linked government sources are the authority.', '']
    out += section('Start here', ['/en/', f'/en/{REGION}/', f'/en/{CAL["path"]}/'] + [f'/en/{t["path"]}/' for t in THEMES['themes']])
    out += section('Countries', [f'/en/{s}/' for s in PUBLIC_SLUGS])
    for s in PUBLIC_SLUGS:
        prefix = f'/en/{s}/'
        guides = sorted(p for p in INDEXABLE if p.startswith(prefix) and p != prefix)
        kinds = {r.get('slug'): r.get('kind') for r in json.loads((CONTENT / s / 'registry.json').read_text())}
        picks = [p for p in guides if (slug := p[len(prefix):].strip('/')) and '/' not in slug
                 and (kinds.get(slug) == 'itineraries' or slug.startswith(LLMS_PLANNING) or slug.endswith('-trip-cost'))]
        name = LANGS['en']['countries'][SLUGS.index(s)]
        out += section(f'{name}: planning and itineraries', picks)
    out += ['## Other languages', '']
    out += [f'- [{LANGS[l]["native"]}]({ORIGIN}/{l}/)' for l in others if f'/{l}/' in INDEXABLE]
    out += ['', '## Optional', '', f'- [Sitemap index (every indexable page, all languages)]({ORIGIN}/sitemap.xml)', '']
    return '\n'.join(out)


def search_titles():
    """Title index for the search box: /search/<lang>.json = [[h1, path, meta description(, alias)], ...] of every page that
    Pagefind indexes. assets/site.js lists pages whose own title holds every query word before Pagefind's hits,
    which rank a page about Bangkok below pages that mention it often (2026-11-02 audit A020)."""
    rows = {}
    for path, page in PAGES.items():
        if 'data-pagefind-body' not in page:
            continue
        lang = path.strip('/').split('/')[0]
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', page, re.S)
        if not h1 or not lang:
            continue
        desc = re.search(r'<meta name="description" content="([^"]*)"', page)
        title = html.unescape(re.sub(r'<[^>]+>', '', h1.group(1))).strip()
        row = [title, path, html.unescape(desc.group(1)) if desc else '']
        alias = re.search(r'data-search-alias="([^"]*)"', h1.group(0))
        if alias:   # stay guides also match "hotel" (4th field, matched but not shown)
            row.append(html.unescape(alias.group(1)) + ' hotel')
        rows.setdefault(lang, []).append(row)
    for lang, items in rows.items():
        (OUT / 'search').mkdir(exist_ok=True)
        (OUT / 'search' / f'{lang}.json').write_text(json.dumps(sorted(items, key=lambda r: r[1]), ensure_ascii=False, separators=(',', ':')))


NAV_HTML = {}   # lang -> header menu, built once per language by site_nav()


def site_nav(lang):
    """Header menu on every page (2026-10-29 review): two disclosure lists, the public countries and the theme hubs."""
    if lang not in UI_LANGS:
        return ''
    if lang not in NAV_HTML:
        d = LANGS[lang]
        countries = ''.join(f'<li><a href="/{lang}/{s}/">{e(d["countries"][SLUGS.index(s)])}</a></li>' for s in DISPLAY_SLUGS if s in COUNTRIES)
        themes = ''.join(f'<li><a href="/{lang}/{t["path"]}/">{e(t["langs"][lang]["label"])}</a></li>' for t in THEMES['themes'] if theme_rows(t, lang))
        if region_link(lang):
            themes = f'<li><a href="{region_link(lang)[0]}">{e(region_link(lang)[1])}</a></li>' + themes
        menu = lambda label, items, cls: (f'<details class="nav-menu {cls}"><summary>{e(label)}</summary><ul>{items}</ul></details>' if items else '')
        label = e(f'{UI[lang]["footerDestinations"]} / {THEMES["nav"][lang]}')
        # On phones assets/site.js shows this button and folds the two menus behind it, so the header is one row.
        toggle = (f'<button type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-nav" aria-label="{label}" hidden>'
                  '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg></button>')
        NAV_HTML[lang] = (toggle + '<nav class="site-nav" id="site-nav" aria-label="MenaVela">'
                          + menu(UI[lang]['footerDestinations'], countries, 'nav-countries') + menu(THEMES['nav'][lang], themes, 'nav-themes') + '</nav>')
    return NAV_HTML[lang]


# Titles (2026-10-24 audit): one separator ("|"), and the site name only while the title stays within ~60 characters,
# so search results do not cut the guide's own words. Countries rebuilt recently keep their old titles until the date
# below (the 14-day rule in ops/records: no title edits within 14 days of a rebuild).
TITLE_FREEZE = {}
TITLE_MAX = 60


def page_title(name, country=None, old_sep=None):
    if country in TITLE_FREEZE and date.today().isoformat() < TITLE_FREEZE[country]:
        return f'{name} {old_sep or "|"} MenaVela'
    full = f'{name} | MenaVela'
    return full if len(full) <= TITLE_MAX else name


def short_desc(desc, limit=160, over=200):
    """Meta descriptions over `over` characters (mostly country hubs, up to 334; 2026-11-11 SEO audit) end at the last
    full sentence within `limit` characters, or at a word boundary with an ellipsis. Shorter ones are left as written."""
    if len(desc) <= over:
        return desc
    ends = [m.end() for m in re.finditer(r'[.!?。](?=\s|$)', desc[:limit + 1])]
    if ends and ends[-1] >= 80:
        return desc[:ends[-1]].strip()
    return desc[:limit - 1].rsplit(' ', 1)[0].rstrip(' ,;:–—-') + '…'


def shell(lang, path, title, desc, body, country=None, indexable=False, lastmod=None, og_type='website', og_image=None, jsonld=(), footer_credits='', extra_meta='', alternates=None, viator=False):
    """alternates: languages in which this page (same path after /<lang>/) is complete."""
    d = LANGS[lang]
    canonical = ORIGIN + path
    desc = short_desc(desc)
    head = ['<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
            f'<title>{e(title)}</title><meta name="description" content="{e(desc)}">',
            f'<meta name="robots" content="{"index,follow,max-image-preview:large" if indexable else "noindex,follow"}">',
            f'<link rel="canonical" href="{e(canonical)}">']
    key = '' if path == '/' else path[len(f'/{lang}/'):] if path.startswith(f'/{lang}/') else None
    nav_alts = [l for l in LANGS if l in (alternates or ())]
    search_alts = nav_alts if indexable else []
    if indexable:
        assert lang in search_alts, (path, search_alts)
        # The language fronts share one cluster whose x-default is the root language gate.
        pairs = [(HREFLANG.get(l, l), f'{ORIGIN}/{l}/{key}') for l in search_alts]
        pairs.append(('x-default', f'{ORIGIN}/' if key == '' else f'{ORIGIN}/{"en" if "en" in search_alts else search_alts[0]}/{key}'))
        head.extend(f'<link rel="alternate" hreflang="{h}" href="{e(u)}">' for h, u in pairs)
        INDEXABLE[path] = (lastmod or date.today().isoformat(), pairs)
    locale = lambda l: OG_LOCALE.get(l, l + '_' + l.upper())
    head.append(f'<meta property="og:site_name" content="MenaVela"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canonical)}"><meta property="og:type" content="{og_type}"><meta property="og:locale" content="{locale(lang)}">'
                + ''.join(f'<meta property="og:locale:alternate" content="{locale(l)}">' for l in search_alts if l != lang))
    head.append(extra_meta)
    if og_image:
        og_alt = og_image.get('altByLang', {}).get(lang, og_image['alt'])
        mime = 'image/jpeg' if og_image['src'].endswith('.jpg') else 'image/webp'
        head.append(f'<meta property="og:image" content="{e(ORIGIN + og_image["src"])}"><meta property="og:image:type" content="{mime}"><meta property="og:image:width" content="{og_image["width"]}"><meta property="og:image:height" content="{og_image["height"]}"><meta property="og:image:alt" content="{e(og_alt)}">'
                    f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{e(ORIGIN + og_image["src"])}"><meta name="twitter:image:alt" content="{e(og_alt)}">')
    else:
        head.append('<meta name="twitter:card" content="summary">')
    head.append(f'<meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}">')
    # Real icon files (root/): Google Search shows only a crawlable favicon, not a data: URI.
    head.append(f'<meta name="theme-color" content="#102f35"><link rel="icon" href="/favicon.ico" sizes="48x48"><link rel="icon" type="image/svg+xml" href="/favicon.svg">'
                '<link rel="apple-touch-icon" href="/apple-touch-icon.png">' + (FONT_PRELOAD_EXT if lang in EXT_LANGS else FONT_PRELOAD) + f'<link rel="stylesheet" href="{CSS_URL}"><script src="{JS_URL}" defer></script>')
    # Noindex pages stay usable, but do not advertise search-only structured data.
    for data in (jsonld if indexable else ()):
        head.append('<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>')
    head.append(GA_SNIPPET)
    langs_nav = ''.join(f'<a href="{lang_href(k, country, key, nav_alts)}" lang="{LANGTAG.get(k, k)}"' + (' aria-current="page"' if k == lang else '') + f'>{e(v["native"])}</a>' for k, v in LANGS.items())
    extra = consent = ''
    if lang in UI_LANGS:
        u = UI[lang]
        countries = ''.join(f'<li><a href="/{lang}/{s}/">{e(d["countries"][SLUGS.index(s)])}</a></li>' for s in DISPLAY_SLUGS)
        pages = ''.join(f'<li><a href="/{lang}/{p}">{e(label(lang))}</a></li>' for p, label in FOOTER_PAGES if label(lang))
        extra = (f'<nav class="footer-nav" aria-label="MenaVela"><div><p class="footer-heading">{e(u["footerDestinations"])}</p><ul class="footer-countries">{countries}</ul></div>'
                 f'<div><p class="footer-heading">MenaVela</p><ul class="footer-links">{pages}'
                 f'<li><button type="button" class="footer-cookie" data-consent-open>{e(u["consentSettings"])}</button></li></ul></div></nav>'
                 f'<p class="footer-note">{e(u["footerConditions"])}' + (f' {e(u["offerDisclosure"] if viator else re.split(r"(?<=[.!?])\s+", u["offerDisclosure"])[0])}' if viator or 'stay22.com/' in body or 'viator.com/' in body else '')
                 + (f' {e(re.split(r"(?<=[.!?])\s+", u["stay22Disclosure"])[0])}' if 'stay22.com/' in body else '') + '</p>')
        # Sister sites by the same operator (Yuki 11/29, three sites 11/30): one block per site under the destinations, each
        # one link to that site's front page (no per-country links: a sitewide cross-domain link list looks like a link network).
        # A sister site's language that is not live yet (indexed) links to its English front page instead.
        sites = ''.join('<a class="footer-sister-site" href="https://' + host + '/' + (lang if lang in live else 'en') + '/" hreflang="'
                        + (LANGTAG.get(lang, lang) if lang in live else 'en') + '"><strong>' + mark + '<span>Vela</span></strong><span>'
                        + e(u['sisterSites'][key]) + '</span></a>'
                        for key, host, mark, live in SISTER_SITES if key in u['sisterSites'])
        sister = ('<div class="footer-sister"><p class="footer-heading">' + e(u['sisterHeading']) + '</p>'
                  '<div class="footer-sister-sites">' + sites + '</div></div>')
        extra = extra.replace('</nav><p class="footer-note">', '</nav>' + sister + '<p class="footer-note">', 1)
        # The affiliate sentences appear only on pages that carry such links (a Viator box or a Stay22 link).
        # Hidden by default; assets/site.js shows it while no choice is stored. Both buttons look the same.
        # The root language gate does not open it by itself (it covered the language links there, 2026-10-25 audit):
        # nothing loads before a choice, and the banner opens on the language page the visitor picks next.
        defer = ' data-defer' if path == '/' else ''
        consent = (f'<div class="consent" id="consent" role="region" aria-label="{e(u["consentLabel"])}"{defer} hidden>'
                   f'<p>{e(u["consentText"])} <a href="/{lang}/privacy/">{e(PRIVACY["langs"][lang]["title"])}</a></p><div class="consent-actions">'
                   f'<button type="button" data-consent="granted">{e(u["consentAccept"])}</button>'
                   f'<button type="button" data-consent="denied">{e(u["consentReject"])}</button></div>'
                   + (clarity_settings(lang, key != 'contact/') if key != '404.html' and path != '/' else '') + '</div>')
    skip = e(UI.get(lang, UI['en'])['skip'])
    PAGES[path] = (f'<!doctype html><html lang="{LANGTAG.get(lang, lang)}"><head>{"".join(head)}</head><body>'
                   f'<a class="skip-link" href="#main">{skip}</a>'
                   f'<header class="site-header"><a class="brand" href="/{lang}/" aria-label="MenaVela"><span class="brand-mark" aria-hidden="true"></span>Mena<span>Vela</span></a>{site_nav(lang)}<div class="header-tools">{search_button(lang)}{language_select(lang, country, key, nav_alts)}</div></header>{search_panel(lang)}'
                   f'<main id="main">{body}</main>'
                   f'<footer><a class="brand footer-brand" href="/{lang}/">Mena<span>Vela</span></a>{extra}<nav class="footer-languages" aria-label="{e(d["language"])}">{langs_nav}</nav>{footer_credits}{card_credits(lang, body) if lang in UI else ""}{ai_bar(lang, key, nav_alts)}<small>© 2026 MenaVela</small></footer>{consent}</body></html>')


INDEXABLE_SITE = False
# About pages linked from every footer: (path after /<lang>/, link text for a language or None to leave it out).
FOOTER_PAGES = [(CAL['path'] + '/', lambda lang: CAL['langs'][lang]['nav'] if lang in cal_langs() else None),
                (ENTRY['path'] + '/', lambda lang: ENTRY['langs'][lang]['nav'] if lang in entry_langs() else None),
                ('editorial-policy/', lambda lang: UI[lang].get('editorial')),
                ('privacy/', lambda lang: PRIVACY['langs'][lang]['nav']),
                (TERMS['path'] + '/', lambda lang: TERMS['langs'][lang]['nav']),
                ('editorial-policy/#operator', lambda lang: PRIVACY['langs'][lang]['operatorTitle']),
                ('editorial-policy/#founder', lambda lang: FOUNDER['langs'].get(lang, {}).get('title')),
                ('contributors/', lambda lang: CONTRIB['page'].get(lang, {}).get('title')),
                ('contact/', lambda lang: CONTACT['langs'].get(lang, {}).get('nav'))]
OG_LOCALE = {'en': 'en_GB', 'de': 'de_DE', 'fr': 'fr_FR', 'it': 'it_IT', 'es': 'es_ES', 'sv': 'sv_SE', 'nl': 'nl_NL', 'da': 'da_DK', 'no': 'nb_NO',
             'fi': 'fi_FI', 'pl': 'pl_PL', 'pt': 'pt_PT', 'cs': 'cs_CZ', 'hu': 'hu_HU', 'ro': 'ro_RO'}
UI_LANGS = []     # languages with complete interface strings (set in generate)


# ---------------------------------------------------------------- fronts

def front_caption(country, lang):
    return PHOTO_COPY[lang]['captions'][country]


def front_image(country, lang='en'):
    if country not in IMAGES:
        return ''
    i = IMAGES[country]
    caption = front_caption(country, lang)
    stem = i['file'].rsplit('.', 1)[0]
    # Smaller copies for phones (made by tools/make_thumbs.py); the 1200 px original (cut from 1600 px on 2026-11-11) is the fallback.
    srcset = ', '.join([f'/assets/{stem}-{w}.webp {w}w' for w in (480, 800) if (SITE / 'assets' / f'{stem}-{w}.webp').exists()] + [f'/assets/{i["file"]} 1200w'])
    return (f'<figure class="travel-photo"><img src="/assets/{i["file"]}" srcset="{srcset}" sizes="(max-width: 700px) 100vw, 800px" '
            f'width="1200" height="800" alt="{e(caption)}" fetchpriority="high"><figcaption>{e(caption)}</figcaption></figure>')


def front_og(country, lang='en'):
    """Share image for the home and country pages: the 1200 x 630 JPEG made by tools/make_og.py."""
    if country not in IMAGES or not (SITE / 'assets' / 'og' / f'{country}.jpg').exists():
        return None
    return {'src': f'/assets/og/{country}.jpg', 'width': 1200, 'height': 630, 'alt': front_caption(country, lang),
            'altByLang': {code: front_caption(country, code) for code in PHOTO_COPY}}


def front_credits(lang, keys):
    items = [f'<a href="{IMAGES[k]["source"]}" rel="license">{e(IMAGES[k]["author"])}</a> · <a href="{IMAGES[k]["license_url"]}" rel="license">{IMAGES[k]["license"]}</a>' for k in keys if k in IMAGES]
    return f'<p class="credits">{e(LANGS[lang]["credit"])}: ' + ' / '.join(items) + f'. {e(RESIZED[lang])}</p>' if items else ''


def card(lang, slug, alt_photo=None):
    """A country tile: the photo with the country name on it (no description: 24 tiles are for choosing). `alt_photo` (a guide's card photo)
    replaces the country photo where that photo is already the page's hero (design review, November 2026)."""
    d = LANGS[lang]; i = SLUGS.index(slug)
    f = IMAGES[slug]["file"] if slug in IMAGES else ''
    thumb = '/assets/' + f[:-5] + '-480.webp'
    if alt_photo:
        photo = card_img(photo_src(slug, alt_photo['id'], 800), photo_src(slug, alt_photo['id'], 480), '', round(800 * alt_photo['height'] / alt_photo['width'])).replace(CARD_SIZES, TILE_SIZES)
    else:
        photo = ((f'<img src="{thumb}" srcset="{thumb} 480w, /assets/{f[:-5]}-800.webp 800w" sizes="{TILE_SIZES}" alt="" loading="lazy" width="600" height="400">'
                  if (SITE / thumb.lstrip('/')).exists() else f'<img src="/assets/{f}" alt="" loading="lazy" width="600" height="400">')
                 if slug in IMAGES else '')
    # The country name sits on the photo and is the one link (a short accessible name); its ::after stretches over the card so the whole card stays clickable.
    return (f'<article class="destination-card {"with-photo" if photo else ""}" style="--accent:{COLORS[i]}"><div class="card-cover">{photo}<h4 class="card-city"><a class="card-main-link" href="/{lang}/{slug}/">{e(d["countries"][i])}</a></h4></div></article>')


def region_name(lang, slug):
    r = REGION_OF.get(slug)
    return r['name'].get(lang) or r['name']['en'] if r else ''


def hero_card_photo(lang):
    """On the home page the hero country's tile shows a guide's photo instead of repeating the hero (policy homeHeroCardGuide)."""
    data = COUNTRIES.get(HOME_HERO)
    a = data and (data['byLang'].get(lang, {}).get(HERO_CARD_GUIDE) or data['bySlug'].get(HERO_CARD_GUIDE))
    p = card_photo(data, a) if a else None
    if p:
        CARD_CREDITS.append((a['name'], p, HOME_HERO))
    return p


def cards(lang, skip=None, home=False):
    """Country tiles grouped under region headings (h3; the tile names are h4)."""
    groups = [(r['name'].get(lang) or r['name']['en'], [s for s in r['countries'] if s in PUBLIC_SLUGS and s != skip]) for r in HOME_REGIONS]
    rest = [s for s in PUBLIC_SLUGS if s not in REGION_OF and s != skip]
    if rest:
        groups.append(('', rest))
    out = []
    for name, slugs in groups:
        if not slugs:
            continue
        items = [card(lang, slug, hero_card_photo(lang) if home and slug == HOME_HERO and HERO_CARD_GUIDE else None) for slug in slugs]
        out.append('<div class="region-group">' + (f'<h3 class="region-label">{e(name)}</h3>' if name else '') + f'<div class="destination-grid">{"".join(items)}</div></div>')
    return ''.join(out)


def landing(lang, root, indexable):
    global ROOT_INTRO
    ROOT_INTRO = f'Source-checked travel guides to {n_countries(len(PUBLIC_SLUGS))} in the Middle East and North Africa in {len(LANGS)} languages. Choose your language to start.'
    d = LANGS[lang]
    gate = ''
    if root:
        gate = '<nav class="language-gate" aria-label="Language">' + ''.join(f'<a href="/{k}/" lang="{LANGTAG.get(k, k)}">{e(v["native"])}</a>' for k, v in LANGS.items()) + '</nav>'
    body = f'''<section class="landing-hero"><div class="hero-copy"><p class="eyebrow">{e(d['eyebrow'])}</p><h1>{e(d['headline'])}</h1><p class="intro">{e(d['intro'])}</p><a class="primary-link" href="#destinations">{e(d['destinations'])}</a>{gate}</div>{front_image(HOME_HERO, lang)}</section><section id="destinations" class="destinations-section"><div class="section-heading"><h2>{e(d['destinations'])}</h2></div>{cards(lang, home=True)}</section>'''
    # Planning tools right under the hero, above the country cards.
    tools = [(t['langs'][lang], t['path']) for t, ok in ((CAL, lang in cal_langs()), (ENTRY, lang in entry_langs())) if ok]
    if tools:
        body = body.replace('<section id="destinations"', '<section class="tools-band" aria-label="MenaVela">' + ''.join(
            f'<a class="tool-card" href="/{lang}/{path}/"><h2>{e(c["nav"])}</h2><span class="tool-arrow" aria-hidden="true">→</span></a>' for c, path in tools) + '</section><section id="destinations"', 1)
    if root:
        # The root is the x-default language gate. Until 2026-11-11 it repeated /en/ word for word (SEO audit: "/" and
        # /en/ had identical main text); now it carries only the gate and one line per language, in that language.
        rows = ''.join(f'<li lang="{LANGTAG.get(k, k)}"><a href="/{k}/"><strong>{e(v["native"])}</strong><span>{e(v["headline"])}</span></a></li>'
                       for k, v in LANGS.items() if k in UI_LANGS)
        body = (f'<section class="landing-hero"><div class="hero-copy"><p class="eyebrow">{e(d["eyebrow"])}</p><h1>MenaVela</h1>'
                f'<p class="intro">{e(ROOT_INTRO)}</p>{gate}</div>{front_image(HOME_HERO, lang)}</section>'
                f'<section class="destinations-section language-list"><h2>Choose your language</h2><ul>{rows}</ul></section>')
    themes = [t for t in THEMES['themes'] if theme_rows(t, lang)] if indexable and not root else []
    hub = region_link(lang) if indexable and not root else None
    if themes or hub:
        body = body.replace('<section id="destinations"', f'<nav class="theme-row" aria-label="{e(THEMES["label"][lang])}"><h2>{e(THEMES["label"][lang])}</h2><div class="theme-links">'
            + (f'<a href="{hub[0]}">{e(hub[1])}</a>' if hub else '') + ''.join(
            f'<a href="/{lang}/{t["path"]}/">{e(t["langs"][lang]["label"])}</a>' for t in themes) + '</div></nav><section id="destinations"', 1)
    # Site name and logo in Google results come from the root page: WebSite with the root URL and an Organization with a logo
    # (https://developers.google.com/search/docs/appearance/site-names). Language fronts keep their own WebSite.
    org = {'@type': 'Organization', '@id': f'{ORIGIN}/#organization', 'name': 'MenaVela', 'url': f'{ORIGIN}/',
           'logo': {'@type': 'ImageObject', 'url': ORIGIN + '/assets/logo-512.png', 'width': 512, 'height': 512},
           'parentOrganization': {'@type': 'Organization', 'name': FOUNDER['worksFor']['name'], 'url': FOUNDER['worksFor']['url']}}
    ld = ([{'@context': 'https://schema.org', '@type': 'WebSite', '@id': f'{ORIGIN}/#website', 'name': 'MenaVela', 'alternateName': ['menavela.com', 'Mena Vela'], 'url': f'{ORIGIN}/',
            'inLanguage': [LANGTAG.get(k, k) for k in LANGS], 'publisher': {'@id': f'{ORIGIN}/#organization'}},
           {'@context': 'https://schema.org', **org}] if root else
          [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'MenaVela', 'url': f'{ORIGIN}/{lang}/', 'inLanguage': LANGTAG.get(lang, lang), 'description': d['intro'],
            'isPartOf': {'@id': f'{ORIGIN}/#website'}, 'publisher': org}]) if indexable else []
    # The root is the x-default language gate: its own title and description, so it does not duplicate /en/.
    title, desc = (('MenaVela | Choose your language', ROOT_INTRO)
                   if root else (f'{d["homeTitle"]} | MenaVela', d['intro']))   # subject words first (2026-11-12 SEO audit O-2)
    shell(lang, '/' if root else f'/{lang}/', title, desc, body, indexable=indexable, og_image=front_og(HOME_HERO, lang), footer_credits=front_credits(lang, [HOME_HERO] if root or not PUBLIC_SLUGS else PUBLIC_SLUGS), jsonld=ld, alternates=UI_LANGS)   # the root shows one photo; so does a pre-launch home page (hidden hero, no cards)


CARD_SIZES = '(max-width: 700px) 100vw, (max-width: 1050px) 50vw, 420px'
TILE_SIZES = '(max-width: 700px) 50vw, (max-width: 1050px) 33vw, 300px'   # country tiles: 2, 3, 4 or 5 to a row


def card_img(src800, src480, alt, height800):
    """Card cover: a 480 px thumbnail where one exists (tools/make_thumbs.py), the 800 px image for dense screens."""
    if (SITE / src480.lstrip('/')).exists():
        return (f'<img src="{src480}" srcset="{src480} 480w, {src800} 800w" sizes="{CARD_SIZES}" alt="{e(alt)}" '
                f'loading="lazy" decoding="async" width="800" height="{height800}">')
    return f'<img src="{src800}" alt="{e(alt)}" loading="lazy" decoding="async" width="800" height="{height800}">'


def article_card(lang, data, a, meta=None):
    country = data['slug']
    p = card_photo(data, a)
    if p:
        img = card_img(photo_src(country, p["id"], 800), photo_src(country, p["id"], 480), p["alt"], round(800 * p["height"] / p["width"]))
        CARD_CREDITS.append((a['name'], p, country))
    elif country in IMAGES and MODERN_LICENCE.match(IMAGES[country]['license']):
        # No modern-licence photo in the guide: the country photo stands in.
        stem = IMAGES[country]['file'].rsplit('.', 1)[0]
        img = card_img(f'/assets/{stem}-800.webp', f'/assets/{stem}-480.webp', '', 533)
        CARD_CREDITS.append((a['name'], {**IMAGES[country], 'file': f'/assets/{stem}-800.webp'}, country))
    else:
        img = ''
    return (f'<a class="guide-card" href="/{lang}/{country}/{a["slug"]}/"><div class="guide-card-cover">{img}</div>'
            f'<div class="guide-card-body"><span class="guide-card-meta">{e(meta or a.get("province", ""))} · {e(a["duration"])}</span><h3>{e(a["name"])}</h3><p>{e(a["description"])}</p><span class="card-link">{e(UI[lang]["readGuide"])}</span></div></a>')


def eager_first_cards(html, n=2):
    """Hubs whose first card photo is the largest thing above the fold (theme hubs, the region hub): the first card loads with
    fetchpriority=high and the next ones without lazy loading (2026-11-12 SEO audit P-1: the LCP image waited 1.3 s)."""
    lazy = 'loading="lazy" decoding="async"'
    head, sep, rest = html.partition('<a class="guide-card"')
    for k in range(n):
        rest = rest.replace(lazy, 'fetchpriority="high"' if k == 0 else 'decoding="async"', 1)
    return head + sep + rest


GUIDE_CARD_HREF = re.compile(r'<a class="guide-card" href="([^"]+)"')


def collection_ld(lang, path, name, desc, html):
    """schema.org CollectionPage + ItemList of the guide cards on a hub (2026-11-11 SEO audit: hubs had BreadcrumbList only).
    No Google rich result comes from it; it states what the page is and lists its guides in order."""
    urls = list(dict.fromkeys(ORIGIN + h for h in GUIDE_CARD_HREF.findall(html)))
    return {'@context': 'https://schema.org', '@type': 'CollectionPage', 'name': name, 'description': short_desc(desc), 'url': ORIGIN + path,
            'inLanguage': LANGTAG.get(lang, lang), 'isPartOf': {'@id': f'{ORIGIN}/#website'},
            'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(urls),
                           'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'url': u} for k, u in enumerate(urls)]}}


def country_page(lang, i, data):
    d = LANGS[lang]; slug = SLUGS[i]; hasphoto = slug in IMAGES
    published = list(data['byLang'].get(lang, {}).values()) if data and lang in UI else []
    crumb = f'''<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">{e(d['home'])}</a><span>/</span><span>{e(d['countries'][i])}</span></nav>'''
    more_count = len([other for other in PUBLIC_SLUGS if other != slug])
    more = f'''<section class="destinations-section"><div class="section-heading"><h2>{e(d['more'])}</h2><span class="section-count">{more_count:02d}</span></div>{cards(lang, slug)}</section>'''
    if published:
        m = data['metas'][lang]; u = UI[lang]
        pills = ''.join(f'<a href="#{e(r["slug"])}">{e(r["name"])}</a>' for r in m.get('regions', []) if any(a['region'] == r['slug'] for a in published))
        hero = f'''<section class="country-hero {'photo-layout' if hasphoto else ''}" data-pagefind-body style="--accent:{COLORS[i]}"><div class="country-copy"><p class="eyebrow">{e(region_name(lang, slug).upper() or f"REGION / {i+1:02d}")}</p><h1>{e(m['title'].removesuffix(' | MenaVela').split(':')[0].strip() if m.get('title') else m.get('heading', d['countries'][i]))}</h1><p class="intro">{e(m.get('intro', d['descriptions'][i]))}</p><div class="city-pills">{pills}</div></div>{front_image(slug, lang)}</section>'''
        blocks = []
        for r in m.get('regions', []):
            rows = [a for a in published if a['region'] == r['slug'] and a.get('kind', 'destination') in ('destination', 'destinations')]
            hub = REGION_PAGES.get((lang, slug, r['slug']))
            if rows:
                blocks.append(f'<section class="region-block" id="{e(r["slug"])}"><div class="section-heading"><div><h2>' + (f'<a href="{hub}">{e(r["name"])}</a>' if hub else e(r['name'])) + '</h2>'
                              f'<p class="region-intro">{e(r["intro"])}</p></div><span class="section-count">{len(rows):02d}</span></div><div class="guide-grid">{"".join(article_card(lang, data, a) for a in rows)}</div></section>')
        for sec in m.get('sections', []):
            if sec['slug'] == 'destinations':
                continue
            rows = [a for a in published if a.get('kind') == sec['slug']]
            if rows:
                blocks.append(f'<section class="region-block" id="{e(sec["slug"])}"><div class="section-heading"><div><h2>{e(sec["title"])}</h2><p class="region-intro">{e(sec["description"])}</p></div><span class="section-count">{len(rows):02d}</span></div><div class="guide-grid">{"".join(article_card(lang, data, a) for a in rows)}</div></section>')
        body = crumb + hero + f'<section class="places-section"><h2>{e(u["countryGuides"])}</h2><p class="region-intro">{e(u["countryGuidesIntro"])}</p></section>' + ''.join(blocks) + hub_month_links(lang) + more
        crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'MenaVela', 'item': f'{ORIGIN}/{lang}/'},
            {'@type': 'ListItem', 'position': 2, 'name': d['countries'][i], 'item': f'{ORIGIN}/{lang}/{slug}/'}]}
        hub_desc = m.get('description', d['descriptions'][i])
        coll = collection_ld(lang, f'/{lang}/{slug}/', d['countries'][i], hub_desc, ''.join(blocks))
        shell(lang, f'/{lang}/{slug}/', page_title(m['title'].removesuffix(' | MenaVela'), slug) if m.get('title') else page_title(d['countries'][i], slug, '·'), hub_desc, body, slug,
              indexable=slug in PUBLIC_SLUGS, lastmod=max(shown_modified(a) for a in published), og_image=front_og(slug, lang), jsonld=[crumbs, coll], footer_credits=front_credits(lang, [slug]),
              alternates=[l for l in data['byLang'] if data['byLang'][l]])
        return
    cities = ''.join(f'<li><span class="place-number">0{j+1}</span><h3>{e(city)}</h3></li>' for j, city in enumerate(CITIES[i]))
    body = crumb + f'''<section class="country-hero {'photo-layout' if hasphoto else ''}" style="--accent:{COLORS[i]}"><div class="country-copy"><p class="eyebrow">{e(region_name(lang, slug).upper() or f"REGION / {i+1:02d}")}</p><h1>{e(d['countries'][i])}</h1><p class="intro">{e(d['descriptions'][i])}</p><div class="city-pills">{''.join(f'<span>{e(x)}</span>' for x in CITIES[i])}</div></div>{front_image(slug, lang)}</section><section class="places-section"><h2>{e(d['places'])}</h2><ol class="places-grid">{cities}</ol><p class="coming-soon">{e(d['note'])}</p></section>''' + more
    shell(lang, f'/{lang}/{slug}/', page_title(d['countries'][i], slug, '·'), d['descriptions'][i], body, slug, og_image=front_og(slug, lang), footer_credits=front_credits(lang, [slug]))


REGION_MIN = 4       # a region with an intro gets its own page from this many destination guides; others stay an anchor on the country page
REGION_PAGES = {}    # (lang, country, region slug) -> path, filled by country_page()


def region_hub(lang, data):
    """/<lang>/<REGION>/: the Region-wide guides live in `lang` (monthly where-to-go pages first, in calendar order)."""
    rows = list(data['byLang'].get(lang, {}).values())
    if not rows:
        return
    m = data['metas'].get(lang, data['meta']); u = UI[lang]; name = place_name(lang, REGION)
    month = lambda a: next((k for k, x in enumerate(MONTH_SLUGS) if a['slug'].endswith('-' + x)), 99)
    rows.sort(key=lambda a: (month(a), a['name']))
    crumb = f'<nav class="breadcrumb" aria-label="{e(u["breadcrumb"])}"><a href="/{lang}/">{e(LANGS[lang]["home"])}</a><span>/</span><span>{e(name)}</span></nav>'
    body = (crumb + f'<section class="theme-hero"><h1>{e(m.get("heading", name))}</h1><p class="intro">{e(m.get("intro", ""))}</p></section>'
            f'<section class="guides-section"><div class="section-heading"><h2>{e(m.get("label") or name)}</h2><span class="section-count">{len(rows):02d}</span></div>'
            f'<div class="guide-grid">{"".join(article_card(lang, data, a) for a in rows)}</div></section>')
    body = eager_first_cards(body)
    path = f'/{lang}/{REGION}/'
    ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'MenaVela', 'item': f'{ORIGIN}/{lang}/'},
        {'@type': 'ListItem', 'position': 2, 'name': name, 'item': ORIGIN + path}]}]
    hero = next((p for p in (card_photo(data, r) for r in rows) if p), None)   # translated alt for the preview
    og = {'src': photo_src(REGION, hero['id']), 'width': hero['width'], 'height': hero['height'], 'alt': hero['alt']} if hero else None
    ld.append(collection_ld(lang, path, m.get('heading', name), m.get('description', ''), body))
    shell(lang, path, page_title(m.get('title', name).removesuffix(' | MenaVela')), m.get('description', ''), body, REGION, indexable=True,
          lastmod=max(shown_modified(a) for a in rows), og_image=og, jsonld=ld, alternates=region_hub_langs())


def region_hub_langs():
    data = COUNTRIES.get(REGION)
    return [l for l in UI_LANGS if data and data['byLang'].get(l)]


def region_link(lang):
    """(href, label) of the Region-wide hub in `lang`, for the home theme row and the header menu; None while it has no guide there."""
    if lang not in region_hub_langs():
        return None
    m = COUNTRIES[REGION]['metas'].get(lang, COUNTRIES[REGION]['meta'])
    return f'/{lang}/{REGION}/', m.get('label') or place_name(lang, REGION)


MONTH_SLUGS = ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']


# Best-time guides held out of the month and festival links while their titles were measured. All released:
# vietnam/indonesia/sri-lanka 11/11, japan 11/23 (title verdict: keep; rank 45 -> 19). Kept as an empty set so a
# future title test can hold a guide again.
MONTH_LINKS_HOLD = set()


def month_links(lang, data, a):
    """On a country's best-time guide: the twelve "where to go in the Middle East in <month>" pages live in `lang` (2026-11-02)."""
    if not a['slug'].startswith('best-time-') or a['slug'] in MONTH_LINKS_HOLD or data['slug'] == REGION or not region_link(lang):
        return ''
    live = COUNTRIES[REGION]['byLang'].get(lang, {})
    items = ''.join(f'<li><a href="/{lang}/{REGION}/{MONTH_PREFIX}{x}/">{e(month_name(lang, i + 1)[:1].upper() + month_name(lang, i + 1)[1:])}</a></li>'
                    for i, x in enumerate(MONTH_SLUGS) if f'{MONTH_PREFIX}{x}' in live)
    if not items:
        return ''
    title = region_link(lang)[1]
    return f'<nav class="plan-links month-links" aria-label="{e(title)}"><p class="kicker"><a href="/{lang}/{REGION}/">{e(title)}</a></p><ul>{items}</ul></nav>'


def hub_month_links(lang):
    """On every country hub: the twelve "where to go in the Middle East in <month>" pages (2026-11-11 SEO audit: the 180 month guides had
    35 internal links, only from the region hub and each other, while the country hubs are among the best-linked pages)."""
    if REGION not in COUNTRIES or not region_link(lang):
        return ''
    live = COUNTRIES[REGION]['byLang'].get(lang, {})
    items = ''.join(f'<li><a href="/{lang}/{REGION}/{MONTH_PREFIX}{x}/">{e(month_name(lang, i + 1)[:1].upper() + month_name(lang, i + 1)[1:])}</a></li>'
                    for i, x in enumerate(MONTH_SLUGS) if f'{MONTH_PREFIX}{x}' in live)
    if not items:
        return ''
    href, title = region_link(lang)
    return (f'<section class="region-block hub-months"><div class="section-heading"><h2><a href="{href}">{e(title)}</a></h2></div>'
            f'<nav class="plan-links month-links" aria-label="{e(title)}"><ul>{items}</ul></nav></section>')


def region_guides(lang, data, r):
    return [a for a in data['byLang'].get(lang, {}).values() if a['region'] == r['slug'] and a.get('kind', 'destination') in ('destination', 'destinations')]


def region_href(lang, country, slug):
    return REGION_PAGES.get((lang, country, slug)) or f'/{lang}/{country}/#{slug}'


def region_page(lang, i, data, r, rows):
    """A region hub (2026-10-29 review): the region's destination guides and the itineraries that stop at two or more of them."""
    d, u = LANGS[lang], UI[lang]; country = data['slug']; path = REGION_PAGES[(lang, country, r['slug'])]
    m = data['metas'][lang]
    here = {(country, a['slug']) for a in rows}
    hits = {}
    for g in here:
        for it in ITINERARIES.get(g, []):
            hits[it] = hits.get(it, 0) + 1
    its = [(COUNTRIES[c], COUNTRIES[c]['byLang'][lang][s]) for (c, s), n in sorted(hits.items(), key=lambda x: (x[0][0] != country, -x[1], x[0]))
           if n >= 2 and c in COUNTRIES and (c in PUBLIC_SLUGS or c == country) and s in COUNTRIES[c]['byLang'].get(lang, {})]
    theme = next(t for t in THEMES['themes'] if t['id'] == 'itineraries')['langs'].get(lang, {}).get('label', u['itineraryLinks'])
    prefix = m['title'].removesuffix(' | MenaVela').split(':')[0].strip() if m.get('title') else d['countries'][i]
    crumb = (f'<nav class="breadcrumb" aria-label="{e(u["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span>'
             f'<a href="/{lang}/{country}/">{e(d["countries"][i])}</a><span>/</span><span>{e(r["name"])}</span></nav>')
    body = (crumb + f'<section class="theme-hero region-hero"><p class="eyebrow">{e(prefix)}</p><h1>{e(r["name"])}</h1><p class="intro">{e(r["intro"])}</p></section>'
            f'<section class="region-block"><div class="section-heading"><h2>{e(u["countryGuides"])}</h2><span class="section-count">{len(rows):02d}</span></div>'
            f'<div class="guide-grid">{"".join(article_card(lang, data, a) for a in rows)}</div></section>'
            + (f'<section class="region-block"><div class="section-heading"><h2>{e(theme)}</h2><span class="section-count">{len(its):02d}</span></div>'
               f'<div class="guide-grid">{"".join(article_card(lang, cd, a) for cd, a in its)}</div></section>' if its else '')
            + f'<p class="region-back"><a class="primary-link" href="/{lang}/{country}/">{e(prefix)} →</a></p>')
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'MenaVela', 'item': f'{ORIGIN}/{lang}/'},
        {'@type': 'ListItem', 'position': 2, 'name': d['countries'][i], 'item': f'{ORIGIN}/{lang}/{country}/'},
        {'@type': 'ListItem', 'position': 3, 'name': r['name'], 'item': ORIGIN + path}]}
    alts = [l for l in data['byLang'] if (l, country, r['slug']) in REGION_PAGES]
    # noindex,follow since 2026-11-11 (SEO audit): 330 hubs whose only text is the region intro already on the country page
    # (median 290 words, every 80+ character block duplicated); 201 impressions and 1 click in four weeks of Search Console.
    # They stay as navigation, their links are followed, and they leave the sitemap and hreflang, saving crawl for guides.
    shell(lang, path, page_title(f'{r["name"]} · {prefix}'), r['intro'], body, country, indexable=False,
          lastmod=max(shown_modified(a) for a in rows), og_image=front_og(country, lang), jsonld=[crumbs], footer_credits=front_credits(lang, [country]), alternates=alts)


# Image sitemap (2026-10-31, SC: image search brought 138 impressions in four weeks): the content photos a page
# shows, the src of each <img> under /assets/ that has a non-empty alt (decorative card covers have alt="").
IMG_SRC = re.compile(r'<img src="(/assets/[^"]+)"[^>]*\balt="([^"]*)"')


def page_images(html):
    out = []
    for src, alt in IMG_SRC.findall(html):
        if alt and src not in out and not src.endswith(('.svg', '-480.webp')):   # -480 thumbnails are cards linking to other pages
            out.append(src)
    return out[:1000]


# ---------------------------------------------------------------- article

def figure(country, p, priority=False, cls='article-photo', lang='en'):
    loading = 'fetchpriority="high"' if priority else 'loading="lazy" decoding="async"'
    # The hero sits in the 720 px lead column (726 px measured on desktop), not full width (2026-11-12 SEO audit P-4).
    sizes = '(max-width: 760px) 100vw, 730px' if priority else '(max-width: 760px) 100vw, 720px'
    # Every photo carries its author and licence under it; the full credit (source, changes) is in #photo-credits.
    credit = f'<span class="photo-credit"><a href="#credit-{e(p["id"])}">{e(UI[lang]["photo"])}{colon(lang)} {e(p["author"])} · {e(p["license"])}</a></span>'
    cap = f'<figcaption>{e(p["caption"]) + " " if p.get("caption") else ""}{credit}</figcaption>'
    return (f'<figure class="{cls}"><img src="{photo_src(country, p["id"])}" srcset="{photo_srcset(country, p)}" '
            f'sizes="{sizes}" width="{p["width"]}" height="{p["height"]}" alt="{e(p["alt"])}" {loading}>{cap}</figure>')


# Core planning guides every destination guide points to, in this order (slug prefixes).
# Trip-cost and festivals guides joined 2026-10-24: the audit found them with only 1-2 internal links each.
# '@food' is the country's food guide (slugs differ by country, so they come from the food theme in themes.json); joined 2026-10-27.
PLAN_PREFIXES = ('first-trip-', 'best-time-', 'transport-', 'where-to-stay-', 'entry-', 'festivals-and-events-', '*-trip-cost', '@food')
FOOD_MATCH = next(t for t in THEMES['themes'] if t['path'].endswith('food-guides'))['match']   # MenaVela: {"prefix": "food-"} (food-<country>)
FOOD_SLUGS = set(FOOD_MATCH.get('slugs', ()))
# Everyday practical guides joined the same block on 2026-11-09: the link audit found money, safety, solo-travel, family,
# trains and connectivity guides with 0-2 links from other guides (they were reachable only from the country page).
# A slot lists the slug patterns of one topic ('x-' prefix, '*-x' suffix); up to two guides per slot (Japan: payments + money).
PRACTICAL_SLOTS = (('money-', 'payments-', '*-payments'), ('health-and-safety-', 'safety-', '*-safety', 'health-'),
                   ('solo-female-travel-',), ('connectivity-',), ('trains-', '*-train'), ('family-', '*-family-travel'))


def slug_hit(prefix, s):
    if prefix == '@food':
        return s in FOOD_SLUGS or bool(FOOD_MATCH.get('prefix') and s.startswith(FOOD_MATCH['prefix']))
    return s.endswith(prefix[1:]) if prefix.startswith('*') else s.startswith(prefix)


def plan_links(lang, data, a):
    """In-body links from a destination guide to its country's core planning guides that are live in `lang`.

    A country with several where-to-stay guides (Tokyo, Kyoto...) links the one for this place only:
    its suffix is the guide's slug or region, or the guide already lists it as related.
    Itineraries and planning guides get the same block too (without a link to themselves).
    The everyday practical guides (PRACTICAL_SLOTS) follow; a hidden draft is not in byLang, so it joins when published.
    """
    if a.get('kind', 'destination') not in ('destination', 'destinations', 'itineraries', 'planning'):
        return ''
    live = data['byLang'].get(lang, {})
    picks = []
    for prefix in PLAN_PREFIXES:
        rows = [g for s, g in live.items() if slug_hit(prefix, s) and g.get('kind') == 'planning' and s != a['slug']]
        if len(rows) > 1 or (rows and prefix == 'where-to-stay-' and rows[0]['slug'] != prefix + data['slug']):
            rows = [g for g in rows if g['slug'][len(prefix):] in (a['slug'], a.get('region')) or g['slug'] in a['related']]
        picks.extend(rows[:1])
    seen = {g['slug'] for g in picks}
    for slot in PRACTICAL_SLOTS:
        rows = sorted((g for s, g in live.items() if any(slug_hit(x, s) for x in slot) and g.get('kind') == 'planning'
                       and s != a['slug'] and s not in seen), key=lambda g: g['slug'])
        picks.extend(rows[:2]); seen.update(g['slug'] for g in rows[:2])
    if not picks:
        return ''
    u = UI[lang]; title = u['planLinks'].replace('{country}', place_name(lang, data['slug']))
    items = ''.join(f'<li><a href="/{lang}/{data["slug"]}/{g["slug"]}/">{e(g["name"])}</a></li>' for g in picks)
    return f'<nav class="plan-links" aria-label="{e(title)}"><p class="kicker">{e(title)}</p><ul>{items}</ul></nav>'


SEASON_PREFIXES = ('cherry-blossom-', 'autumn-leaves-')


def festival_index():
    """Country -> its festival guides as (country, slug), in calendar order (2026-11-09).

    From the festival calendar's `guide` links (a row of country X that links a guide counts for X, so
    Vesak, Lunar New Year and Mid-Autumn are listed for every country that celebrates them), then the
    country's own cherry-blossom and autumn-leaves guides. The festivals-and-events overview is not listed:
    plan_links already links it.
    """
    idx = {}
    for r in sorted(CAL['rows'], key=lambda r: r['start']):
        g = r.get('guide')
        if g and '/' in g and not g.split('/', 1)[1].startswith('festivals-and-events-'):
            t = tuple(g.split('/', 1))
            if t not in idx.setdefault(r['country'], []):
                idx[r['country']].append(t)
    for c, data in COUNTRIES.items():
        for a in data['articles']:
            if a['slug'].startswith(SEASON_PREFIXES) and (c, a['slug']) not in idx.setdefault(c, []):
                idx[c].append((c, a['slug']))
    return idx


FESTIVALS = {}   # filled by generate(): festival_index()


def festival_links(lang, data, a):
    """On a country's festivals-and-events and best-time guides, and on each of its festival guides: the
    country's festival guides live in `lang` (2026-11-09: the link audit found Hari Raya, Vesak, Thaipusam,
    autumn leaves and others with 0-2 links from other guides)."""
    c, s = data['slug'], a['slug']
    rows = FESTIVALS.get(c, [])
    if not (s.startswith('festivals-and-events-') or (s.startswith('best-time-') and s not in MONTH_LINKS_HOLD) or (c, s) in rows):
        return ''
    picks = []
    for fc, fs in rows:
        cd = COUNTRIES.get(fc)
        if (fc, fs) != (c, s) and cd and (fc in PUBLIC_SLUGS or fc == c) and fs in cd['byLang'].get(lang, {}):
            picks.append((cd, cd['byLang'][lang][fs]))
    if not picks:
        return ''
    title = UI[lang]['festivalLinks'].replace('{country}', place_name(lang, c))
    items = ''.join(f'<li><a href="/{lang}/{cd["slug"]}/{g["slug"]}/">{e(g["name"])}</a></li>' for cd, g in picks)
    return f'<nav class="plan-links festival-links" aria-label="{e(title)}"><p class="kicker">{e(title)}</p><ul>{items}</ul></nav>'


def itinerary_index():
    """Guide -> itineraries that visit it, using map metadata or explicit English stops.

    A map point with indexGuide:false remains visible as a transport marker but does not
    count as a visit. Mapless plans use their stops metadata, never incidental body links.
    Expressly authored alternative day plans can be listed too. Related cards do not count.
    """
    idx = {}
    for c, data in COUNTRIES.items():
        for it in data['articles']:
            if it.get('kind') != 'itineraries':
                continue
            rm = data['routemaps'].get(it['slug'])
            seen = itinerary_stop_targets(it, rm)
            for t in dict.fromkeys(tuple(g.split('/', 1)) if '/' in g else (c, g) for g in seen):
                if t != (c, it['slug']):
                    idx.setdefault(t, []).append((c, it['slug']))
    for t, rows in idx.items():
        rows.sort(key=lambda r: (r[0] != t[0], r))
    return idx


ITINERARIES = {}   # filled by generate(): itinerary_index()


def itinerary_links(lang, data, a):
    """In-body links to the itineraries that pass through a destination guide's place (from ITINERARIES).

    A country's first-trip and trip-cost guides list that country's own itineraries, then the cross-border ones
    that stop at two or more of its guides. Itineraries already shown as related cards are left out.
    """
    kind = a.get('kind', 'destination')
    shown = {r if '/' in r else f'{data["slug"]}/{r}' for r in a['related'][:6]}
    if kind in ('destination', 'destinations'):
        rows, cap, title = ITINERARIES.get((data['slug'], a['slug']), []), 4, UI[lang]['itineraryLinks']
    elif kind == 'planning' and (a['slug'].startswith('first-trip-') or a['slug'].endswith('-trip-cost')):
        own = sorted((data['slug'], g['slug']) for g in data['articles'] if g.get('kind') == 'itineraries')
        hits = {}
        for (c, _), its in ITINERARIES.items():
            if c == data['slug']:
                for it in its:
                    if it[0] != c:
                        hits[it] = hits.get(it, 0) + 1
        rows = own + sorted(it for it, n in hits.items() if n >= 2)
        cap = 8; title = UI[lang]['itineraryCountry'].replace('{country}', place_name(lang, data['slug']))
    else:
        return ''
    picks = []
    for c, s in rows:
        cd = COUNTRIES.get(c)
        if cd and (c in PUBLIC_SLUGS or c == data['slug']) and s in cd['byLang'].get(lang, {}) and f'{c}/{s}' not in shown:
            picks.append((cd, cd['byLang'][lang][s]))
    if not picks:
        return ''
    items = ''.join(f'<li><a href="/{lang}/{cd["slug"]}/{g["slug"]}/">{e(g["name"])}</a></li>' for cd, g in picks[:cap])
    return f'<nav class="plan-links itinerary-links" aria-label="{e(title)}"><p class="kicker">{e(title)}</p><ul>{items}</ul></nav>'


def route_links(lang, data, a):
    """In-body links from a destination guide to the places travellers usually combine it with.

    `content/<country>/routes.json` maps a guide's slug to an ordered list of guides: a slug of the same
    country, or "country/slug" for the next stop across a border (Fukuoka -> Busan). A target that is not
    live in `lang` is skipped; a cross-border target shows its country after the name.
    """
    picks = []
    for r in data.get('routes', {}).get(a['slug'], []):
        cd, rs = (COUNTRIES.get(r.split('/', 1)[0]), r.split('/', 1)[1]) if '/' in r else (data, r)
        if cd and rs in cd['byLang'].get(lang, {}):
            picks.append((cd, cd['byLang'][lang][rs]))
    if not picks:
        return ''
    u = UI[lang]
    def label(cd, g):
        return e(g['name']) + ('' if cd is data else f' <span>· {e(place_name(lang, cd["slug"]))}</span>')
    items = ''.join(f'<li><a href="/{lang}/{cd["slug"]}/{g["slug"]}/">{label(cd, g)}</a></li>' for cd, g in picks)
    return f'<nav class="plan-links route-links" aria-label="{e(u["routeLinks"])}"><p class="kicker">{e(u["routeLinks"])}</p><ul>{items}</ul></nav>'


def route_map(lang, data, a):
    route = data['routemaps'].get(a['slug'])
    if not route:
        return ''

    def name_of(ref, code):
        cd, rs = (COUNTRIES.get(ref.split('/', 1)[0]), ref.split('/', 1)[1]) if '/' in ref else (data, ref)
        g = cd and (cd['byLang'].get(code, {}).get(rs) or (cd['bySlug'].get(rs) if code == 'en' else None))
        return g['name'] if g else None
    return routemap.render(route, data['slug'], lang, UI[lang], name_of)


def alert_guides(al):
    """The 'country/slug' guides an alert covers: "guides", or the older "country" + "slugs" pair."""
    return set(al.get('guides', [])) | {f'{al["country"]}/{s}' for s in al.get('slugs', [])}


def service_alerts(lang, country, slug):
    """Dated notices (site/alerts.json) for guides whose text does not reflect them yet. An alert may carry showFrom
    and showUntil (ISO dates, both inclusive): the page is built with it hidden outside that window and
    assets/site.js shows or hides it by the reader's date, so a notice prepared in advance appears on its day
    without a rebuild (the K-ETA, China and Mongolia waivers that end on 31 December 2026)."""
    out, today = '', date.today().isoformat()
    for al in ALERTS:
        if f'{country}/{slug}' not in alert_guides(al) or lang not in al['langs']:
            continue
        t = al['langs'][lang]
        src = ', '.join(ext(x['url'], e(x['label']) + ' ↗', lang=lang) for x in al['sources'])
        start, end = al.get('showFrom', ''), al.get('showUntil', '')
        if end and end < today:
            continue    # past its window at build time: leave it out of the page
        window = ''.join(f' data-{k}="{v}"' for k, v in (('show-from', start), ('show-until', end)) if v)
        hidden = ' hidden' if start and start > today else ''
        out += (f'<aside class="service-alert" role="note" data-pagefind-ignore{window}{hidden}><p class="kicker">{e(t["title"])}</p><p>{e(t["text"])}</p>'
                f'<p class="small">{e(t["sources"])}{colon(lang)} {src}</p></aside>')
    return out


def loc_nums(lang, text):
    """English-style grouped numbers (10,000) in a generated reader line, written in the language's own style."""
    return re.sub(r'(?<![\w.,])\d{1,3}(?:,\d{3})+(?:\.\d+)?(?![\w]|,\d)', lambda m: num_style(lang, m[0]), text)


def yours_row(lang, country):
    """The entry-table row's line for this language's own passports (site/entry-table.json rows[].yours), or None."""
    r = next((r for r in ENTRY['rows'] if r['country'] == country), None)
    return r and r.get('yours', {}).get(lang)


def yours_held(country, slug):
    """Guides on the hold list do not show the line under their answer until the date in readers.json yoursSkip."""
    sk = READERS['yoursSkip']
    return f'{country}/{slug}' in sk['slugs'] and date.today().isoformat() < sk['until']


def yours_box(lang, country, a):
    """Under the short answer of a country's entry guide: the entry rules for the reader's own passports."""
    y = yours_row(lang, country)
    if lang == 'en' or not y or a['slug'] != next((r['guide'] for r in ENTRY['rows'] if r['country'] == country), None) or yours_held(country, a['slug']):
        return ''
    r, u = READERS['ui'][lang], UI[lang]
    src = ', '.join(ext(x, e(urlparse(x).netloc.removeprefix('www.')) + ' ↗', lang=lang) for x in y['sources'])
    return (f'<aside class="entry-yours" role="note"><p class="kicker">{e(r["yoursLabel"])}</p><p>{e(loc_nums(lang, y["text"]))}</p>'
            f'<p class="small">{e(u["checked"])} <time datetime="{y["checkedOn"]}">{e(fmt_date(lang, y["checkedOn"]))}</time>'
            + (f' · {e(r["sources"])}{colon(lang)} {src}' if src else '') + '</p></aside>')


def round3(x):
    """Three significant figures, for a converted 'about' amount."""
    from decimal import Decimal, ROUND_HALF_UP
    x = Decimal(x)
    q = Decimal(10) ** max(0, x.adjusted() - 2)
    return int((x / q).quantize(Decimal('1'), rounding=ROUND_HALF_UP) * q)


def reader_budget(lang, country, a):
    """Under the short answer of a guide with an all-in total: the reader's own flight (not priced) and, for a trip-cost
    guide, the mid-range total in the reader's home currency at one dated ECB reference rate (site/readers.json ecb)."""
    rd = READERS['langs'].get(lang)
    en = COUNTRIES.get(country, {}).get('bySlug', {}).get(a['slug'])
    if lang == 'en' or not rd or not en:
        return ''
    cs = en.get('costSummary')
    london = 'London' in en['answer'] and re.search(r'flight', en['answer'], re.I)
    if not (cs or london):
        return ''
    from decimal import Decimal, ROUND_HALF_UP
    r = READERS['ui'][lang]
    out = []
    cur = rd['currency']
    if cs and cur != 'EUR':
        ecb = READERS['ecb']
        eur = Decimal(str(cs['midPerPerson'])) / Decimal(str(cs['eurRate']))
        eur10 = int((eur / 10).quantize(Decimal('1'), rounding=ROUND_HALF_UP) * 10)
        rate = ecb['perEur'][cur]
        out.append(r['budgetHome'].format(date=fmt_date(lang, ecb['date']), cur=cur, rate=num_style(lang, f'{rate:,}'),
                                          eur=num_style(lang, f'{eur10:,}'), amount=num_style(lang, f'{round3(eur10 * Decimal(str(rate))):,}')))
    if london:
        out.append(r['budgetFlight'].format(airport=rd['airport']['name'], iata=rd['airport']['iata']))
    return f'<p class="reader-budget small">{e(" ".join(out))}</p>'


def official_box(lang, country, a):
    """Official entry page and UK/German/French advice above the short answer of entry, health and safety guides,
    so readers check the current rules there (misinformation risk review, 2026-10-29)."""
    slug = a['slug']
    if not (slug.startswith(('entry-', 'health')) or 'safety' in slug):
        return ''
    t = UI[lang]['officialBox']
    entry = next((r['official'] for r in ENTRY['rows'] if r['country'] == country), None)
    adv = OFFICIAL['advisories'][country]
    first = [(entry, f'{t["entry"]} ({urlparse(entry).netloc.removeprefix("www.")})')] if entry else []
    advice = [(adv[k], t[k]) for k in ('uk', 'de', 'fr')]
    rd = READERS['langs'].get(lang, {}).get('ministry') if lang != 'en' else None
    if lang in ('de', 'fr'):   # the reader's own ministry is already one of the three: it moves to the top
        advice = [(adv[lang], t[lang])] + [x for k, x in zip(('uk', 'de', 'fr'), advice) if k != lang]
    elif rd and (rd['pages'].get(country) or rd.get('list')):
        r = READERS['ui'][lang]
        listed = country in rd.get('unverified', []) or not rd['pages'].get(country)
        own = rd['list'] if listed else rd['pages'][country]
        advice = [(own, (r['ownList'] if listed else r['own']).format(name=rd['name']))] + advice
    links = first + advice
    checked = a['review'].get('factCheckedOn') or a['modifiedAt']
    items = ''.join(f'<li>{ext(u, e(label) + " ↗", lang=lang)}</li>' for u, label in links)
    return (f'<aside class="official-box" role="note"><p class="kicker">{e(t["title"])}</p><p>{e(t["text"].replace("{date}", fmt_date(lang, checked)))}</p>'
            f'<ul>{items}</ul></aside>')


def answer_booking_allowed(a):
    """Rules section 9: one disclosed booking button after the answer box, in destination, stay, itinerary and trip-cost guides."""
    slug = a['slug']
    return a.get('kind') != 'planning' or slug.startswith('where-to-stay') or slug.endswith('-trip-cost')


def first_base(a):
    """The guide's first base: the first hotel of the first district (stay guides) or the first hotelBases entry."""
    bases = [b for b in a.get('hotelBases', []) if not b.get('officialBookingUrl')]
    if not bases:
        return None
    return bases[0]['hotels'][0] if bases[0].get('hotels') else bases[0]


def answer_booking(lang, country, a):
    if not a.get('answerBooking', True) or not answer_booking_allowed(a):   # on by default since 3 November 2026; false opts out
        return ''
    base = first_base(a)
    if not base:
        return ''
    u = UI[lang]
    # "Quick picks" (Yuki, 4 November 2026): the first district's named hotels by price band, else up to three
    # bases, plus the guide's first experience; the label above is the box's only disclosure (rules section 9).
    commercial = [b for b in a.get('hotelBases', []) if not b.get('officialBookingUrl')]
    if commercial[0].get('hotels'):
        picks = [(h, f'{e(u["hotelBands"].get(h.get("band"), u["hotelButton"]))}{colon(lang)} {e(h["name"])} ↗') for h in commercial[0]['hotels'][:3]]
    else:
        picks = [(b, f'{e(u["hotelButton"])}{colon(lang)} {e(b["name"])} ↗') for b in commercial[:3]]
    btns = ''.join(hotel_button(lang, country, a['slug'], b, k, label, 'answer') for k, (b, label) in enumerate(picks))
    offer = next(iter(a.get('offers', [])), None)
    if offer:
        btns += ext(viator_url(offer['url'], lang, country, a['slug'], offer['id'], 'answer'), f'{e(offer["title"])} ↗', 'button', True, lang)
    return (f'<aside class="answer-booking" aria-label="{e(u["advertising"])}" data-pagefind-ignore><p class="kicker">{e(u["advertising"])}</p>'
            f'<p class="answer-booking-title"><strong>{e(u["quickPicks"])}</strong></p><div class="booking-actions">{btns}</div></aside>')


TRIP_NEEDS = ('stay', 'tour', 'transfer', 'pass')


def trip_needs(lang, country, a, data):
    """Rules section 9: a planning guide's "What this trip needs" box, built only from the two affiliate partners.
    `stay` items carry `stay22` {address, checkin?, checkout?, hotelname?}; `tour`, `transfer` and `pass` items carry
    `viator`: the id of one of the guide's own offers, or a normalised https://www.viator.com/tours/ product URL.
    An item without its partner link is not rendered: no other partner, no plain or internal link in the box."""
    items = a.get('tripNeeds')
    if not items or a.get('kind') != 'planning':
        return ''
    u = UI[lang]; t = u['tripNeeds']; rows = []
    for k, it in enumerate(items):
        need = it.get('need'); link = ''
        if need == 'stay' and it.get('stay22'):
            st = it['stay22']
            link = ext(stay22_url(lang, country, a['slug'], 'hotel', st['address'], k, hotelname=st.get('hotelname'),
                                  checkin=st.get('checkin'), checkout=st.get('checkout'), placement='needs'),
                       f'{e(u["hotelButton"])} ↗', 'button', True, lang)
        elif need in ('tour', 'transfer', 'pass') and it.get('viator'):
            ref = it['viator']
            if ref.startswith('https://www.viator.com/tours/'):
                url, oid = ref, f'needs{k}'
            else:
                o = next((o for o in a.get('offers', []) if o['id'] == ref), None)
                url, oid = (o['url'], o['id']) if o else (None, None)
            if url:
                link = ext(viator_url(url, lang, country, a['slug'], oid, 'needs'), f'{e(u["offerDetails"])} ↗', 'button', True, lang)
        if link:
            rows.append(f'<li><strong>{e(t[need])}</strong> — {text(it["text"], lang)} {link}</li>')
    if not rows:
        return ''
    return (f'<aside class="trip-needs" id="trip-needs" data-pagefind-ignore><p class="kicker">{e(u["advertising"])}</p><h2>{e(t["title"])}</h2>'
            f'<ul>{"".join(rows)}</ul><p class="disclosure">{e(t["disclosure"])}</p></aside>')


# Itinerary pages (SC November 2026: the weakest format). The answer area of an itinerary shows a trip summary built
# only from what the guide already says (route map stops and nights, the cost section's headline total, its own
# section titles), and a "days at a glance" list moves to the top of the body as a day table. No text is added to
# the guides, so no content date changes.
DAY_BULLET = re.compile(r'\*\*(.+?)\*\*[:：\s]*(.*)', re.S)
DAY_PLAIN = re.compile(r'([^:：*]{2,30})[:：]\s+(.*)', re.S)   # "Day 1: text" without bold


def glance_info(en):
    """(day-table sections, the 'at a glance' section to move first or None, day-section span, cost section, total
    paragraph) from the English guide; translations share its section structure."""
    secs = en['sections']
    tables = set()
    for k, s in enumerate(secs):
        bs = s.get('bullets') or []
        if len(bs) >= (2 if re.search(r'\bat a glance\b', s.get('title', ''), re.I) else 3) and (all(re.match(r'\*\*Days? \w', b) for b in bs) or all(re.match(r'Days? [\d–-]+: ', b) for b in bs)) and max(len(b) for b in bs) <= 450:
            tables.add(k)
    move = next((k for k in tables if k > 1 and re.search(r'\bat a glance\b', secs[k]['title'], re.I)), None)
    days = [k for k, s in enumerate(secs) if re.match(r'Days? \w', s['title'])]
    span = list(range(days[0], days[-1] + 1)) if len(days) >= 2 else []
    cost = next((k for k, s in enumerate(secs) if re.search(r'\bcosts?\b|\bbudget\b', s['title'], re.I)), None)
    para = None
    if cost is not None:
        for j, p in enumerate(secs[cost]['paragraphs'][:2]):
            m = re.search(r'\*\*((?:A|a)bout [^*]*\d[^*]*)\*\*', p)
            if m:
                para = (j, m.group(1)); break
    return tables, move, span, cost, para


def digits(x):
    return re.sub(r'\D', '', x)


def day_table(s, lang):
    """A section whose bullets are all "**Day N — title:** text" as an ordered day table."""
    rows = []
    for b in s['bullets']:
        m = DAY_BULLET.fullmatch(b.strip()) or (None if '**' in b else DAY_PLAIN.fullmatch(b.strip()))
        if not m:
            return None
        label, rest = m.group(1).strip().rstrip(':：.').strip(), m.group(2).strip()
        parts = re.split(r'\s+[—–-]\s+|[:：]\s+', label, maxsplit=1)
        day, title = (parts[0], parts[1]) if len(parts) == 2 and len(parts[0]) <= 24 else (label, '')
        rows.append(f'<li><span class="day-n">{text(day, lang)}</span><div><p class="day-title">{text(title, lang) if title else ""}</p>'
                    f'<p>{text(rest, lang)}</p></div></li>' if title else
                    f'<li><span class="day-n">{text(day, lang)}</span><div><p>{text(rest, lang)}</p></div></li>')
    return f'<ol class="day-table">{"".join(rows)}</ol>'


def route_stays(route):
    """[(stop, nights)] in the order the trip sleeps there. A base visited twice ("nights": [2, 2]) is placed by the
    order of the map's legs; when the legs do not account for every stay, or a stop has no nights, None (the summary
    then keeps the guide's own "Where to stay" text)."""
    if not route or len(route.get('stops', [])) < 2 or not all(s.get('nights') for s in route['stops']):
        return None
    places = {s['id']: s for s in route['stops']}
    if not any(isinstance(s['nights'], list) for s in route['stops']):
        return [(s, s['nights']) for s in route['stops']]
    visits = []
    for leg in route.get('legs', []):
        if leg.get('daytrip'):
            continue
        ends = [x for x in (leg['path'][0], leg['path'][-1]) if isinstance(x, str)]
        for x in ends:
            if x in places and (not visits or visits[-1] != x):
                visits.append(x)
    stays, used = [], {}
    for x in visits:
        n = places[x]['nights']; n = n if isinstance(n, list) else [n]
        k = used.get(x, 0)
        if k >= len(n):
            continue
        stays.append((places[x], n[k])); used[x] = k + 1
    full = all(used.get(i, 0) == (len(s['nights']) if isinstance(s['nights'], list) else 1) for i, s in places.items())
    return stays if full and len(stays) >= 2 else None


def trip_summary(lang, data, a, info):
    """The facts block of an itinerary: suggested time, route with nights (or where to stay), all-in total, season and
    links to the day sections."""
    u = UI[lang]; en = data['bySlug'].get(a['slug']) or a
    tables, move, span, cost, para = info
    rows = [(u['recommendedTime'], e(a['duration']))]
    route = data['routemaps'].get(a['slug'])
    stops = route_stays(route)
    if stops:
        def name_of(ref, code):
            cd, rs = (COUNTRIES.get(ref.split('/', 1)[0]), ref.split('/', 1)[1]) if '/' in ref else (data, ref)
            g = cd and (cd['byLang'].get(code, {}).get(rs) or (cd['bySlug'].get(rs) if code == 'en' else None))
            return g['name'] if g else None
        legs = [f'<li><strong>{e(routemap.stop_name(s, data["slug"], lang, name_of))}</strong> <span>{e(routemap.nights_text(u, lang, n))}</span></li>' for s, n in stops]
        rows.append((u['tripRoute'], f'<ol class="trip-route">{"".join(legs)}</ol>'))
    else:
        rows.append((u['base'], e(a['base'])))
    if para is not None:
        j, en_total = para
        tr = a['sections'][cost]['paragraphs'][j] if j < len(a['sections'][cost]['paragraphs']) else ''
        m = next((x for x in re.findall(r'\*\*([^*]*\d[^*]*)\*\*', tr) if digits(x)[:4] == digits(en_total)[:4]), None)
        if m:
            total = m.strip().rstrip(',.;:')
            rows.append((u['tripBudget'], f'{text(total[:1].upper() + total[1:], lang)} <a class="trip-more" href="#section-{cost + 1}">{e(u["tripBudgetLink"])} ↓</a>'))
    rows.append((u['season'], e(a['season'])))
    if move is not None:
        rows.append((u['tripDays'], f'<a href="#section-{move + 1}">{e(a["sections"][move]["title"])} ↓</a>'))
    elif span:
        items = []
        for k in span:
            t = a['sections'][k]['title']
            head, sep, tail = t.partition(':')
            label = f'<strong>{e(head)}</strong>{e(sep + tail)}' if sep and len(head) <= 40 else e(t)
            items.append(f'<li><a href="#section-{k + 1}">{label}</a></li>')
        rows.append((u['tripDays'], f'<ol class="trip-days">{"".join(items)}</ol>'))
    return '<dl class="facts trip-summary">' + ''.join(f'<div><dt>{e(k)}</dt><dd>{v}</dd></div>' for k, v in rows) + '</dl>'


def article_page(lang, data, a):
    u = UI[lang]; country = data['slug']; d = LANGS[lang]
    cname = place_name(lang, country)
    path = f'/{lang}/{country}/{a["slug"]}/'
    photos = [photo_text(data, pid, a) for pid in a['photos']]
    hero, rest = photos[0], photos[1:]
    food_photo = next((p for p in rest if p.get('category') == 'food'), None) if a.get('food') else None
    inline = [p for p in rest if p is not food_photo]
    n = len(a['sections'])
    offers_by_section = {}
    for o in a.get('offers', []):
        offers_by_section.setdefault(o.get('section', min(2, n - 1)), []).append(o)
    slots = {}
    for j, p in enumerate(inline):
        slots.setdefault(min(n - 1, 1 + (j * (n - 1)) // max(1, len(inline))), []).append(p)
    region = next((r for r in data['metas'][lang].get('regions', []) if r['slug'] == a['region']), None)
    kind_name = next((x['name'] for x in data['metas'][lang].get('sections', []) if x['slug'] == a.get('kind') and a.get('kind') != 'destinations'), '')
    words = strip_valid_links(' '.join([a['intro'], a['answer']] + [p for s in a['sections'] for p in s['paragraphs'] + s.get('bullets', [])] + [f['description'] for f in a.get('food', [])] + [f['a'] for f in a['faqs']]))
    minutes = max(3, round(len(words.split()) / 200))
    # Two dates, kept apart: modifiedAt is the last edit a reader can see (text, a travel note), factCheckedOn
    # the last check of prices, hours and rules against the sources. An edit does not move the check date.
    modified = shown_modified(a)
    date_label = fmt_date(lang, modified)
    checked_on = a['review'].get('factCheckedOn')
    checked_html = f'<span>{e(u["factsChecked"])} <time datetime="{checked_on}">{e(fmt_date(lang, checked_on))}</time></span>' if checked_on else ''

    # practical guides put a key point, not a duration or a hotel area, in the three facts
    fact_labels = COMPARE['practicalFacts'][lang] if a.get('kind') == 'planning' and lang in COMPARE['practicalFacts'] else (u['recommendedTime'], u['base'], u['season'])

    def district_hotels(b, k):
        """A district of a where-to-stay guide with its named hotels, one per price band (rules section 9)."""
        bands = u['hotelBands']
        rows = ''.join(
            f'<li class="named-hotel"><p><span class="hotel-band">{e(bands[h["band"]])}</span> <strong>{e(h["name"])}</strong></p>'   # the street address only feeds the Stay22 search (review 11/5)
            + (f'<p>{text(h["note"], lang)}</p>' if h.get('note') else '') + (f'<p class="small">{text(h["rate"], lang)}</p>' if h.get('rate') else '')
            + hotel_button(lang, country, a['slug'], h, k * 10 + j, f'{e(u["hotelButton"])}{colon(lang)} {e(h["name"])} ↗') + '</li>'
            for j, h in enumerate(b['hotels']))
        return (f'<li class="district"><strong>{e(b["name"])}</strong>' + (f' — {text(b["note"], lang)}' if b.get('note') else '')
                + f'<ul class="district-hotels">{rows}</ul></li>')

    def stay_block():
        bases = a['hotelBases']
        official = [b for b in bases if b.get('officialBookingUrl')]
        commercial = [b for b in bases if not b.get('officialBookingUrl')]
        blocks = []
        if official:
            notes = ''.join(f'<li><strong>{e(b["name"])}</strong> — {text(b["note"], lang)}</li>' for b in official if b.get('note'))
            buttons = ''.join(ext(b['officialBookingUrl'], f'{e(u["officialLink"])}{colon(lang)} {e(b["name"])} ↗', 'button', lang=lang) for b in official)
            blocks.append(f'<aside class="booking-box official-booking" id="accommodation" data-pagefind-ignore><p class="kicker">{e(u["officialLink"])}</p>'
                          f'<h2>{e(" / ".join(b["name"] for b in official))}</h2>'
                          + (f'<ul class="base-notes">{notes}</ul>' if notes else '')
                          + f'<div class="booking-actions">{buttons}</div></aside>')
        if commercial:
            places = ' / '.join(b['name'] for b in commercial)
            plain = [b for b in commercial if not b.get('hotels')]
            buttons = ''.join(hotel_button(lang, country, a['slug'], b, k, f'{e(u["hotelButton"])}{colon(lang)} {e(b["name"])} ↗') for k, b in enumerate(commercial) if not b.get('hotels'))
            notes = ''.join(f'<li><strong>{e(b["name"])}</strong> — {text(b["note"], lang)}</li>' for b in plain if b.get('note'))
            notes += ''.join(district_hotels(b, k) for k, b in enumerate(commercial) if b.get('hotels'))
            profile = (a.get('stayText') or u['profiles'][a.get('stayProfile', 'city')]).replace('{places}', places)
            block_id = '' if official else ' id="accommodation"'
            blocks.append(f'<aside class="booking-box"{block_id} data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · Stay22</p><h2>{e(u["hotelTitle"])}</h2>'
                          f'<p>{e(profile)}</p>' + (f'<ul class="base-notes">{notes}</ul>' if notes else '') 
                          + (f'<div class="booking-actions">{buttons}</div>' if buttons else '') + f'<p class="small">{e(u["hotelCheck"])}</p></aside>')
        return ''.join(blocks)

    def flight_block():
        ap = a['airport']
        gateway = ap.get('mode') == 'gateway'
        msg = u['flightGateway' if gateway else 'flight'].replace('{airport}', ap['name']).replace('{iata}', ap['iata'])
        onward = f'<p>{text(ap["onward"], lang)}</p>' if ap.get('onward') else ''
        btn = ext(stay22_url(lang, country, a['slug'], 'flight', ap['address'], 0, ap['iata']), f'{e(u["flightButton"])}{colon(lang)} {e(ap["name"])} ({e(ap["iata"])}) ↗', 'button', True, lang)
        alternative = ''
        if gateway and ap.get('alternative'):
            alt = ap['alternative']
            alt_btn = ext(stay22_url(lang, country, a['slug'], 'flight', alt['address'], 0, alt['iata']), f'{e(u["flightButton"])}{colon(lang)} {e(alt["name"])} ({e(alt["iata"])}) ↗', 'button airport-alternative-button', True, lang)
            alternative = (f'<div class="airport-alternative"><p class="small"><strong>{e(u["flightAlternative"])}{colon(lang)} {e(alt["name"])} ({e(alt["iata"])})</strong></p>'
                           f'<p class="small">{text(alt["note"], lang)}</p><div class="booking-actions">{alt_btn}</div></div>')
        return (f'<aside class="booking-box" id="arrival" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · Stay22</p><h2>{e(u["flightTitle"])}</h2><p>{e(msg)}</p>{onward}'
                f'<div class="booking-actions">{btn}</div>{alternative}<p class="small">{e(u["flightCheck"])}</p></aside>')

    def food_block():
        items = ''.join(
            f'<div class="food-item"><span class="food-number">{k+1:02d}</span><div><h3>{e(f["name"])}</h3><p>{text(f["description"], lang)}</p>'
            + ('<dl>' + (f'<div><dt>{e(u["where"])}</dt><dd>{text(f["whereToLook"], lang)}</dd></div>' if f.get('whereToLook') else '') + (f'<div><dt>{e(u["mealPlan"])}</dt><dd>{text(f["mealPlan"], lang)}</dd></div>' if f.get('mealPlan') else '') + '</dl>' if f.get('whereToLook') or f.get('mealPlan') else '')
            + (f'<p class="food-note">{text(f["caution"], lang)}</p>' if f.get('caution') else '') + '</div></div>' for k, f in enumerate(a.get('food', [])))
        return (f'<section id="food" class="food-section"><h2>{e(u["foodHeading"])}</h2>'
                + (figure(country, food_photo, lang=lang) if food_photo else '') + f'<div class="food-list">{items}</div></section>')

    en_guide = data['bySlug'].get(a['slug']) or a
    country_en = LANGS['en']['countries'][SLUGS.index(country)] if country in SLUGS else ''

    en_offer_url = {o.get('id'): o.get('url', '') for o in en_guide.get('offers') or []}

    def offers_block(offers, block_id):
        # GetYourGuide and Klook sit under Viator's cards: one search for the guide's place. A destination guide with a
        # one-place name searches that name; otherwise (itineraries, practical guides, compound names such as "Beppu and
        # Yufuin") the city of the block's first Viator product, so a Kyoto tour in "Japan in 10 days" searches Kyoto,
        # not Japan (affiliate-fit audit, November 2026). `searchQuery` on the English guide overrides both.
        name = en_guide.get('name') or ''
        if en_guide.get('kind') == 'destination' and name and not re.search(r' and |,|\(| in ', name):
            place = name
        else:
            place = viator_city(en_offer_url.get(offers[0].get('id')) or offers[0].get('url', '')) if offers else ''
            place = place or country_en
        city = re.match(r'(?:where-to-stay|day-trips-from)-(.+)$', a['slug'])   # a stay guide for one city searches that city
        if city and city.group(1) != country:
            place = city.group(1).replace('-', ' ').title()
        if en_guide.get('searchQuery'):
            place = en_guide['searchQuery']
        query = place if not country_en or country_en.lower() in place.lower() else f'{place}, {country_en}'
        query = query.replace('’', "'")   # partner search boxes match Xi'an, not the typographic Xi’an
        gyg = ext(gyg_url(query, lang, country, a['slug'], block_id.rsplit('-', 1)[-1] if block_id != 'experiences' else '1'),
                  f'{e(u["gygButton"])} ↗', 'button', True, lang)
        klook = ext(klook_url(query, lang), f'{e(u["klookButton"])} ↗', 'button', True, lang)
        rows = []
        for o in offers:
            label = u['offerBrowse'] if o['type'] == 'collection' else u['offerDetails']
            rows.append(f'<div class="offer"><div><span class="offer-place">{e(o["location"])}</span><h3>{e(o["title"])}</h3><p>{text(o["fit"], lang)}</p></div>'
                        + ext(viator_url(o['url'], lang, country, a['slug'], o['id'], 'contextual'), f'{e(label)}<span class="sr-only">: {e(o["title"])}</span> ↗', 'button', True, lang) + '</div>')
        return (f'<aside class="offers-box" id="{block_id}" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · Viator · GetYourGuide · Klook</p><h2>{e(u["offerTitle"])}</h2>'
                + ''.join(rows) + f'<div class="booking-actions">{gyg}{klook}</div><p class="small">{e(u["offerCheck"])}</p></aside>')

    def travel_note():
        # A contributor's first-hand note (experience.by; the founder's diary by default), with their own photo when there is one.
        x = a['experience']
        who = note_author(x)
        y, m = x['visited'].split('-')
        month = MONTHS[lang].split()[int(m) - 1]
        when = f'{y}. {month}' if lang == 'hu' else f'{month} {y}'
        img = ''
        if x.get('photo'):
            ph = x['photo']
            img = (f'<figure><img src="{photo_src(country, ph["id"])}" srcset="{photo_srcset(country, ph)}" '
                   f'sizes="(max-width: 760px) 100vw, 320px" width="{ph["width"]}" height="{ph["height"]}" alt="{e(x["alt"])}" loading="lazy" decoding="async"></figure>')
        kicker = u['noteKicker'] if who.get('founder') else CONTRIB['page'][lang]['noteKicker']
        return (f'<aside class="travel-note">{img}<div><p class="kicker">{e(kicker)} · {e(when)}</p><p>{text(x["text"], lang)}</p>'
                + f'<p class="small note-by"><a href="/{lang}/contributors/#{who["id"]}">{e(who["name"])}</a> · {e(person_lead(who, lang))}'
                + (f' · {e(note_photo_credit(x, lang))}' if img else '') + '</p></div></aside>')

    def pick_box():
        # "MenaVela pick" (Yuki, 18 November 2026): one place the founder knows and recommends in their own words, with
        # their photos and a disclosed Stay22 link to the property's own Booking.com page. Not a paid placement.
        x = a['pick']
        who = FOUNDER
        imgs = ''.join(f'<figure><img src="{photo_src(country, ph["id"])}" srcset="{photo_srcset(country, ph)}" '
                       f'sizes="(max-width: 760px) 100vw, 320px" width="{ph["width"]}" height="{ph["height"]}" alt="{e(ph["alt"])}" loading="lazy" decoding="async"></figure>'
                       for ph in x.get('photos', []))
        btn = ext(stay22_url(lang, country, a['slug'], 'hotel', x['address'], 0, hotelname=x['name'], link=x.get('link'), placement='pick'),
                  f'{e(u["hotelButton"])}{colon(lang)} {e(x["name"])} ↗', 'button', True, lang)
        body = ''.join(f'<p>{text(p, lang)}</p>' for p in x['paragraphs'])
        return (f'<aside class="travel-note pick-box" id="menavela-pick">' + (f'<div class="pick-photos">{imgs}</div>' if imgs else '')
                + f'<div><p class="kicker">{e(u["pickKicker"])}</p><h3>{e(x["title"])}</h3>{body}'
                + f'<p class="small note-by"><a href="/{lang}/contributors/#{who["id"]}">{e(who["name"])}</a> · {e(person_lead(who, lang))}'
                + (f' · {e(u["notePhoto"])}' if imgs else '') + '</p>'
                + f'<div class="booking-actions" data-pagefind-ignore>{btn}</div><p class="small" data-pagefind-ignore>{e(u["advertising"])} · Stay22. {e(u["hotelCheck"])}</p></div></aside>')

    parts, toc = [], []
    note_at = min(a['experience']['section'], 2, n - 1) if a.get('experience') else None   # first-hand notes build trust: never later than the third section

    def guide_name(ref, code):   # as in route_map(): a guide's name in `code`, for area map labels
        cd, rs = (COUNTRIES.get(ref.split('/', 1)[0]), ref.split('/', 1)[1]) if '/' in ref else (data, ref)
        g = cd and (cd['byLang'].get(code, {}).get(rs) or (cd['bySlug'].get(rs) if code == 'en' else None))
        return g['name'] if g else None
    area_maps = areamap.figures(country, a['slug'], lang, u, guide_name)   # content/<country>/areamaps/<slug>.json
    klook_at = {}
    for it in KLOOK['items']:
        if it['guide'] == f"{country}/{a['slug']}":
            klook_at.setdefault(min(it['section'], n - 1), []).append(it)

    go_at = {}
    for it in TWELVEGO['items']:
        if it['guide'] == f"{country}/{a['slug']}":
            go_at.setdefault(min(it['section'], n - 1), []).extend(it['routes'])

    def twelvego_box(routes):
        buttons = ''.join(ext(twelvego_url(r['from'], r['to'], lang), f'{e(u["twelveGoRoute"].replace("{from}", r["from"]).replace("{to}", r["to"]))} ↗', 'button', True, lang) for r in routes[:2])
        return f'<aside class="booking-box twelvego-box" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · 12Go</p><div class="booking-actions">{buttons}</div></aside>'

    def klook_box(items):
        def label(it):   # an eSIM names the country in the reader's language; a ticket keeps the product's own name
            if it.get('kind') == 'esim':
                return u['klookEsim'].replace('{country}', LANGS[lang]['countries'][SLUGS.index(country)])
            return u['klookTickets'].replace('{item}', it['item'])
        out = ''
        kl = [it for it in items if it.get('partner', 'klook') == 'klook']
        gy = [it for it in items if it.get('partner') == 'gyg']
        if kl:
            buttons = ''.join(ext(klook_url(it['item'], lang), f'{e(label(it))} ↗', 'button', True, lang) for it in kl)
            out += f'<aside class="booking-box klook-box" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · Klook</p><div class="booking-actions">{buttons}</div></aside>'
        if gy:   # a GetYourGuide search for the tour the section describes (campaign placement "section")
            buttons = ''.join(ext(gyg_url(it['item'], lang, country, a['slug'], str(j + 1), 'section'), f'{e(u["gygItem"].replace("{item}", it["item"]))} ↗', 'button', True, lang) for j, it in enumerate(gy))
            out += f'<aside class="booking-box gyg-box" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · GetYourGuide</p><div class="booking-actions">{buttons}</div></aside>'
        return out
    offer_number = 0
    # positions come from the English guide, so they apply only while the page has the same sections
    same = len(en_guide['sections']) == n and a.get('kind') == 'itineraries'
    itin = glance_info(en_guide) if same else (set(), None, [], None, None)
    for k, s in enumerate(a['sections']):
        body = ''.join(section_paragraph(p, lang) for p in s['paragraphs'])
        table = day_table(s, lang) if k in itin[0] and len(s.get('bullets') or []) == len(en_guide['sections'][k]['bullets']) else None
        if table:
            body += table
        elif s.get('bullets'):
            body += '<ul>' + ''.join(f'<li>{text(b, lang)}</li>' for b in s['bullets']) + '</ul>'
        if s.get('asOf'):   # rules section 5: the check date of the section's prices and times, formatted per language
            body += f'<p class="section-checked small">{e(u["sectionChecked"].replace("{date}", fmt_date(lang, s["asOf"])))}</p>'
        html_k = f'<section id="section-{k+1}"' + (' class="day-plan"' if table else '') + f'><h2>{e(s["title"])}</h2>{body}</section>'
        if k == itin[1]:   # the days at a glance open the body; its photos and boxes stay where they were
            parts.insert(0, html_k); toc.insert(0, (f'section-{k+1}', s['title']))
        else:
            parts.append(html_k); toc.append((f'section-{k+1}', s['title']))
        parts.extend(area_maps.get(k, []))
        if k == note_at:
            parts.append(travel_note())
        if a.get('pick') and k == min(a['pick']['section'], n - 1):
            parts.append(pick_box())
        parts.extend(figure(country, p, lang=lang) for p in slots.get(k, []))
        if k == 0 and (box := first_nights_box(lang, country, a)):   # entry, first-trip, best-time, money and payment guides (stay-boxes.json)
            parts.append(box)
        if k == min(a.get('staySection', 0), n - 1) and a.get('hotelBases'):   # after the section about where to sleep; practical guides (entry, SIM, money...) carry no hotel box
            parts.append(stay_block())
        if k == min(a.get('foodSection', 1), n - 1) and a.get('food'):   # nor a food section; foodSection moves it (e.g. to the end)
            parts.append(food_block()); toc.append(('food', u['foodHeading']))
        if k in klook_at:   # site/klook.json: the ticket the section tells the reader to buy
            parts.append(klook_box(klook_at[k]))
        if k in go_at:   # site/twelvego.json: the journey the section describes
            parts.append(twelvego_box(go_at[k]))
        if k in offers_by_section:
            offer_number += 1
            block_id = 'experiences' if offer_number == 1 else f'experiences-{offer_number}'
            parts.append(offers_block(offers_by_section[k], block_id))
    # Rules section 9 (Yuki, 4 November 2026): the flight box only where the guide covers arrival.
    if a.get('airport') and (a.get('kind') in ('destination', 'itineraries') or a['slug'].startswith('first-trip-')):
        parts.append(flight_block())
    parts.append(route_links(lang, data, a))
    parts.append(itinerary_links(lang, data, a))
    parts.append(plan_links(lang, data, a))
    parts.append(festival_links(lang, data, a))
    parts.append(month_links(lang, data, a))
    parts.append(f'<section id="questions" class="faq"><h2>{e(u["questions"])}</h2>' + ''.join(f'<div><h3>{e(f["q"])}</h3><p>{text(f["a"], lang)}</p></div>' for f in a['faqs']) + '</section>')
    def src_url(x):   # a Viator page cited as a source is a plain reference (no tracking), flagged as commercial
        return x.split('?')[0] if x.startswith('https://www.viator.com/') else x
    src_items = ''.join(f'<li>{ext(src_url(s["url"]), e(s["label"]) + " ↗", sponsored=s["url"].startswith("https://www.viator.com/"), lang=lang)}<span class="source-meta">' + (f'{e(u["supports"])}{colon(lang)} {e(body_dates(s["supports"], lang))}' if s.get('supports') else '') + (f' · {e(u["checked"])} {e(fmt_date(lang, s["checkedOn"]))}' if s.get('checkedOn') else (f' · {e(u["officialLink"])}' if s.get('supports') else '')) + '</span></li>' for s in a['sources'])
    # Sources and photo credits are collapsed by default; the advice line stays visible (Yuki, 2026-10-30).
    sources_html = (f'<section id="sources" class="sources" data-pagefind-ignore><details class="refs"><summary><h2>{e(u["sourcesTitle"])}</h2><span class="refs-count">({len(a["sources"])})</span></summary>'
                    f'<ul>{src_items}</ul><p><a href="/{lang}/editorial-policy/">{e(u["editorial"])} →</a></p></details>'
                    f'<p class="sources-advice">{e(u["sourcesIntro"])} {e(date_label)}{'' if date_label.endswith('.') else '.'} {e(u["sourcesAdvice"])}' + (f' {e(u["sourcesLanguage"])}' if u.get('sourcesLanguage') else '') + '</p></section>')
    # The contents list names the guide's own chapters only: booking boxes (stay, experiences, flight) keep their ids but
    # are not listed (design review, November 2026).
    toc += [('questions', u['questions']), ('sources', u['sourcesTitle'])]
    # No closing Viator box: it repeated the first experience of the Viator box above (2026-10-29 review). 'cta' is kept in the data.
    credits = ''.join(
        f'<li id="credit-{e(p["id"])}"><p>{e(p.get("caption") or p["alt"])}</p><p>{e(u["photo"])}{colon(lang)} {ext(p.get("authorUrl") or p["source"], e(p["author"]), lang=lang)} · {ext(p["licenseUrl"], e(p["license"]), lang=lang)}</p>'
        f'<p>{e(u["changes"])}{colon(lang)} {e(photo_changes(p["changes"], lang))} · {ext(p["source"], e(u["originalPhoto"]) + " ↗", lang=lang)}</p></li>' for p in photos)
    if a.get('experience', {}).get('photo'):
        credits += f'<li><p>{e(a["experience"]["alt"])}</p><p>{e(note_photo_credit(a["experience"], lang))}</p></li>'
    for ph in a.get('pick', {}).get('photos', []):
        credits += f'<li><p>{e(ph["alt"])}</p><p>{e(u["notePhoto"])}</p></li>'
    credit_count = len(photos) + bool(a.get('experience', {}).get('photo')) + len(a.get('pick', {}).get('photos', []))
    # `related` holds slugs of the same country, or "country/slug" for a guide in another country
    # (a cross-border route); a guide that is not live in this language is skipped.
    related = []
    for r in a['related']:
        cd, rs = (COUNTRIES.get(r.split('/', 1)[0]), r.split('/', 1)[1]) if '/' in r else (data, r)
        if cd and rs in cd['byLang'].get(lang, {}):
            related.append((cd, cd['byLang'][lang][rs]))
    # The related cards come right after the guide body, before the sources and photo credits (Yuki, 2026-10-29).
    rel_html = f'<section class="related" data-pagefind-ignore><div class="section-heading"><h2>{e(u["related"])}</h2></div><div class="guide-grid">{"".join(article_card(lang, cd, r) for cd, r in related[:6])}</div></section>' if related else ''
    # Above the title: only what the breadcrumb does not already say (the section, or a province that differs from the place).
    crumb_names = {cname, a['name']} | ({region['name']} if region else set())
    kicker = kind_name or next((x for x in [a.get('province', '')] if x and x not in crumb_names), '')
    kicker_html = f'<p class="kicker">{e(kicker)}</p>' if kicker else ''
    lat, lon = (a['coordinates'][1], a['coordinates'][0]) if a.get('coordinates') else (None, None)
    maps = f'https://www.google.com/maps/search/?api=1&query={lat},{lon}' if lat is not None else ''
    toc_html = ''.join(f'<a href="#{k}">{e(t)}</a>' for k, t in toc)
    fact_cls = lambda v: ' class="fact-short"' if len(v) <= 14 else ''   # "1–2 nights" reads as a figure, not a sentence

    # Everything between the title and the first chapter, starting with the short answer (it used to sit two screens down on
    # a phone; a dated service notice still goes first). On wide screens it shares the text column with the body, beside the
    # contents list; on narrow ones it comes first, then the folded contents list, then the body (design review, November 2026).
    lead = (
            service_alerts(lang, country, a['slug']) +
            f'<div class="short-answer"><p class="kicker">{e(u["shortAnswer"])}</p><p>{text(a["answer"], lang)}</p>{reader_budget(lang, country, a)}</div>'
            + figure(country, hero, True, 'guide-hero', lang)
            + (trip_summary(lang, data, a, itin) if a.get('kind') == 'itineraries' else
               '<dl class="facts">' + ''.join(f'<div><dt>{e(k)}</dt><dd{fact_cls(v)}>{e(v)}</dd></div>' for k, v in zip(fact_labels, (a['duration'], a['base'], a['season']))) + '</dl>')
            + official_box(lang, country, a)
            + yours_box(lang, country, a)
            + answer_booking(lang, country, a) + trip_needs(lang, country, a, data)
            + (f'<p class="cal-article-link"><a href="/{lang}/{CAL["path"]}/">{e(CAL["langs"][lang]["articleLink"])} →</a></p>'
               if a['slug'].startswith('festivals-and-events-') and lang in cal_langs() else '')
            + (f'<p class="cal-article-link"><a href="/{lang}/{ENTRY["path"]}/">{e(ENTRY["langs"][lang]["articleLink"])} →</a></p>'
               if a['slug'] == next((r['guide'] for r in ENTRY['rows'] if r['country'] == country), None) and lang in entry_langs() else '')
            + event_stays_box(lang, country, a)
            + route_map(lang, data, a))
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><a href="/{lang}/{country}/">{e(cname)}</a><span>/</span>'
            + (f'<a href="{region_href(lang, country, region["slug"])}">{e(region["name"])}</a><span>/</span>' if region else '') + f'<span>{e(a["name"])}</span></nav>'
            f'<article class="guide" data-pagefind-body><header class="guide-heading">{kicker_html}<h1 data-pagefind-weight="10"{search_alias(lang, a)}>{e(a["title"])}</h1><p class="guide-intro">{text(a["intro"], lang)}</p>'
            f'<div class="byline"><a href="/{lang}/editorial-policy/">{e(u["byline"])}</a><span>{e(u["updated"])} <time datetime="{modified}">{e(date_label)}</time></span>{checked_html}<span>{minutes} {e(u["readingTime"])}</span></div></header>'
            # The contents list is a <details>: open in the side column on wide screens, folded by assets/site.js on narrow ones
            # (without the script it stays open). The floating link back to it sits outside, or a folded list would hide it.
            f'<div class="guide-layout"><details class="toc" id="contents" open data-pagefind-ignore><summary>{e(u["contents"])}</summary><nav aria-label="{e(u["contents"])}">{toc_html}</nav>{ext(maps, e(u["locate"]) + " ↗", "map-link", lang=lang) if maps else ""}</details>'
            f'<div class="guide-lead">{lead}</div><div class="guide-body">{"".join(parts)}</div></div><a class="to-contents" href="#contents">↑ {e(u["contents"])}</a>{rel_html}'
            f'<div class="guide-refs">{sources_html}'
            f'<section id="photo-credits" class="photo-credits" data-pagefind-ignore><details class="refs"><summary><h2>{e(u["credits"])}</h2><span class="refs-count">({credit_count})</span></summary><ul>{credits}</ul></details></section></div></article>')

    url = ORIGIN + path
    # BreadcrumbList (2026-11-12 SEO audit D-4, D-5): country > guide. The visible trail keeps MenaVela and the region,
    # but the markup leaves out the site name (search results already show the domain, so it read
    # "menavela.com > MenaVela > Cambodia") and the region hub, which is noindex since 2026-11-11.
    crumbs = [(cname, f'/{lang}/{country}/'), (a['name'], path)]
    jsonld = [
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': k + 1, 'name': nme, 'item': ORIGIN + p} for k, (nme, p) in enumerate(crumbs)]},
        {'@context': 'https://schema.org', '@type': 'Article', '@id': url + '#article', 'headline': a['title'], 'description': a['description'], 'inLanguage': LANGTAG.get(lang, lang),
         'datePublished': a['publishedAt'], 'dateModified': modified,
         'mainEntityOfPage': {'@type': 'WebPage', '@id': url, **({'lastReviewed': checked_on} if checked_on else {})}, 'image': [image_object(country, p) for p in photos],
         # Written by AI (Claude, Codex) and published by tsam Inc. (2026-11-02 review, item 7); the byline says the same.
         'author': {'@type': 'Organization', 'logo': {'@type': 'ImageObject', 'url': ORIGIN + '/assets/logo-512.png', 'width': 512, 'height': 512}, 'name': 'MenaVela', 'description': u['byline'], 'url': f'{ORIGIN}/{lang}/editorial-policy/'},
         'publisher': {'@type': 'Organization', '@id': f'{ORIGIN}/#organization', 'logo': {'@type': 'ImageObject', 'url': ORIGIN + '/assets/logo-512.png', 'width': 512, 'height': 512}, 'name': 'MenaVela', 'url': f'{ORIGIN}/',
                       'parentOrganization': {'@type': 'Organization', 'name': FOUNDER['worksFor']['name'], 'url': FOUNDER['worksFor']['url']}},
         **({'about': {'@type': 'Place', 'name': f'{a["name"]}, {cname}', 'geo': {'@type': 'GeoCoordinates', 'latitude': lat, 'longitude': lon}}} if a.get('coordinates') else {}),
         'citation': [s['url'] for s in a['sources']]},
    ]
    # FAQPage for the questions section: Google shows FAQ rich results only for a few sites, but AI search reads it (2026-10-29 review).
    plain = lambda x: body_dates(strip_valid_links(x), lang).replace('**', '')
    if a['faqs']:
        jsonld.append({'@context': 'https://schema.org', '@type': 'FAQPage', '@id': url + '#questions', 'inLanguage': LANGTAG.get(lang, lang),
                       'mainEntity': [{'@type': 'Question', 'name': plain(f['q']), 'acceptedAnswer': {'@type': 'Answer', 'text': plain(f['a'])}} for f in a['faqs']]})
    # Event markup for the attendable calendar events this guide is about (event-markup.json).
    if not a.get('enFallback'):
        for r in CAL['rows']:
            if r.get('guide') == f"{country}/{a['slug']}":
                ev = event_jsonld(lang, r, url)
                if ev:
                    jsonld.append(ev)
    # A first-hand travel note credits its writer as a Person.
    if a.get('experience'):
        who = person_jsonld(note_author(a['experience']), lang)
        jsonld[1]['contributor'] = {k: v for k, v in who.items() if k != '@context'}
    cp = card_photo(data, a)
    og = ({'src': photo_src(country, cp['id']), 'width': cp['width'], 'height': cp['height'], 'alt': cp['alt']} if cp else front_og(country, lang) or front_og(HOME_HERO, lang))   # a region guide whose photos are all CC 3.0 (no country share image) shares the home one
    meta = f'<meta property="article:published_time" content="{a["publishedAt"]}"><meta property="article:modified_time" content="{modified}">'
    fallback = a.get('enFallback', False)
    if fallback:   # English text at a translated URL: kept out of this language's search index
        body = body.replace('<article class="guide" data-pagefind-body>', '<article class="guide">', 1)
    shell(lang, path, page_title(a['title'], country), a['description'], body, country, indexable=(country in PUBLIC_SLUGS or country == REGION) and not fallback, lastmod=modified, og_type='article', og_image=og, jsonld=jsonld, extra_meta=meta, viator=bool(a.get('offers')),
          alternates=[l for l in data['byLang'] if a['slug'] in data['byLang'][l]] + ([lang] if fallback else []))


def webpage_ld(lang, path, kind, name, desc):
    """Plain schema.org page type for the about/legal/contact pages (2026-11-11 SEO audit: 45 static pages had none)."""
    return {'@context': 'https://schema.org', '@type': kind, 'name': name, 'description': short_desc(desc), 'url': ORIGIN + path,
            'inLanguage': LANGTAG.get(lang, lang), 'isPartOf': {'@id': f'{ORIGIN}/#website'}, 'publisher': {'@id': f'{ORIGIN}/#organization'}}


def mail_link():
    """The operator's address, kept out of the HTML as one string: assets/site.js turns it into a mailto link."""
    user, domain = PRIVACY['email'].split('@')
    return f'<a class="mail-link" data-u="{e(user)}" data-d="{e(domain)}">{e(user)} [at] {e(domain)}</a>'


def policy_page(lang):
    u = UI[lang]
    legal = PRIVACY['langs'][lang]
    # "Corrections and contact" names the contact form; that phrase links to it.
    phrase = e(CONTACT['langs'][lang]['policyContact'])
    sections = [f'<section><h2>{e(t)}</h2><p>{e(x).replace(phrase, f"<a href=\"/{lang}/contact/\">{phrase}</a>", 1)}</p></section>' for t, x in u['policy']]
    f = FOUNDER['langs'][lang]
    links = ' · '.join(f'<a href="{e(l["url"])}" rel="me noopener">{e(l.get("label") or f[l["key"]])}</a>' for l in FOUNDER['links'] if not l.get('hidden'))
    # The founder box follows "Who runs MenaVela"; travel-note boxes in the guides can link to #founder.
    sections.insert(1, f'<section id="founder" class="founder"><h2>{e(f["title"])}</h2><p class="founder-name"><strong>{e(FOUNDER["name"])}</strong> <span lang="ja">{e(FOUNDER["nativeName"])}</span></p>'
                       f'<p class="founder-lead">{e(f["lead"])}</p><ul class="founder-roles">' + ''.join(f'<li>{e(r)}</li>' for r in f['roles']) + '</ul>'
                       f'<p>{e(f["bio"])}</p><p class="founder-links">{e(f["profiles"])}{colon(lang)} {links}</p></section>')
    address = (f'<p>{e(legal["addressLabel"])}{colon(lang)} {e(PRIVACY["companyAddress"])}</p>'
               if PRIVACY.get('companyAddress') else '')
    address += f'<p>{e(legal["emailLabel"])}{colon(lang)} {mail_link()}</p>'
    sections.insert(1, f'<section id="operator"><h2>{e(legal["operatorTitle"])}</h2><p>{e(legal["operatorText"])}</p>'
                       f'<p><a href="https://tsam.co.jp/">{e(legal["companyWebsite"])}</a> · '
                       f'<a href="/{lang}/contact/">{e(legal["contactLink"])}</a></p>{address}</section>')
    sections.append(f'<p><a href="/{lang}/privacy/">{e(legal["title"])}</a></p>')
    updated = f'<p class="small">{e(legal["updated"])}: <time datetime="{PRIVACY["updatedOn"]}">{e(fmt_date(lang, PRIVACY["updatedOn"]))}</time></p>'
    body = f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(u["policyTitle"])}</span></nav><article class="policy"><h1>{e(u["policyTitle"])}</h1><p class="guide-intro">{e(u["policyIntro"])}</p>' + updated + ''.join(sections) + '</article>'
    shell(lang, f'/{lang}/editorial-policy/', f'{u["policyTitle"]} | MenaVela', u['policyDescription'], body, indexable=True, lastmod=PRIVACY['updatedOn'], og_image=front_og(HOME_HERO, lang), alternates=UI_LANGS, jsonld=[person_jsonld(FOUNDER, lang)])


def clarity_settings(lang, eligible):
    if not CLARITY_PROJECT:   # no Clarity project yet (or Yuki chose not to use it): no settings box, no tag
        return ''
    allow, decline, description, _, _ = CLARITY[lang]
    return (f'<div data-clarity-settings data-clarity-project="{e(CLARITY_PROJECT)}" class="clarity-settings" data-clarity-eligible="{str(eligible).lower()}"><p>{e(description)}</p>'
            f'<div class="consent-actions"><button type="button" data-clarity-choice="granted" aria-pressed="false">{e(allow)}</button>'
            f'<button type="button" data-clarity-choice="denied" aria-pressed="false">{e(decline)}</button></div></div>')


def privacy_page(lang):
    legal = PRIVACY['langs'][lang]
    sections = []
    for section in legal['sections']:
        paragraphs = ''.join(f'<p>{e(text)}</p>' for text in section['paragraphs'])
        contact = (f'<p>{e(legal["addressLabel"])}{colon(lang)} {e(PRIVACY["companyAddress"])}</p>' if section['id'] == 'controller' and PRIVACY.get('companyAddress') else '')
        contact += (f'<p>{e(legal["emailLabel"])}{colon(lang)} {mail_link()} · <a href="/{lang}/contact/">{e(legal["contactLink"])}</a></p>'
                   if section['id'] in ('controller', 'rights') else '')
        sections.append(f'<section id="{e(section["id"])}"><h2>{e(section["title"])}</h2>{paragraphs}{contact}</section>')
    _, _, _, clarity_title, clarity_text = CLARITY[lang]
    privacy_url = 'https://privacy.microsoft.com/privacystatement'
    sections.append(f'<section id="microsoft-clarity"><h2>{e(clarity_title)}</h2><p>{e(clarity_text)}</p>'
                    f'<p><a href="{privacy_url}">Microsoft</a></p></section>')
    providers = ''.join(f'<li><a href="{e(source["url"])}">{e(source["providerName"])}</a></li>'
                        for source in PRIVACY['sources'] if source.get('providerPolicy'))
    sections.append(f'<section><h2>{e(legal["providerLinks"])}</h2><ul>{providers}</ul></section>')
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(legal["title"])}</span></nav>'
            f'<article class="policy"><h1>{e(legal["title"])}</h1><p class="guide-intro">{e(legal["intro"])}</p>'
            f'<p class="small">{e(legal["updated"])}: <time datetime="{PRIVACY["updatedOn"]}">{e(fmt_date(lang, PRIVACY["updatedOn"]))}</time></p>'
            + ''.join(sections) + '</article>')
    shell(lang, f'/{lang}/privacy/', f'{legal["title"]} | MenaVela', legal['description'], body,
          indexable=True, lastmod=PRIVACY['updatedOn'], og_image=front_og(HOME_HERO, lang), alternates=UI_LANGS,
          jsonld=[webpage_ld(lang, f'/{lang}/privacy/', 'WebPage', legal['title'], legal['description'])])


def terms_page(lang):
    t = TERMS['langs'][lang]
    sections = ''.join(f'<section id="{e(x["id"])}"><h2>{e(x["title"])}</h2>' + ''.join(f'<p>{e(p)}</p>' for p in x['paragraphs']) + '</section>' for x in t['sections'])
    links = (f'<p><a href="/{lang}/editorial-policy/">{e(UI[lang]["editorial"])}</a> · <a href="/{lang}/privacy/">{e(PRIVACY["langs"][lang]["title"])}</a>'
             f' · <a href="/{lang}/contact/">{e(PRIVACY["langs"][lang]["contactLink"])}</a></p>')
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(t["title"])}</span></nav>'
            f'<article class="policy"><h1>{e(t["title"])}</h1><p class="guide-intro">{e(t["intro"])}</p>'
            f'<p class="small">{e(t["updated"])}: <time datetime="{TERMS["updatedOn"]}">{e(fmt_date(lang, TERMS["updatedOn"]))}</time></p>'
            + sections + links + '</article>')
    shell(lang, f'/{lang}/{TERMS["path"]}/', f'{t["title"]} | MenaVela', t['description'], body,
          indexable=True, lastmod=TERMS['updatedOn'], og_image=front_og(HOME_HERO, lang), alternates=UI_LANGS,
          jsonld=[webpage_ld(lang, f'/{lang}/{TERMS["path"]}/', 'WebPage', t['title'], t['description'])])


# ---------------------------------------------------------------- region festival calendar

EXTRA_FILES = {}   # path -> text, written next to the pages (the calendar's CSV)


_LANGS_CACHE = {}   # which -> (CAL or ENTRY object, UI_LANGS, result); neither changes during a build


def _langs_cached(which, table, compute):
    hit = _LANGS_CACHE.get(which)
    if not hit or hit[0] is not table or hit[1] != tuple(UI_LANGS):   # tests swap CAL/ENTRY/UI_LANGS
        hit = _LANGS_CACHE[which] = (table, tuple(UI_LANGS), compute())
    return list(hit[2])


def cal_langs():
    """Languages whose calendar names and source labels are written."""
    # Called on every page (footer, festival guides): computing it each time was ~12 of 25 CPU-minutes per build.
    return _langs_cached('cal', CAL, _cal_langs)


def _cal_langs():
    return [l for l in UI_LANGS if l in CAL['langs'] and all(
        l in r['name'] and cal_sources(r) and all(
            isinstance(x, dict) and isinstance(x.get('label'), dict) and x['label'].get(l)
            for x in cal_sources(r)) for r in CAL['rows'])]


def cal_sources(row):
    source = row.get('source')
    return [source] if isinstance(source, dict) else source if isinstance(source, list) else []


def cal_source(lang, source):
    checked = f'{e(UI[lang]["checked"])} <time datetime="{source["checkedOn"]}">{e(fmt_date(lang, source["checkedOn"]))}</time>'
    return (ext(source['url'], e(source['label'][lang]) + ' ↗', lang=lang)
            + f'<span class="source-meta">{checked}</span>')


def cal_span(r):
    """(start date, end date, day precision?) of a row; a 'YYYY-MM' start or end covers the whole month."""
    def d(x, last):
        if len(x) == 10:
            return date.fromisoformat(x)
        y, m = map(int, x.split('-'))
        return date(y, m, 1) if not last else (date(y + m // 12, m % 12 + 1, 1) - date.resolution)
    return d(r['start'], False), d(r['end'], True), len(r['start']) == 10


def cal_months(r):
    s, t, _ = cal_span(r)
    s = max(s, date(CAL['year'], 1, 1))
    return list(range(s.month, t.month + 1)) if t.year == CAL['year'] else list(range(s.month, 13))


def cal_dates(lang, r):
    s, t, days = cal_span(r)
    if not days:
        return month_name(lang, s.month) + ('' if s.month == t.month else '–' + month_name(lang, t.month))
    if s.year != t.year:
        return f'{fmt_date(lang, s.isoformat())} – {fmt_date(lang, t.isoformat())}'
    if s == t:
        return fmt_day_month(lang, s)
    if s.month == t.month:
        return fmt_day_month(lang, s, t)
    return f'{fmt_day_month(lang, s)} – {fmt_day_month(lang, t)}'


def fmt_range_year(lang, s, t):
    """'15–24 November 2026' (or one date) with the year, in the language's date format."""
    if s == t:
        return fmt_date(lang, s.isoformat())
    if s.month != t.month or s.year != t.year:
        return f'{fmt_date(lang, s.isoformat())} – {fmt_date(lang, t.isoformat())}'
    f, m = DATEFMT[lang], MONTHS[lang].split()[s.month - 1]
    first = '1er' if lang == 'fr' and s.day == 1 else s.day
    dotted = '{d}.' in f and lang != 'hu'
    span = f'{first}.–{t.day}.' if dotted else f'{first}–{t.day}'
    return f.replace('{d}.' if dotted else ('{d1}' if '{d1}' in f else '{d}'), span).format(m=m, y=s.year)


def cal_this_year(lang, r):
    """A row's optional "thisYear" {start, end}: the same event's published date in the current year, shown under the
    calendar-year date until it has passed (Loi Krathong 2026 on the 2027 calendar)."""
    ty = r.get('thisYear')
    if not ty or ty['end'] < date.today().isoformat():
        return ''
    return f'<span class="cal-this-year">{e(fmt_range_year(lang, date.fromisoformat(ty["start"]), date.fromisoformat(ty["end"])))}</span>'


def cal_place_name(target):
    country, slug = target.split('/', 1)
    cd = COUNTRIES[country]
    # Reviewed or planned guides can name a place without being a live link.
    return cd['bySlug'][slug]['name'] if slug in cd['bySlug'] else cd['guideNames'][slug]


def cal_where(lang, r, c):
    out = []
    for w in r['where']:
        if w == '*':
            out.append(e(c['nationwide']))
        elif w == LANGS['en']['countries'][SLUGS.index(r['country'])]:   # a city-state: its name in this language
            out.append(e(LANGS[lang]['countries'][SLUGS.index(r['country'])]))
        elif '/' in w:
            cd, gs = COUNTRIES[w.split('/')[0]], w.split('/')[1]
            g = cd['byLang'].get(lang, {}).get(gs)
            out.append(f'<a href="/{lang}/{w}/">{e(g["name"])}</a>' if g else e(cal_place_name(w)))
        else:
            out.append(e(w))
    return ', '.join(out)


def cal_event(lang, r):
    """The event name, linked to its own guide (row field "guide": "country/slug") where that guide exists in this language."""
    if r.get('guide'):
        cd, gs = COUNTRIES[r['guide'].split('/')[0]], r['guide'].split('/')[1]
        if cd['byLang'].get(lang, {}).get(gs):
            return f'<a href="/{lang}/{r["guide"]}/">{e(r["name"][lang])}</a>'
    return e(r['name'][lang])


def cal_guide(lang, country):
    return COUNTRIES[country]['byLang'].get(lang, {}).get('festivals-and-events-' + country)


def event_jsonld(lang, r, url):
    """schema.org Event for a calendar row listed in event-markup.json; None unless the row is confirmed, has full start and
    end dates and has not ended (Google shows event results only for real, dated, attendable events)."""
    if r['id'] not in EVENT_ROWS or r['status'] != 'confirmed' or len(r['start']) != 10 or len(r['end']) != 10 or r['end'] < date.today().isoformat():
        return None
    if not r['name'].get(lang):   # the row is not translated into this language yet
        return None
    w, country, geo = r['where'][0], r['country'], None
    if '/' in w:
        cd, gs = COUNTRIES.get(w.split('/')[0]), w.split('/')[1]
        if not cd:
            return None
        g = cd['byLang'].get(lang, {}).get(gs)
        name = g['name'] if g else cal_place_name(w)
        xy = cd['bySlug'].get(gs, {}).get('coordinates')
        geo = {'@type': 'GeoCoordinates', 'latitude': xy[1], 'longitude': xy[0]} if xy else None
    elif w == LANGS['en']['countries'][SLUGS.index(country)]:   # a city-state
        name = LANGS[lang]['countries'][SLUGS.index(country)]
    else:
        name = w
    place = {'@type': 'Place', 'name': name, 'address': {'@type': 'PostalAddress', 'addressLocality': name, 'addressCountry': COUNTRY_ISO[country]}, **({'geo': geo} if geo else {})}
    ev = {'@context': 'https://schema.org', '@type': 'Event', 'name': r['name'][lang], 'startDate': r['start'], 'endDate': r['end'],
          'eventStatus': 'https://schema.org/EventScheduled', 'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
          'location': place, 'url': url, 'inLanguage': LANGTAG.get(lang, lang)}
    # A one-line description from the row's own facts (name, dates, place; 2026-11-11 SEO audit). No organizer: the
    # calendar does not record one, and none is invented.
    cname = LANGS[lang]['countries'][SLUGS.index(country)]
    ev['description'] = f'{r["name"][lang]}: {cal_dates(lang, r)}, ' + (name if name == cname else f'{name}, {cname}')
    # The guide's card photo (modern licence only) as the event image, but only from a guide of the event's own country:
    # a multi-country guide's first photo can show another country's celebration (Codex review on PR #618).
    if r.get('guide') and r['guide'].split('/', 1)[0] == country:
        gc, gs = r['guide'].split('/', 1)
        g = COUNTRIES.get(gc, {}).get('byLang', {}).get(lang, {}).get(gs)
        cp = card_photo(COUNTRIES[gc], g) if g else None
        if cp:
            ev['image'] = [ORIGIN + photo_src(gc, cp['id'])]
    return ev


# ---------------------------------------------------------------- generated stay boxes (site/stay-boxes.json)

CAL_ROWS = {r['id']: r for r in CAL['rows']}
FIRST_NIGHTS_RE = re.compile(r'^((entry|first-trip|best-time|money|payments|solo-female-travel)-|.*-payments$)')   # money and payment guides too (Yuki, 8 November 2026: monetisation sweep); solo female travel guides too (Yuki, 29 November 2026)


def stay_held(country, slug):
    """Guides in the title test get no generated box until the hold date (the test is judged on 9-10 November 2026)."""
    return f'{country}/{slug}' in STAY_BOXES['hold']['guides'] and date.today() < date.fromisoformat(STAY_BOXES['hold']['until'])


def stay_bases(lang, ref):
    """(name in `lang`, commercial hotel bases) of the guide `country/slug`; None when the guide is not live in `lang`."""
    cd, gs = COUNTRIES.get(ref.split('/', 1)[0]), ref.split('/', 1)[1]
    if not cd:   # country not loaded (a single-guide render in tests, or an unpublished country)
        return None
    g = cd['byLang'].get(lang, {}).get(gs)
    if not g:
        return None
    short = STAY_BOXES['placeNames'].get(ref)
    name = LANGS[lang]['countries'][SLUGS.index(ref.split('/', 1)[0])] if short == 'country' else short or g['name']
    return name, [b for b in g.get('hotelBases', []) if not b.get('officialBookingUrl')]


def check_stay_boxes():
    """Fail the build on a stay-boxes.json entry that names a missing calendar row, guide or hotel base."""
    def guide_ok(ref):
        c, gs = ref.split('/', 1)
        return c in COUNTRIES and any(not b.get('officialBookingUrl') for b in COUNTRIES[c]['bySlug'].get(gs, {}).get('hotelBases', []))
    errors = []
    for key, items in STAY_BOXES['events'].items():
        for it in items:
            r = CAL_ROWS.get(it['row'])
            where = it.get('where') or (next((w for w in r['where'] if w != '*'), None) if r else None)
            if not r:
                errors.append(f'{key}: no calendar row {it["row"]}')
            elif not where:
                errors.append(f'{key}: row {it["row"]} is nationwide; give "where"')
            elif '/' in where and not guide_ok(where):
                errors.append(f'{key}: {where} has no live hotel base')
    for c, ref in STAY_BOXES['arrival'].items():
        if c in COUNTRIES and not guide_ok(ref):
            errors.append(f'arrival {c}: {ref} has no live hotel base')
    if errors:
        raise SystemExit('stay-boxes.json: ' + '; '.join(errors))


def event_stays_box(lang, country, a):
    """'Rooms for the festival dates' after the short answer of a festival or event guide: one Stay22 search per
    calendar row, in its town, with check-in and check-out when the row has confirmed day dates still to come."""
    items = STAY_BOXES['events'].get(f'{country}/{a["slug"]}')
    if not items or stay_held(country, a['slug']):
        return ''
    u, today, buttons = UI[lang], date.today(), []
    for k, it in enumerate(items):
        r = CAL_ROWS[it['row']]
        s, t, days = cal_span(r)
        if t < today:
            continue
        where = it.get('where') or next(w for w in r['where'] if w != '*')
        if '/' in where:
            found = stay_bases(lang, where)
            if not found or not found[1]:
                continue
            place, address = found[0], found[1][0]['address']
        else:
            place, address = where, f"{where}, {LANGS['en']['countries'][SLUGS.index(r['country'])]}"
        name = re.sub(r'\s*\([^)]*\)', '', r['name'].get(lang) or r['name']['en']).strip()
        dates = {}
        if days and r['status'] == 'confirmed' and s > today:
            dates = {'checkin': s.isoformat(), 'checkout': max(s + timedelta(days=1), min(t + timedelta(days=1), s + timedelta(days=2))).isoformat()}
            if it.get('nightsBefore') or it.get('nights'):   # the guide says arrive the day before (Nyepi, Thaipusam, Holi)
                cin = s - timedelta(days=it.get('nightsBefore', 0))
                if cin > today:
                    dates = {'checkin': cin.isoformat(), 'checkout': (cin + timedelta(days=it.get('nights', 2))).isoformat()}
        label = name + ('' if place.lower() in name.lower() else f' · {place}') + f' ({cal_dates(lang, r)})'
        buttons.append(ext(stay22_url(lang, country, a['slug'], 'hotel', address, k, placement='event', **dates), f'{e(label)} ↗', 'button', True, lang))
    if not buttons:
        return ''
    return (f'<aside class="booking-box" id="festival-stays" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · Stay22</p><h2>{e(u["eventStaysTitle"])}</h2>'
            f'<p>{e(u["eventStaysText"])}</p><div class="booking-actions">{"".join(buttons)}</div></aside>')


def first_nights_box(lang, country, a):
    """'Rooms for your first nights' after the first section of an entry, first-trip or best-time guide: the first two
    hotel bases of the country's gateway guide, with a link to that guide."""
    ref = STAY_BOXES['arrival'].get(country)
    if not ref or not FIRST_NIGHTS_RE.match(a['slug']) or stay_held(country, a['slug']):
        return ''
    found = stay_bases(lang, ref)
    if not found or not found[1]:
        return ''
    u, (place, bases) = UI[lang], found
    buttons = ''.join(ext(stay22_url(lang, country, a['slug'], 'hotel', b['address'], k, placement='arrival'),
                          f'{e(u["hotelButton"])}{colon(lang)} {e(b["name"])} ↗', 'button', True, lang) for k, b in enumerate(bases[:2]))
    return (f'<aside class="booking-box" id="first-nights" data-pagefind-ignore><p class="kicker">{e(u["advertising"])} · Stay22</p><h2>{e(u["firstNightsTitle"])}</h2>'
            f'<p>{e(u["firstNightsText"].replace("{place}", place))} <a href="/{lang}/{ref}/">{e(place)} →</a></p>'
            f'<div class="booking-actions">{buttons}</div></aside>')


def calendar_csv():
    import csv, io
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(['country', 'event', 'start', 'end', 'status', 'book_early', 'where', 'country_calendar', 'source_url'])
    for r in sorted((r for r in CAL['rows'] if r['country'] in PUBLIC_SLUGS), key=lambda r: (cal_span(r)[0], SLUGS.index(r['country']))):
        where = '; '.join('nationwide' if x == '*' else cal_place_name(x) if '/' in x else x for x in r['where'])
        w.writerow([LANGS['en']['countries'][SLUGS.index(r['country'])], r['name']['en'], r['start'], r['end'], r['status'], 'yes' if r['busy'] else '', where,
                    f'{ORIGIN}/en/{r["country"]}/festivals-and-events-{r["country"]}/',
                    '; '.join(x['url'] for x in cal_sources(r))])
    return buf.getvalue()


def calendar_page(lang):
    c, d = CAL['langs'][lang], LANGS[lang]
    path = f'/{lang}/{CAL["path"]}/'
    # Rows of hidden countries are prepared ahead of their launch and stay off the page (as in entry_page).
    rows = sorted((r for r in CAL['rows'] if r['country'] in PUBLIC_SLUGS), key=lambda r: (cal_span(r)[0], SLUGS.index(r['country']), r['id']))
    countries = [s for s in PUBLIC_SLUGS if any(r['country'] == s for r in rows)]
    cname = lambda s: d['countries'][SLUGS.index(s)]

    def badge(r):
        return (f'<span class="cal-status cal-{r["status"]}" title="{e(c["statusText"][r["status"]])}">{e(c["statusLabels"][r["status"]])}</span>'
                + (f'<span class="cal-busy" title="{e(c["busyText"])}">{e(c["busy"])}</span>' if r['busy'] else ''))

    def row(r):
        g = cal_guide(lang, r['country'])
        country = f'<a href="/{lang}/{r["country"]}/{g["slug"]}/">{e(cname(r["country"]))}</a>' if g else e(cname(r['country']))
        sources = ''.join(f'<div class="cal-source-item">{cal_source(lang, x)}</div>' for x in cal_sources(r))
        return (f'<tr data-months="{" ".join(map(str, cal_months(r)))}" data-country="{r["country"]}"><td class="cal-date" data-label="{e(c["colDates"])}">{e(cal_dates(lang, r))}{cal_this_year(lang, r)}</td>'
                f'<td class="cal-event" data-label="{e(c["colEvent"])}"><strong>{cal_event(lang, r)}</strong> {badge(r)}</td>'
                f'<td data-label="{e(c["colWhere"])}">{cal_where(lang, r, c)}</td><td data-label="{e(c["colCountry"])}">{country}</td>'
                f'<td class="cal-source" data-label="{e(c["colSource"])}">{sources}</td></tr>')
    head = f'<thead><tr><th scope="col">{e(c["colDates"])}</th><th scope="col">{e(c["colEvent"])}</th><th scope="col">{e(c["colWhere"])}</th><th scope="col">{e(c["colCountry"])}</th><th scope="col">{e(c["colSource"])}</th></tr></thead>'
    months = []
    for m in range(1, 13):
        rs = [r for r in rows if cal_months(r)[0] == m]
        if rs:
            title = month_name(lang, m)
            months.append(f'<section class="cal-month" id="month-{m}"><h2>{e(title[:1].upper() + title[1:])} {CAL["year"]}</h2>'
                          f'<div class="article-table-wrap cal-wrap"><table class="cal-table">{head}<tbody>{"".join(row(r) for r in rs)}</tbody></table></div></section>')
    legend = ''.join(f'<li><span class="cal-status cal-{k}">{e(c["statusLabels"][k])}</span> {e(c["statusText"][k])}</li>' for k in ('confirmed', 'provisional', 'expected'))
    legend += f'<li><span class="cal-busy">{e(c["busy"])}</span> {e(c["busyText"])}</li>'
    month_opts = ''.join(f'<option value="{m}">{e(month_name(lang, m)[:1].upper() + month_name(lang, m)[1:])}</option>' for m in range(1, 13))
    country_opts = ''.join(f'<option value="{s}">{e(cname(s))}</option>' for s in sorted(countries, key=cname))
    # Shown by assets/site.js; without the script every month stays visible.
    filters = (f'<form class="cal-filter" data-cal-filter hidden><label><span>{e(c["month"])}</span><select name="month"><option value="">{e(c["allMonths"])}</option>{month_opts}</select></label>'
               f'<label><span>{e(c["country"])}</span><select name="country"><option value="">{e(c["allCountries"])}</option>{country_opts}</select></label></form>'
               f'<p class="cal-none" hidden>{e(c["noResults"])}</p>')
    guides = ''.join(f'<li><a href="/{lang}/{s}/{cal_guide(lang, s)["slug"]}/">{e(cal_guide(lang, s)["name"])}</a></li>' for s in countries if cal_guide(lang, s))
    src_groups = []
    for s in countries:
        sources = {}
        for r in rows:
            if r['country'] == s:
                for x in cal_sources(r):
                    sources.setdefault(x['url'], x)
        items = ''.join(f'<li>{cal_source(lang, x)}</li>' for x in sources.values())
        src_groups.append(f'<details><summary>{e(cname(s))} ({len(sources)})</summary><ul>{items}</ul></details>')
    csv_link = f'<p class="cal-csv"><a href="/data/{CAL["path"]}-{CAL["year"]}.csv" download>{e(c["csv"])}</a></p>'
    checked = f'{e(c["checked"])} <time datetime="{CAL["checkedOn"]}">{e(fmt_date(lang, CAL["checkedOn"]))}</time>'
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(c["heading"])}</span></nav>'
            f'<article class="calendar" data-pagefind-body><header class="guide-heading"><h1 data-pagefind-weight="10">{e(c["title"])}</h1>'
            f'<p class="guide-intro">{e(c["intro"])}</p><div class="byline"><a href="/{lang}/editorial-policy/">{e(UI[lang]["byline"])}</a><span>{checked}</span></div></header>'
            f'<div class="short-answer"><p>{e(c["how"])}</p><ul class="cal-legend">{legend}</ul></div>{filters}'
            + ''.join(months) + csv_link
            + f'<section class="cal-countries" id="countries"><h2>{e(c["byCountry"])}</h2><p>{e(c["byCountryText"])}</p><nav class="plan-links"><ul>{guides}</ul></nav></section>'
            f'<section class="sources cal-sources" id="sources" data-pagefind-ignore><h2>{e(c["sourcesTitle"])}</h2><p>{e(c["sourcesIntro"])}</p>{"".join(src_groups)}'
            f'<p><a href="/{lang}/editorial-policy/">{e(UI[lang]["editorial"])} →</a></p></section></article>')
    url = ORIGIN + path
    jsonld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'MenaVela', 'item': f'{ORIGIN}/{lang}/'},
                  {'@type': 'ListItem', 'position': 2, 'name': c['heading'], 'item': url}]},
              {'@context': 'https://schema.org', '@type': 'Dataset', '@id': url + '#dataset', 'name': c['heading'], 'description': c['description'], 'url': url,
               'inLanguage': LANGTAG.get(lang, lang), 'temporalCoverage': str(CAL['year']), 'dateModified': CAL['modifiedAt'], 'isAccessibleForFree': True,
               'spatialCoverage': [{'@type': 'Place', 'name': LANGS['en']['countries'][SLUGS.index(s)]} for s in countries],
               'creator': {'@type': 'Organization', 'name': 'MenaVela', 'url': f'{ORIGIN}/'},
               'distribution': [{'@type': 'DataDownload', 'encodingFormat': 'text/csv', 'contentUrl': f'{ORIGIN}/data/{CAL["path"]}-{CAL["year"]}.csv'}]}]
    for r in rows:   # Event markup for the attendable events (event-markup.json), linked to their own guide where it is live in this language
        g = r.get('guide') and COUNTRIES.get(r['guide'].split('/')[0], {}).get('byLang', {}).get(lang, {}).get(r['guide'].split('/')[1])
        ev = event_jsonld(lang, r, f'{ORIGIN}/{lang}/{r["guide"]}/' if g else f'{url}#month-{cal_months(r)[0]}')
        if ev:
            jsonld.append(ev)
    shell(lang, path, page_title(c['title']), c['description'], body, indexable=True, lastmod=CAL['modifiedAt'], og_image=front_og(HOME_HERO, lang),
          jsonld=jsonld, alternates=cal_langs())


# ---------------------------------------------------------------- entry rules at a glance

def theme_rows(t, lang):
    """[(country slug, data, [articles])] for a theme in one language: public countries only, published translations only."""
    if lang not in UI_LANGS or lang not in t['langs']:
        return []
    out = []
    for slug in PUBLIC_SLUGS:
        data = COUNTRIES.get(slug)
        rows = [a for a in (data['byLang'].get(lang, {}).values() if data else ()) if theme_match(t, a)]
        if rows:
            out.append((slug, data, rows))
    return out


def itinerary_filter(lang, blocks):
    """Trip-length select above the itinerary cards; assets/site.js shows it and hides cards and empty countries."""
    c = COMPARE['itineraryFilter'][lang]
    def days(m):
        country, slug = m.group(1).strip('/').split('/')[1:3]
        n = int(re.match(r'\d+', COUNTRIES[country]['bySlug'][slug]['duration']).group(0))   # English duration: '10 days (9 nights)'
        return f'<a class="guide-card" data-days="{n}" href="{m.group(1)}">'
    blocks = re.sub(r'<a class="guide-card" href="([^"]+)">', days, blocks)
    opts = ''.join(f'<option value="{k}">{e(c[k])}</option>' for k in ('short', 'mid', 'long'))
    return (f'<form class="cal-filter" data-days-filter hidden><label><span>{e(c["label"])}</span><select name="days"><option value="">{e(c["all"])}</option>{opts}</select></label></form>'
            f'<p class="cal-none" hidden>{e(c["none"])}</p>' + blocks)


def budget_compare(lang, groups):
    """One comparable figure per country (mid-range, per person per day, EUR) above the budget guides."""
    c, d = COMPARE['tripCosts']['langs'][lang], LANGS[lang]
    rows = [cost_row(slug, data['bySlug'][a['slug']]) for slug, data, articles in groups for a in articles]
    def months(r):
        if not r['months']:
            return c['seeGuide']
        name = lambda m: month_name(lang, m)[:1].upper() + month_name(lang, m)[1:]
        return ', '.join(name(a) if a == b else f'{name(a)}–{name(b)}' for a, b in r['months'])
    trs = ''.join(f'<tr><th scope="row" data-label="{e(c["colCountry"])}"><a href="/{lang}/{r["country"]}/{r["guide"]}/">{e(d["countries"][SLUGS.index(r["country"])])}</a></th>'
                  f'<td data-label="{e(c["colTrip"])}">{e(c["days"].format(n=r["days"]))}</td><td data-label="{e(c["colMonth"])}">{e(months(r))}</td>'
                  f'<td data-label="{e(c["colDay"])}">EUR {r["eurDay"]}</td></tr>'
                  for r in sorted(rows, key=lambda r: r['eurDay']))
    head = ''.join(f'<th scope="col">{e(c[k])}</th>' for k in ('colCountry', 'colTrip', 'colMonth', 'colDay'))
    return (f'<section class="budget-compare"><h2>{e(c["heading"])}</h2><div class="article-table-wrap cal-wrap"><table class="cal-table entry-rules">'
            f'<thead><tr>{head}</tr></thead><tbody>{trs}</tbody></table></div><p class="small">{e(c["note"])}</p></section>')


def theme_page(lang, t):
    c, d, u = t['langs'][lang], LANGS[lang], UI[lang]
    groups = theme_rows(t, lang)
    path = f'/{lang}/{t["path"]}/'
    cname = lambda s: d['countries'][SLUGS.index(s)]
    if max(len(rows) for _, _, rows in groups) == 1:   # one guide per country: a single grid, the country on each card
        # with a section heading, so the cards' h3 titles do not follow the h1 directly (2026-11-11 SEO audit)
        blocks = (f'<section class="region-block"><div class="section-heading"><h2>{e(c["label"])}</h2><span class="section-count">{len(groups):02d}</span></div>'
                  '<div class="guide-grid">' + ''.join(article_card(lang, data, rows[0], cname(slug)) for slug, data, rows in groups) + '</div></section>')
    else:
        blocks = ''.join(f'<section class="region-block" id="{slug}"><div class="section-heading"><h2><a href="/{lang}/{slug}/">{e(cname(slug))}</a></h2>'
                         f'<span class="section-count">{len(rows):02d}</span></div><div class="guide-grid">{"".join(article_card(lang, data, a) for a in rows)}</div></section>'
                         for slug, data, rows in groups)
    if t['id'] == 'itineraries' and lang in COMPARE['itineraryFilter']:
        blocks = itinerary_filter(lang, blocks)
    if t['id'] == 'budget' and lang in COMPARE['tripCosts']['langs']:
        blocks = budget_compare(lang, groups) + blocks
    others = ''.join(f'<a href="/{lang}/{o["path"]}/">{e(o["langs"][lang]["label"])}</a>' for o in THEMES['themes'] if o is not t and theme_rows(o, lang))
    body = (f'<nav class="breadcrumb" aria-label="{e(u["breadcrumb"])}"><a href="/{lang}/">{e(d["home"])}</a><span>/</span><span>{e(c["label"])}</span></nav>'
            f'<section class="theme-hero"><h1>{e(c["title"])}</h1><p class="intro">{e(c["description"])}</p></section>{blocks}'
            f'<nav class="theme-row theme-row-end" aria-label="{e(THEMES["label"][lang])}"><h2>{e(THEMES["label"][lang])}</h2><div class="theme-links">{others}</div></nav>')
    body = eager_first_cards(body)
    crumbs = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'MenaVela', 'item': f'{ORIGIN}/{lang}/'},
        {'@type': 'ListItem', 'position': 2, 'name': c['label'], 'item': ORIGIN + path}]}
    shell(lang, path, page_title(c['title']), c['description'], body, indexable=True, lastmod=max(shown_modified(a) for _, _, rows in groups for a in rows),
          og_image=front_og(HOME_HERO, lang), jsonld=[crumbs, collection_ld(lang, path, c['title'], c['description'], blocks)], alternates=[l for l in UI_LANGS if theme_rows(t, l)])


def entry_langs():
    """Languages whose entry-table copy and every cell are written; the page exists only in these."""
    return _langs_cached('entry', ENTRY, _entry_langs)


def _entry_langs():
    return [l for l in UI_LANGS if l in ENTRY['langs'] and all(l in r[k] for r in ENTRY['rows'] for k in ('visa', 'before', 'passport') if r[k])]


def yours_cell(lang, r):
    """Entry table: the line for this language's own passports under the visa cell, with its own check date."""
    y = r.get('yours', {}).get(lang) if lang != 'en' else None
    if not y:
        return ''
    return (f'<span class="entry-yours"><strong>{e(READERS["ui"][lang]["yoursLabel"])}{colon(lang)}</strong> {e(loc_nums(lang, y["text"]))} '
            f'<span class="source-meta">{e(UI[lang]["checked"])} <time datetime="{y["checkedOn"]}">{e(fmt_date(lang, y["checkedOn"]))}</time></span></span>')


AM_KIND_CLASS = {'free': 'free', 'voa': 'mixed', 'evisa': 'mixed', 'eta': 'mixed', 'visa': 'visa'}


def americas_section(lang, rows, cname):
    """Entry table: second table of US, Canadian and Latin American passports (site/entry-americas.json), one cell per country and nationality."""
    a = AMERICAS['langs'].get(lang)
    if not a:
        return ''
    c, nats = ENTRY['langs'][lang], AMERICAS['nationalities']
    notes = []
    def cell(x):
        stay = (a['days'].format(n=x['d']) if x.get('d') else a['months'].format(n=x['m']) if x.get('m') else '')
        marks = ''
        for n in x.get('n', []):
            if n not in notes:
                notes.append(n)
            marks += f'<sup>{notes.index(n) + 1}</sup>'
        return (f'<span class="entry-kind entry-{AM_KIND_CLASS[x["k"]]}">{e(a["kind"][x["k"]])}</span>{marks}'
                + (f'<span class="source-meta entry-stay">{e(loc_nums(lang, stay))}</span>' if stay else ''))
    trs = ''.join(f'<tr><th scope="row" data-label="{e(c["colCountry"])}"><a href="#{r["country"]}">{e(cname(r["country"]))}</a></th>'
                  + ''.join(f'<td data-label="{e(a["nat"][n])}">{cell(AMERICAS["cells"][r["country"]][n])}</td>' for n in nats) + '</tr>'
                  for r in sorted(rows, key=lambda r: cname(r['country'])))
    head = f'<thead><tr><th scope="col">{e(c["colCountry"])}</th>' + ''.join(f'<th scope="col">{e(a["nat"][n])}</th>' for n in nats) + '</tr></thead>'
    foot = ''.join(f'<li>{e(a["notes"][n])}</li>' for n in notes)
    checked = a['checked'].format(date=fmt_date(lang, AMERICAS['checkedOn']))
    return (f'<section id="americas" class="entry-americas"><h2>{e(a["heading"])}</h2><p>{e(a["intro"])}</p>'
            f'<div class="article-table-wrap cal-wrap"><table class="cal-table entry-rules entry-americas-table">{head}<tbody>{trs}</tbody></table></div>'
            f'<ol class="entry-notes source-meta">{foot}</ol><p class="source-meta">{e(checked)}</p></section>')


def entry_page(lang):
    c, d, u = ENTRY['langs'][lang], LANGS[lang], UI[lang]
    path = f'/{lang}/{ENTRY["path"]}/'
    rows = [r for r in ENTRY['rows'] if r['country'] in PUBLIC_SLUGS]
    cname = lambda s: d['countries'][SLUGS.index(s)]
    trs = []
    for r in sorted(rows, key=lambda r: cname(r['country'])):
        g = COUNTRIES[r['country']]['byLang'].get(lang, {}).get(r['guide'])
        link = f'/{lang}/{r["country"]}/{r["guide"]}/'
        name = f'<a href="{link}">{e(cname(r["country"]))}</a>' if g else e(cname(r['country']))
        trs.append(f'<tr id="{r["country"]}"><th scope="row" data-label="{e(c["colCountry"])}">{name}'
                   f'<span class="entry-kind entry-{r["kind"]}" title="{e(c["kindText"][r["kind"]])}">{e(c["kindLabels"][r["kind"]])}</span>'
                   f'<span class="source-meta">{e(u["checked"])} <time datetime="{r["checkedOn"]}">{e(fmt_date(lang, r["checkedOn"]))}</time></span>'
                   + (f'<a class="entry-official source-meta" href="{e(r["official"])}" rel="noopener nofollow">{e(c["officialLink"])} ↗</a>' if r.get('official') else '') + '</th>'
                   f'<td data-label="{e(c["colVisa"])}">{e(r["visa"][lang])}{yours_cell(lang, r)}</td><td data-label="{e(c["colBefore"])}">{e(r["before"][lang])}</td>'
                   f'<td data-label="{e(c["colPassport"])}">{e(r["passport"][lang]) if r["passport"] else e(c["seeGuide"])}'
                   + (f' <a class="entry-guide" href="{link}">{e(c["guideLink"])} →</a>' if g else '') + '</td></tr>')
    head = f'<thead><tr><th scope="col">{e(c["colCountry"])}</th><th scope="col">{e(c["colVisa"])}</th><th scope="col">{e(c["colBefore"])}</th><th scope="col">{e(c["colPassport"])}</th></tr></thead>'
    legend = ''.join(f'<li><span class="entry-kind entry-{k}">{e(c["kindLabels"][k])}</span> {e(c["kindText"][k])}</li>' for k in ('free', 'mixed', 'visa'))
    newest = max(r['checkedOn'] for r in rows)
    americas = americas_section(lang, rows, cname)
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(c["heading"])}</span></nav>'
            f'<article class="calendar entry-table" data-pagefind-body><header class="guide-heading"><h1 data-pagefind-weight="10">{e(c["title"])}</h1>'
            f'<p class="guide-intro">{e(c["intro"])}</p><div class="byline"><a href="/{lang}/editorial-policy/">{e(u["byline"])}</a>'
            f'<span>{e(u["factsChecked"])} <time datetime="{newest}">{e(fmt_date(lang, newest))}</time></span></div></header>'
            f'<div class="short-answer"><p>{e(c["how"])}</p><ul class="cal-legend">{legend}</ul></div>'
            f'<div class="article-table-wrap cal-wrap"><table class="cal-table entry-rules">{head}<tbody>{"".join(trs)}</tbody></table></div>'
            + americas +
            f'<p><a href="/{lang}/editorial-policy/">{e(u["editorial"])} →</a></p></article>')
    url = ORIGIN + path
    jsonld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
                  {'@type': 'ListItem', 'position': 1, 'name': 'MenaVela', 'item': f'{ORIGIN}/{lang}/'},
                  {'@type': 'ListItem', 'position': 2, 'name': c['heading'], 'item': url}]},
              {'@context': 'https://schema.org', '@type': 'Dataset', '@id': url + '#dataset', 'name': c['heading'], 'description': c['description'], 'url': url,
               'inLanguage': LANGTAG.get(lang, lang), 'dateModified': ENTRY['modifiedAt'], 'isAccessibleForFree': True,
               'spatialCoverage': [{'@type': 'Place', 'name': LANGS['en']['countries'][SLUGS.index(r['country'])]} for r in rows],
               'creator': {'@type': 'Organization', 'name': 'MenaVela', 'url': f'{ORIGIN}/'}}]
    shell(lang, path, page_title(c['title']), c['description'], body, indexable=True, lastmod=ENTRY['modifiedAt'], og_image=front_og(HOME_HERO, lang),
          jsonld=jsonld, alternates=entry_langs())


def person_lead(p, lang):
    return p['langs'].get(lang, p['langs']['en'])['lead']


def person_jsonld(p, lang):
    t = p['langs'].get(lang, p['langs']['en'])
    j = {'@context': 'https://schema.org', '@type': 'Person', '@id': ORIGIN + ('/#founder' if p.get('founder') else f'/#{p["id"]}'), 'name': p['name'],
         'url': f'{ORIGIN}/{lang}/contributors/#{p["id"]}', 'jobTitle': t['lead']}
    if p.get('nativeName'): j['alternateName'] = p['nativeName']
    if t.get('bio'): j['description'] = t['bio']
    if p.get('worksFor'): j['worksFor'] = {'@type': 'Organization', **p['worksFor']}
    if p.get('affiliations'): j['affiliation'] = p['affiliations']
    if p.get('links'): j['sameAs'] = [l['url'] for l in p['links']]
    return j


def contributor_notes(p, lang):
    """(country slug, article) for every guide in this language whose travel note is by this person, in country order."""
    out = []
    for slug in PUBLIC_SLUGS:
        c = COUNTRIES.get(slug)
        for a in (c['byLang'].get(lang, {}).values() if c else ()):
            if a.get('experience') and note_author(a['experience'])['id'] == p['id']:
                out.append((slug, a))
    return sorted(out, key=lambda x: (SLUGS.index(x[0]), x[1]['name']))


def contributors_page(lang):
    u, t, d = UI[lang], CONTRIB['page'][lang], LANGS[lang]
    items = []
    for p in CONTRIB['people']:
        pl = p['langs'].get(lang, p['langs']['en'])
        links = ' · '.join(f'<a href="{e(l["url"])}" rel="me noopener">{e(l.get("label") or pl.get(l["key"]) or l["key"])}</a>' for l in p.get('links', []) if not l.get('hidden'))
        notes, groups = contributor_notes(p, lang), {}
        for slug, a in notes:
            groups.setdefault(slug, []).append(a)
        rows = ''.join(f'<li><span class="contributor-country">{e(d["countries"][SLUGS.index(slug)])}</span><ul>'
                       + ''.join(f'<li><a href="/{lang}/{slug}/{a["slug"]}/">{e(a["title"])}</a></li>' for a in arts) + '</ul></li>' for slug, arts in groups.items())
        items.append(f'<section id="{p["id"]}" class="founder contributor"><h2 class="founder-name">{e(p["name"])}' + (f' <span lang="ja">{e(p["nativeName"])}</span>' if p.get('nativeName') else '') + '</h2>'
                     f'<p class="founder-lead">{e(pl["lead"])}</p>' + (f'<p>{e(pl["bio"])}</p>' if pl.get('bio') else '')
                     + (f'<p class="founder-links">{e(t["profiles"])}{colon(lang)} {links}' + (f' · <a href="/{lang}/editorial-policy/#founder">{e(t["fullProfile"])}</a>' if p.get('founder') else '') + '</p>' if links else '')
                     + (f'<details class="contributor-more"><summary>{e(t["notes"])} ({len(notes)})</summary><ul class="contributor-notes">{rows}</ul></details>' if notes else '') + '</section>')
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(t["title"])}</span></nav>'
            f'<article class="policy contributors"><h1>{e(t["title"])}</h1><p class="guide-intro">{e(t["intro"])}</p>' + ''.join(items) + '</article>')
    shell(lang, f'/{lang}/contributors/', f'{t["title"]} | MenaVela', t['description'], body, indexable=True, og_image=front_og(HOME_HERO, lang), alternates=UI_LANGS,
          jsonld=[person_jsonld(p, lang) for p in CONTRIB['people']])


def contact_page(lang):
    """Contact form. assets/site.js sends it through FormSubmit; the address stays out of the HTML."""
    u, c = UI[lang], CONTACT['langs'][lang]
    field = lambda name, label, extra, tag='input': (f'<label class="contact-field"><span>{e(label)}</span>'
                                                     + (f'<textarea name="{name}" rows="8" {extra}></textarea>' if tag == 'textarea' else f'<input name="{name}" {extra}>') + '</label>')
    options = ''.join(f'<option value="{t}">{e(c["topics"][t])}</option>' for t in CONTACT['topics'])
    # method/action: without the script (or if it fails) the browser posts the form to FormSubmit, which shows its own
    # CAPTCHA check before delivering; with the script, assets/site.js sends it through FormSubmit's AJAX endpoint.
    # The address under the form is the alternative way to reach us (2026-10-25 audit).
    legal = PRIVACY['langs'][lang]
    form = (f'<form id="contact-form" class="contact-form" method="post" action="https://formsubmit.co/{CONTACT["to"]}" data-pagefind-ignore data-to="{CONTACT["to"]}" data-lang="{lang}" data-labels="{e(json.dumps(CONTACT["mailLabels"], ensure_ascii=False))}"'
            f' data-sending="{e(c["sending"])}" data-ok="{e(c["ok"])}" data-fail="{e(c["fail"])}">'
            f'<input type="hidden" name="_subject" value="[MenaVela] contact ({lang})"><input type="hidden" name="_template" value="table">'
            f'<label class="contact-field"><span>{e(c["category"])}</span><select name="topic" required><option value="">{e(c["choose"])}</option>{options}</select></label>'
            + field('name', c['name'], 'autocomplete="name" required maxlength="120"')
            + field('company', c['company'], 'autocomplete="organization" maxlength="160"')
            + field('email', c['email'], 'type="email" autocomplete="email" required maxlength="200"')
            + field('page', c['page'], 'type="url" maxlength="400" placeholder="https://menavela.com/…"')
            + field('message', c['message'], 'required maxlength="5000"', 'textarea')
            + '<label class="contact-trap" aria-hidden="true">Website<input name="_honey" tabindex="-1" autocomplete="off"></label>'
            f'<p class="small">{e(c["privacy"])} <a href="/{lang}/privacy/">{e(PRIVACY["langs"][lang]["title"])}</a></p><button type="submit" class="primary-link">{e(c["send"])}</button><p class="contact-status" role="status" aria-live="polite"></p></form>'
            f'<p>{e(legal["emailLabel"])}{colon(lang)} {mail_link()}</p>')
    body = (f'<nav class="breadcrumb" aria-label="{e(UI[lang]["breadcrumb"])}"><a href="/{lang}/">MenaVela</a><span>/</span><span>{e(c["nav"])}</span></nav>'
            f'<article class="policy contact"><h1>{e(c["title"])}</h1><p class="guide-intro">{e(c["intro"])}</p>{form}'
            f'<p><a href="/{lang}/editorial-policy/">{e(u["editorial"])} →</a></p></article>')
    shell(lang, f'/{lang}/contact/', f'{c["title"]} | MenaVela', c['description'], body, indexable=True, og_image=front_og(HOME_HERO, lang), alternates=UI_LANGS,
          jsonld=[webpage_ld(lang, f'/{lang}/contact/', 'ContactPage', c['title'], c['description'])])


# ---------------------------------------------------------------- build

COUNTRIES = {}   # country slug -> loaded data, for cross-country related guides
LIVE_LINKS = {}   # lang -> {'country/slug'} of guide pages generated in that language (text() links only to these)


def not_found_page():
    """dist/404.html, which Firebase serves with a 404 status for every missing URL (one file for the whole site).

    The page is the English one. Until 2026-11-11 every other live language rode along as a <template> holding its
    whole <body> (140 KB, 112 links; SEO audit). Now each language adds only its strings (JSON, ~0.7 KB): an inline
    script at the end of the body swaps them in for the language named by the URL's first segment (/de/...) before
    assets/site.js (deferred) wires up search, so the search panel opens in that language's Pagefind index. site.js
    opens the panel with the missing URL's last segment as the query.
    """
    def section(lang):
        u = UI[lang]; d = LANGS[lang]
        countries = ''.join(f'<li><a href="/{lang}/{s}/">{e(d["countries"][SLUGS.index(s)])}</a></li>' for s in DISPLAY_SLUGS)
        return (f'<section class="not-found" data-not-found><p class="eyebrow">404</p><h1>{e(u["notFoundTitle"])}</h1><p class="intro">{e(u["notFoundText"])}</p>'
                f'<button type="button" class="primary-link" data-search-open>{e(u["notFoundSearch"])}</button>'
                f'<h2>{e(u["countryGuides"])}</h2><ul class="not-found-countries">{countries}</ul>'
                f'<p><a class="not-found-home" href="/{lang}/">{e(u["notFoundHome"])} →</a></p></section>')
    langs = UI_LANGS or ['en']
    shell('en', '/en/404.html', f'{UI["en"]["notFoundTitle"]} | MenaVela', UI['en']['notFoundText'], section('en'))
    page = re.sub(r'<link rel="canonical"[^>]*>|<meta property="og:url"[^>]*>', '', PAGES.pop('/en/404.html'))
    # No English header menus, footer menus or footer note: the swapped section's country list is the navigation, so a
    # reader on /de/... never follows an English link (Codex review on PR #633).
    page = re.sub(r'<button type="button" class="nav-toggle".*?</button>|<nav class="site-nav".*?</nav>|<nav class="footer-nav".*?</nav>|<p class="footer-note">.*?</p>', '', page, flags=re.S)
    strings = {}
    for lang in langs:
        if lang == 'en':
            continue
        u = UI[lang]; d = LANGS[lang]
        strings[lang] = {'tag': LANGTAG.get(lang, lang), 'title': f'{u["notFoundTitle"]} | MenaVela', 'h1': u['notFoundTitle'], 'text': u['notFoundText'],
                         'search': u['notFoundSearch'], 'h2': u['countryGuides'], 'home': u['notFoundHome'] + ' →', 'label': u['search'],
                         'countries': [d['countries'][SLUGS.index(s)] for s in DISPLAY_SLUGS], 'placeholder': u['searchPlaceholder'],
                         'panel': {k: u[v] for k, v in (('none', 'searchNone'), ('more', 'searchMore'), ('error', 'searchError'), ('retry', 'searchRetry'), ('loading', 'searchLoading'))},
                         'consent': [u['consentLabel'], u['consentText'] + ' ', PRIVACY['langs'][lang]['title'], u['consentAccept'], u['consentReject']]}
    data = json.dumps(strings, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    swap = ("<script>(function(){var S=" + data + ",l=location.pathname.split('/')[1],t=S[l],q=function(s){return document.querySelector(s)};if(!t)return;"
            "document.documentElement.lang=t.tag;document.title=t.title;var n=q('[data-not-found]');"
            "n.querySelector('h1').textContent=t.h1;n.querySelector('.intro').textContent=t.text;n.querySelector('[data-search-open]').textContent=t.search;"
            "n.querySelector('h2').textContent=t.h2;var h=n.querySelector('.not-found-home');h.textContent=t.home;h.href='/'+l+'/';"
            "n.querySelectorAll('.not-found-countries a').forEach(function(a,i){a.textContent=t.countries[i];a.href=a.getAttribute('href').replace(/^\\/en\\//,'/'+l+'/')});"
            "document.querySelectorAll('a.brand').forEach(function(a){a.href='/'+l+'/'});"
            "var p=q('#site-search');if(p){p.setAttribute('data-lang',l);for(var k in t.panel)p.setAttribute('data-'+k,t.panel[k]);"
            "var i=p.querySelector('input');i.placeholder=t.placeholder;i.setAttribute('aria-label',t.label);}"
            "var b=q('.search-toggle');if(b){b.setAttribute('aria-label',t.label);var s=b.querySelector('span');if(s)s.textContent=t.label;}"
            "var c=q('#consent');if(c){var cp=c.querySelector('p'),ca=cp.querySelector('a'),cb=c.querySelectorAll('button');c.setAttribute('aria-label',t.consent[0]);"
            "cp.firstChild.textContent=t.consent[1];ca.textContent=t.consent[2];ca.href='/'+l+'/privacy/';cb[0].textContent=t.consent[3];cb[1].textContent=t.consent[4];}})();</script>")
    return page.replace('</body>', swap + '</body>', 1)


def generate(origin):
    global ORIGIN, INDEXABLE_SITE
    ORIGIN = origin.rstrip('/')
    PAGES.clear(); INDEXABLE.clear(); EXTRA_FILES.clear(); NAV_HTML.clear(); REGION_PAGES.clear()
    countries = {s: load_country(s) for s in PAGE_SLUGS}
    COUNTRIES.clear(); COUNTRIES.update({s: c for s, c in countries.items() if c})
    region = load_country(REGION)   # Region-wide guides (not a country): rendered like a country's, listed on /<lang>/<REGION>/
    if region and region['articles']:
        COUNTRIES[REGION] = region
    LIVE_LINKS.clear()
    for c, data in COUNTRIES.items():
        for group in (data['byLang'], data['fallback']):
            for lang, rows in group.items():
                LIVE_LINKS.setdefault(lang, set()).update(f'{c}/{s}' for s in rows)
    ITINERARIES.clear(); ITINERARIES.update(itinerary_index())
    FESTIVALS.clear(); FESTIVALS.update(festival_index())
    check_stay_boxes()
    INDEXABLE_SITE = any(countries[s] and countries[s]['articles'] for s in PUBLIC_SLUGS)
    # A language goes live (front, policy) only with its interface strings and at least one published guide.
    UI_LANGS[:] = [l for l in LANGS if l in UI and any(countries[s] and countries[s]['byLang'].get(l) for s in PUBLIC_SLUGS)]
    # Region hubs: a region with REGION_MIN or more destination guides in a language, unless its slug is a guide's.
    for c, data in COUNTRIES.items():
        for lang, rows in data['byLang'].items():
            if lang not in UI_LANGS:
                continue
            for r in data['metas'][lang].get('regions', []):
                if r.get('intro') and r['slug'] not in {a['slug'] for a in data['articles']} and len(region_guides(lang, data, r)) >= REGION_MIN:
                    REGION_PAGES[(lang, c, r['slug'])] = f'/{lang}/{c}/{r["slug"]}/'
    landing('en', True, INDEXABLE_SITE)
    if REGION in COUNTRIES:
        for lang in region_hub_langs():
            region_hub(lang, COUNTRIES[REGION])
    for lang in LANGS:
        landing(lang, False, INDEXABLE_SITE and lang in UI_LANGS)
        for i, slug in enumerate(SLUGS):
            if slug in RETIRED_SLUGS:
                continue
            country_page(lang, i, countries[slug])
            for r in (countries[slug]['metas'][lang].get('regions', []) if any(k[:2] == (lang, slug) for k in REGION_PAGES) else []):
                if (lang, slug, r['slug']) in REGION_PAGES:
                    region_page(lang, i, countries[slug], r, region_guides(lang, countries[slug], r))
    for c in COUNTRIES.values():
        for lang, rows in c['byLang'].items():
            for a in rows.values():
                article_page(lang, c, a)
        for lang, rows in c['fallback'].items():
            for a in rows.values():
                article_page(lang, c, a)

    if INDEXABLE_SITE:
        for lang in UI_LANGS:
            policy_page(lang)
            privacy_page(lang)
            terms_page(lang)
            contact_page(lang)
            contributors_page(lang)
        for lang in cal_langs():
            calendar_page(lang)
        for lang in entry_langs():
            entry_page(lang)
        for t in THEMES['themes']:
            for lang in UI_LANGS:
                if theme_rows(t, lang):
                    theme_page(lang, t)
        EXTRA_FILES[f'data/{CAL["path"]}-{CAL["year"]}.csv'] = calendar_csv()
    if OUT.exists():
        shutil.rmtree(OUT)
    # Hard links instead of copies: the ~1.3 GB of images are never changed inside dist/, and linking
    # is near-instant (saves CI minutes on every PR check and deploy). Falls back to a copy across filesystems.
    def _link_or_copy(src, dst):
        try:
            os.link(src, dst)
        except OSError:
            shutil.copy2(src, dst)
    shutil.copytree(SITE / 'assets', OUT / 'assets', ignore=shutil.ignore_patterns('.*'), copy_function=_link_or_copy)
    # site.js without its comment lines and indentation (2026-11-11 audit, Lighthouse "minify JavaScript"). Line breaks stay,
    # so nothing depends on semicolon insertion; the file has no template literals or multi-line strings.
    js = OUT / 'assets' / 'site.js'
    js.unlink()   # a hard link to the source: write a new file, never through the link
    js.write_text('\n'.join(x for x in (line.strip() for line in (SITE / 'assets' / 'site.js').read_text().splitlines()) if x and not x.startswith('//')) + '\n')
    for f in (SITE / 'root').iterdir():   # favicon.ico, favicon.svg, apple-touch-icon.png
        shutil.copy(f, OUT / f.name)
    for path, page in PAGES.items():
        target = OUT / path.lstrip('/') / 'index.html'
        target.parent.mkdir(parents=True, exist_ok=True)
        # Licence links: Commons records many CC licences as http:// (2026-11-11 audit: 11,267 http links); the https URLs are the same pages.
        target.write_text(page.replace('http://creativecommons.org/', 'https://creativecommons.org/'))
    for path, body in EXTRA_FILES.items():
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        (OUT / path).write_text(body)
    search_titles()
    if INDEXABLE:
        (OUT / 'llms.txt').write_text(llms_txt())
    (OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\n' + (f'\nSitemap: {ORIGIN}/sitemap.xml\n' if INDEXABLE else ''))
    if INDEXABLE:
        # One sitemap per language (the root language gate goes with English) behind a sitemap index, so Search
        # Console reports indexing per language (2026-10-24 audit).
        groups = {}
        for p, (m, pairs) in sorted(INDEXABLE.items()):
            groups.setdefault(p.strip('/').split('/')[0] or 'en', []).append(
                f'<url><loc>{e(ORIGIN + p)}</loc><lastmod>{m}</lastmod>' + ''.join(f'<xhtml:link rel="alternate" hreflang="{h}" href="{e(u)}"/>' for h, u in pairs)
                + ''.join(f'<image:image><image:loc>{e(ORIGIN + src)}</image:loc></image:image>' for src in page_images(PAGES.get(p, ''))) + '</url>')
        index = []
        for code, rows in sorted(groups.items()):
            (OUT / f'sitemap-{code}.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">{"".join(rows)}</urlset>\n')
            newest = max(INDEXABLE[p][0] for p in INDEXABLE if (p.strip('/').split('/')[0] or 'en') == code)
            index.append(f'<sitemap><loc>{ORIGIN}/sitemap-{code}.xml</loc><lastmod>{newest}</lastmod></sitemap>')
        (OUT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{"".join(index)}</sitemapindex>\n')
    (OUT / '404.html').write_text(not_found_page())
    report = {'origin': ORIGIN, 'pages': len(PAGES), 'indexable': sorted(INDEXABLE),
              'publication': {'countries': COUNTRY_STATES, 'homeHero': HOME_HERO},
              # This deployed manifest is an output list, so it exposes only publicly navigable countries.
              'articles': {s: {l: sorted(rows) for l, rows in countries[s]['byLang'].items()} for s in PUBLIC_SLUGS if countries[s]}}
    (OUT / 'build-report.json').write_text(json.dumps(report, indent=1) + '\n')
    print(f"Generated {len(PAGES)} pages ({len(INDEXABLE)} indexable) for {ORIGIN}.")
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--origin', default=ORIGIN)
    generate(parser.parse_args().origin)
