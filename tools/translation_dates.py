"""Compare calendar dates without requiring translations to retain ISO spelling.

``date_tokens(lang, text)`` returns ``(year, month, day)`` tuples. Year and
day can be None: ``16 October`` and ``October 2026`` retain their precision.
Bare month names, years, clock times and two-part slash codes are not dates.
Month aliases live in translation_dates.json; importing the site generator is
deliberately unnecessary. Callers should remove URLs and inline-link targets.
"""

from datetime import date
from functools import lru_cache
import json
from pathlib import Path
import re
import unicodedata


_MONTHS = json.loads(Path(__file__).with_suffix('.json').read_text())['months']
_YEAR = r'(?:1[0-9]{3}|2[0-9]{3})'
_DAY = r'(?:0?[1-9]|[12][0-9]|3[01])'
_NUM_MONTH = r'(?:0?[1-9]|1[012])'
_ORDINAL = r'(?:st|nd|rd|th|er|ᵉʳ|º|ª|°|\.)?'
_DAY_SUFFIX = r'(?:-(?:án|én|jén|je|ai|ei|i|ra|re|ig|tól|től|ától|étől|jétől|jéig|át|ét))?'
_DAY_WORD = r'(?:\s+(?:päiv(?:ä|änä|ästä|ään|älle|ää|än)|dnia))?'
_BETWEEN = r'\s*(?:de\s+)?'
_BEFORE_YEAR = r'(?:\s*[,\.-]?\s*(?:de\s+|in\s+|en\s+|em\s+|în\s+|roku\s+|vuonna\s+|fra\s+|från\s+|i\s+|(?:alussa|lopussa|puolivälissä|puoliväliin|aikana|loppu|alku|alkuun|jälkipuolisko)\s+(?:vuonna\s+)?)?)'
_AFTER_YEAR = r'(?:-(?:os|es|as|ös|ban|ben|ra|re|tól|től))?\s*[.,:]?\s*(?:évi\s+)?'
_CONNECTOR = (
    r'(?:[-–—/]|to|until|through|till|and|bis|und|à|au|et|ou|o|a|al|hasta|y|e|'
    r"jusqu['’](?:au|à)|fino\s+al|all['’]|och|till(?:\s+och\s+med)?|"
    r'tot(?:\s+en\s+met)?|t/m|en|og|ou|o|of|lub|eller|tai|sau|til(?:\s+og\s+med)?|ja|asti|'
    r'až(?:\s+do)?|do|od|i|és|(?:-?)(?:tól|től)|ig|alkaen|oder|or|nebo|vagy|közötti\s+vagy|'
    r'până(?:\s+(?:la|în))?|la|și|até|ao|'
    r',\s*(?:hétfőtől|keddtől|szerdától|csütörtöktől|péntektől|szombattól|vasárnaptól)|'
    r',\s*(?:hétfő|kedd|szerda|csütörtök|péntek|szombat|vasárnap)\s+és|'
    r'maanantaihin|tiistaihin|keskiviikkoon|torstaihin|perjantaihin|lauantaihin|sunnuntaihin|'
    r',\s*(?:(?:and|és|illetve|og|och|en|und|et|y|e|i|ja|și)\s+)?)'
)
_WEEKDAY = (
    r'(?:Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|'
    r'lundi|mardi|mercredi|jeudi|vendredi|samedi|dimanche|'
    r'Montag|Dienstag|Mittwoch|Donnerstag|Freitag|Samstag|Sonntag|'
    r'maandag|dinsdag|woensdag|donderdag|vrijdag|zaterdag|zondag|'
    r'måndag|tisdag|onsdag|torsdag|fredag|lördag|söndag|'
    r'segunda-feira|terça-feira|quarta-feira|quinta-feira|sexta-feira|'
    r'lunedì|martedì|mercoledì|giovedì|venerdì|sabato|domenica|'
    r'lunes|martes|miércoles|jueves|viernes|sábado|domingo|'
    r'pondělí|úterý|středy|středa|čtvrtka|čtvrtek|pátku|pátek|soboty|sobota|neděle|'
    r'luni|marți|miercuri|joi|vineri|sâmbătă|duminică|'
    r'poniedziałek|wtorek|środę|środy|czwartek|czwartku|piątek|sobotę|niedzielę|'
    r'maanantai(?:na|n)?|tiistai(?:na|n)?|keskiviikko(?:na|n)?|torstai(?:na|n)?|'
    r'perjantai(?:na|n)?|lauantai(?:na|n)?|sunnuntai(?:na|n)?|'
    r'hétfő|kedd|szerda|csütörtök|péntek|szombat|vasárnap)'
)
_RANGE_ARTICLE = r'(?:\s*(?:il|el|le|du|del|dal|od|den|der|dem|zum|vom|la|a|o|l[’\']))?\s*(?:' + _WEEKDAY + r'(?:\s+den)?\s*,?\s*)?'
_RANGE_GAP = re.compile(r'^\s*' + _CONNECTOR + _RANGE_ARTICLE + r'$', re.I)
_LIST_GAP = re.compile(
    r'^\s*(?:and|und|et|ou|o|y|e|och|en|og|ja|i|a|és|și)' + _RANGE_ARTICLE + r'$', re.I)
_LEFT_DAY = re.compile(
    r'(?<![\w.:/])(?P<d>' + _DAY + r')' + _ORDINAL + _DAY_SUFFIX + r'\s*'
    + _CONNECTOR + _RANGE_ARTICLE + r'$', re.I)
_RIGHT_DAY = re.compile(
    r'^\s*' + _CONNECTOR + _RANGE_ARTICLE + r'(?P<d>' + _DAY + r')' + _ORDINAL
    + _DAY_SUFFIX + r'(?![\w:]|[.,]\d)', re.I)
_RIGHT_BARE_DAY = re.compile(
    r'^\s*(?P<d>' + _DAY + r')' + _ORDINAL + _DAY_SUFFIX + r'(?![\w:]|[.,]\d)', re.I)
_HU_DAY_SUFFIX = r'(?:-(?:jére|jára|áról|éről|ére|ára|e|a|án|én|jén|je|ai|ei|i|ra|re|ig|tól|től|ától|étől|jétől|jéig|át|ét))?'
_HU_RIGHT_DAY = re.compile(r'^\s*' + _CONNECTOR + _RANGE_ARTICLE + r'(?P<d>' + _DAY
                           + r')' + _ORDINAL + _HU_DAY_SUFFIX + r'(?![\w:]|[.,]\d|-[^\W\d_])', re.I)
_TRAILING_YEAR = re.compile(_BEFORE_YEAR + r'(?P<y>' + _YEAR + r')(?!\d)', re.I)
_MONEY_BEFORE = re.compile(r'(?:[$€£¥₩₹]|\b(?:USD|EUR|JPY|IDR|MYR|THB|VND|CNY|INR))\s*$', re.I)
_FISCAL_BEFORE = re.compile(r'\b(?:award|fiscal|financial|academic|school|tax|document|code)\s*$', re.I)
_IDENTIFIER_BEFORE = re.compile(r'\b(?:version|identifier|table)\s*$', re.I)
_ISO_FULL_DATE = re.compile(
    r'(?<![\w\d/-])(?P<y>' + _YEAR + r')-(?P<m>0[1-9]|1[012])-'
    r'(?P<d>0[1-9]|[12][0-9]|3[01])(?![\w\d-])')
_YEAR_INTRO_BEFORE = re.compile(
    r'\b(?:in|for|für|vuoden|vuonna|roku|rok|roce|v\s+roce|din|nel|del|en|în|i|w|a|évi)\s*$', re.I)
_GERMAN_YEAR_INTRO_AFTER = re.compile(
    r'\s+(?:(?:täglich\s+)?(?:vom|ab\s+dem|bis(?:\s+zum)?)\s+\d|'
    r'(?:fuhr(?:en)?|öffnete(?:n)?)\b)', re.I)
_GERMAN_PAREN_YEAR_INTRO_AFTER = re.compile(r'\s+(?:am|der)\s+\d', re.I)
_MONTH_YEAR_JOINERS = r'(?:roku|roce|v|termínech|termíny|týdnu|týden|jízdním|řádu|operaci|operace|běžných)'
_QUANTITY_AFTER = re.compile(
    r'^\s*(?:[$€£¥₩₹]|hours?|minutes?|seconds?|days?|nights?|people|persons?|'
    r'km|miles?|jours?|heures?|minuten?|stunden?|tage[n]?|nächte|giorni|ore|'
    r'días?|horas?|dag(?:ar|en|e)?|timer?|timmar|päivää|tuntia|minuuttia|'
    r'dni|godzin|dní|hodin|nap|óra|perc|zile|ore|túrázó|látogató|fő|visitors?|tourists?)\b', re.I)
_YEAR_FIRST_RANGE = re.compile(
    r'(?<![\w.:/,])(?P<first>(?P<y>' + _YEAR + r')\.(?P<m>' + _NUM_MONTH
    + r')\.(?P<d>' + _DAY + r'))\s*(?:to|until|through|[-–—])\s*'
    r'(?P<last>(?P<lm>' + _NUM_MONTH + r')\.(?P<ld>' + _DAY + r'))(?![\w/:]|\.\d)', re.I)
_RIGHT_SLASH_DATE = re.compile(
    r'^\s*' + _CONNECTOR + _RANGE_ARTICLE + r'(?P<d>' + _DAY
    + r')\s*/\s*(?P<m>' + _NUM_MONTH + r')(?![\d/])', re.I)


def _valid(year, month, day):
    try:
        date(year or 2000, month, day or 1)
        return True
    except ValueError:
        return False


def _numeric_ranges(text):
    for match in _YEAR_FIRST_RANGE.finditer(text):
        before = text[max(0, match.start() - 20):match.start()]
        if _MONEY_BEFORE.search(before) or _FISCAL_BEFORE.search(before) or _IDENTIFIER_BEFORE.search(before):
            continue
        year, month, day = (int(match[k]) for k in ('y', 'm', 'd'))
        last_month, last_day = (int(match[k]) for k in ('lm', 'ld'))
        first = (year, month, day)
        last = (year + (last_month < month), last_month, last_day)
        if _valid(*first) and _valid(*last):
            yield match, first, last


def _same_clause(text, lang=None):
    if (re.search(r'[;!?]', text)
            or lang == 'cs' and re.search(r'\.\s+\d{1,2}\.\s+den\b', text, re.I)
            or lang == 'de' and re.search(r',\s*während\b', text, re.I)
            or lang == 'it' and re.search(r',\s*mentre\b', text, re.I)
            or lang == 'hu' and re.search(r',\s*míg\b', text, re.I)
            or lang == 'ro' and re.search(r',\s*în\s+timp\s+ce\b', text, re.I)
            or lang == 'fi' and re.search(r',\s*kun\s+taas\b', text, re.I)):
        return False
    # Full stops before a capital begin a new sentence. The digit guard keeps
    # dotted day ordinals such as "1. Mai" inside their date group.
    return not any(m[1].isupper() for m in re.finditer(r'(?<!\d)\.\s+([^\W\d_])', text))


@lru_cache(maxsize=16)
def _patterns(lang):
    # Proper names and quoted source titles sometimes retain English dates.
    aliases = {}
    for code in ('en', lang):
        for month, names in enumerate(_MONTHS.get(code, []), 1):
            aliases.update((name.casefold(), month) for name in names)
    names = '|'.join(re.escape(s) for s in sorted(aliases, key=len, reverse=True))
    # A letter boundary permits compact spellings such as 16.října2026.
    month = r'(?<![^\W\d_])(?P<m>' + names + r')(?![^\W\d_])\.?'
    day = r'(?P<d>' + _DAY + r')' + _ORDINAL + (_HU_DAY_SUFFIX if lang == 'hu' else _DAY_SUFFIX)
    month_first_day = day + _DAY_WORD
    year = r'(?P<y>' + _YEAR + r')(?!\d)'
    start = r'(?<![\w.:,])'
    end = (r'(?!\d|:\d|[.,]\d|-[^\W\d_])' if lang == 'hu'
           else r'(?!\d|:\d|[.,]\d)')
    # A colon following the spelled Finnish month introduces the next
    # clause, as in "tarkistettiin 1. marraskuuta: Almaty 19:05". Keep the
    # clock guard after numeric days, not after an explicit month name.
    month_end = r'(?!\d|[.,]\d)' if lang == 'fi' else end
    after_year = _AFTER_YEAR + (r'(?:(?:a|az)\s+)?' if lang == 'hu' else '')
    patterns = [
        # Hungarian and Finnish also place the year before the month/day.
        start + year + after_year + month + r'\s*' + month_first_day + end,
        start + day + _BETWEEN + month + _BEFORE_YEAR + year,
        start + month + r'\s*' + month_first_day + _BEFORE_YEAR + year,
        start + day + _BETWEEN + month + month_end,
        start + month + r'\s*' + month_first_day + end,
        start + month + _BEFORE_YEAR + year,
        start + year + after_year + month + month_end,
    ]
    if lang == 'cs':
        patterns.append(start + month + r'(?:\s+' + _MONTH_YEAR_JOINERS + r'){1,5}\s+' + year)
        patterns.append(start + year + _AFTER_YEAR + r'(?:byl|je)\s+' + month + end)
    if lang == 'nl':
        patterns.append(start + year + _AFTER_YEAR + r'(?:was|is)\s+' + month + end)
    if lang == 'fi':
        # "joulukuun alun 2026 päiville" retains the quote's month/year;
        # alun is the genitive form used before the following date noun.
        patterns.append(start + month + r'\s+alun\s+' + year)
    if lang == 'de':
        # "je Novemberdatum 2026" retains the month/year quote scope. Only
        # the date noun qualifies; Novemberstraße is not a calendar claim.
        patterns.append(start + r'(?P<m>' + names + r')datum' + _BEFORE_YEAR + year)
    return aliases, [re.compile(p, re.I) for p in patterns], re.compile(month, re.I)


@lru_cache(maxsize=100_000)
def _date_spans(lang, text):
    """Return dated spans in text order, retaining repeated occurrences.

    Shared months/years in ranges are expanded. A year at the end of a range
    applies to both endpoints; December–January ranges cross the year boundary.
    Numeric dates require a four-digit year, apart from dotted day/month forms
    with a final full stop in languages which normally use those forms.
    """
    text = unicodedata.normalize('NFC', text).replace('**', '').replace('`', '')
    text = text.translate(str.maketrans({'‐': '-', '‑': '-', '−': '-'}))
    candidates = []
    aliases, patterns, month_pattern = _patterns(lang)

    def full_named(matches):
        for match in matches:
            parts = match.groupdict() if match else {}
            if parts.get('d') and parts.get('y') and _valid(
                    int(parts['y']), aliases[parts['m'].casefold()], int(parts['d'])):
                return True
        return False

    def add(match, value, priority=0, month_first=False):
        if _valid(*value):
            candidates.append((match.start(), match.end(), value, priority, month_first))

    # A dotted year-first range fixes the order of its abbreviated endpoint:
    # "2026.4.15 to 11.30" means 15 April through 30 November 2026.
    for match, first, last in _numeric_ranges(text):
        candidates.extend([(match.start('first'), match.end('first'), first, 2.5, False),
                           (match.start('last'), match.end('last'), last, 2.5, False)])

    # ISO dates are unambiguous; a month-only match cannot consume part of a day.
    for match in re.finditer(
            r'(?<![\w\d/-])(?P<y>' + _YEAR + r')-(?P<m>0[1-9]|1[012])'
            r'(?:-(?P<d>0[1-9]|[12][0-9]|3[01]))?'
            r'(?:(?![\w\d-])|(?=-(?:i|án|én|tól|től|ig|ra|re)\b))', text):
        if not match['d'] and _FISCAL_BEFORE.search(text[max(0, match.start() - 20):match.start()]):
            continue
        if not match['d']:
            # "26 December 2026-12 January 2027" has two full named dates;
            # its year/dash/day boundary is not an extra ISO month 2026-12.
            year_end = match.start('m') - 1
            left = (m for p in patterns for m in p.finditer(text, max(0, match.start() - 45), year_end)
                    if m.end() == year_end)
            if full_named(left) and full_named(p.match(text, match.start('m')) for p in patterns):
                continue
        add(match, (int(match['y']), int(match['m']),
                    int(match['d']) if match['d'] else None), 3)
    # All fourteen editions use day/month/year or Hungarian year/month/day.
    for match in re.finditer(
            r'(?<![\w.:/,])(?P<d>' + _DAY + r')\s*(?P<s>[./-])\s*'
            r'(?P<m>' + _NUM_MONTH + r')\s*(?P=s)\s*(?P<y>' + _YEAR + r')'
            r'\.?(?!\d)', text):
        if not _MONEY_BEFORE.search(text[max(0, match.start() - 12):match.start()]):
            add(match, (int(match['y']), int(match['m']), int(match['d'])), 2)
            # French can retain the shared year on the first slash date only:
            # "15/04/2026 au 30/11".
            right = _RIGHT_SLASH_DATE.match(text[match.end():]) if match['s'] == '/' else None
            if right:
                last = (int(match['y']) + (int(right['m']) < int(match['m'])),
                        int(right['m']), int(right['d']))
                if _valid(*last):
                    candidates.append((match.end() + right.start('d'), match.end() + right.end(),
                                       last, 2, False))
    for match in re.finditer(
            r'(?<![\w.:/,])(?P<y>' + _YEAR + r')\s*[./]\s*'
            r'(?P<m>' + _NUM_MONTH + r')\s*[./]\s*(?P<d>' + _DAY + r')\.?(?!\d)', text):
        add(match, (int(match['y']), int(match['m']), int(match['d'])), 2)

    for pattern in patterns:
        for match in pattern.finditer(text):
            parts = match.groupdict()
            name = parts['m'].casefold()
            # "may" is also an English auxiliary, and Czech "pro" means
            # "for". Requiring their date spelling avoids thousands of
            # ordinary quantities becoming invented calendar facts. A leading
            # year in "2027 may start" does not turn the modal into a month.
            if (name == 'may' and parts['m'][0].islower()
                    and (not parts.get('y') or match.start('y') < match.start('m'))):
                continue
            if lang == 'cs' and name == 'pro' and text[match.end('m'):match.end('m') + 1] != '.':
                continue
            if (lang == 'fi' and parts.get('y') and match.start('m') < match.start('y')
                    and not _same_clause(text[match.end('m'):match.start('y')], lang)):
                continue  # A later sentence's year cannot date an earlier month.
            if parts.get('y') and _QUANTITY_AFTER.match(text[match.end():]):
                continue
            month_first = bool(parts.get('d') and match.start('m') < match.start('d'))
            if parts.get('d') and parts.get('y'):
                # An adjacent later date must not steal the preceding date's
                # year: "13 October 2026 January 11" keeps October's 2026.
                year_first = match.start('y') < match.start('m')
                priority = 1.15 if year_first and lang != 'hu' else 1.2
            elif parts.get('d'):
                priority = 1.1 if month_first == (lang == 'hu') else 1
            else:
                year_first = match.start('y') < match.start('m')
                priority = 1 if year_first == (lang == 'hu') else 0.9
            add(match, (int(parts['y']) if parts.get('y') else None,
                        aliases[name], int(parts['d']) if parts.get('d') else None),
                priority, month_first)

    if lang in ('fi', 'cs', 'de', 'da', 'no', 'pl'):
        # Dotted numeric dates may space the month ("10. 2."). The
        # shared-day expansion below also handles "4.–10. 2." this way.
        for match in re.finditer(
                r'(?<![\w.:/,])(?P<d>' + _DAY + r')\.\s*(?P<m>' + _NUM_MONTH + r')\.'
                r'(?!\s*\d)', text):
            if not _MONEY_BEFORE.search(text[max(0, match.start() - 12):match.start()]):
                add(match, (None, int(match['m']), int(match['d'])))

    # Longest expressions win: each date contributes one token, never an extra
    # month/year token inside a full date. ISO has priority over other forms.
    chosen = []
    for start, end, value, priority, month_first in sorted(
            candidates, key=lambda c: (-c[3], -(c[1] - c[0]), c[0])):
        if not any(start < b and end > a for a, b, _, _ in chosen):
            chosen.append((start, end, value, month_first))
    chosen.sort()

    # Month/year lists can put the shared year first (Hungarian) or last
    # (English): "2027 januári és márciusi" / "January and March 2027".
    bare_months = [(m.start(), m.end(), aliases[m['m'].casefold()])
                   for m in month_pattern.finditer(text)
                   if not any(m.start() < b and m.end() > a for a, b, _, _ in chosen)]
    for _ in range(len(bare_months)):
        added = False
        for start, end, month in bare_months[:]:
            related = []
            for a, b, value, _ in chosen:
                if not value[0] or value[2] is not None or not (b <= start or end <= a):
                    continue
                gap = text[b:start] if b <= start else text[end:a]
                if lang == 'fi':
                    gap = re.sub(r'^\s*-\s*(?=ja\b)', '', gap)
                if lang == 'hu':
                    # A shared year also covers "márciusának elejére,
                    # illetve májusának közepére" (early March / mid-May).
                    gap = re.sub(r'^\s*(?:elej(?:én|ére)|közep(?:én|ére)|vég(?:én|ére))'
                                 r'\s*(?=,\s*(?:és|illetve)\b)', '', gap, flags=re.I)
                from_suffix = b <= start and not gap.strip() and text[a:b].endswith(('tól', 'től'))
                # Finnish shares the compound's ending: "marras- ja joulukuun
                # 2026". Only a reduced stem immediately before a full dated
                # Finnish month can inherit that year's value.
                fi_compound = (lang == 'fi' and end <= a
                    and text[start:end].casefold() == _MONTHS['fi'][month - 1][0]
                    and re.fullmatch(r'-\s+ja\s+', gap, re.I)
                    and _same_clause(text[a:b])
                    and any(re.match(re.escape(name) + r'(?![^\W\d_])', text[a:b], re.I)
                            for name in _MONTHS['fi'][value[1] - 1] if 'kuu' in name))
                if _RANGE_GAP.fullmatch(gap) or from_suffix or fi_compound:
                    related.append((bool(_LIST_GAP.fullmatch(gap)) or bool(fi_compound),
                                    len(gap), value[0]))
            if related:
                # A close range endpoint wins over a preceding list:
                # "Nov–Dec 2026 and Jan–May 2027" gives January 2027.
                chosen.append((start, end, (min(related)[2], month, None), False))
                bare_months.remove((start, end, month))
                added = True
        if not added:
            break
    chosen.sort()

    # Expand "5 to 26 November" and "November 5 to 26" without counting
    # numbers elsewhere in the sentence (prices, clocks, routes, document IDs).
    expanded = []
    for start, end, value, month_first in chosen:
        year, month, day = value
        shared = []
        if day is not None:
            cursor = start
            while not month_first:
                left = _LEFT_DAY.search(text[max(0, cursor - 50):cursor])
                if not left:
                    break
                left_start = max(0, cursor - 50) + left.start()
                if any(a < cursor and b > left_start for a, b, _, _ in chosen):
                    break
                first = (year, month, int(left['d']))
                if not _valid(*first):
                    break
                shared.append((left_start, cursor, first))
                cursor = left_start
            cursor = end
            while month_first:
                right = (_HU_RIGHT_DAY if lang == 'hu' else _RIGHT_DAY).match(text[cursor:])
                if not right and lang == 'hu' and text[start:cursor].endswith(('tól', 'től')):
                    right = _RIGHT_BARE_DAY.match(text[cursor:])
                if not right or _QUANTITY_AFTER.match(text[cursor + right.end():]):
                    break
                right_end = cursor + right.end()
                if any(a < right_end and b > cursor for a, b, _, _ in chosen):
                    break
                last = (year, month, int(right['d']))
                if not _valid(*last):
                    break
                shared.append((cursor, right_end, last))
                cursor = right_end
            if shared and month_first and year is None:
                last_year = _TRAILING_YEAR.match(text[cursor:])
                if last_year and not _QUANTITY_AFTER.match(text[cursor + last_year.end():]):
                    year = int(last_year['y'])
                    value = (year, month, day)
                    shared = [(a, b, (year, m, d)) for a, b, (_, m, d) in shared]
        expanded.extend(shared)
        expanded.append((start, end, value))
    expanded.sort()

    # In "2 April to 28 May 2027", the shared year belongs to both dates.
    for _ in expanded:
        changed = False
        for i in range(1, len(expanded)):
            a, b = expanded[i - 1], expanded[i]
            gap = text[a[1]:b[0]]
            # A parenthesized alternative endpoint still shares the year:
            # "2025. március 31-től (vagy március 30-tól) április 3-ig".
            if lang == 'hu':
                gap = re.sub(r'[()]', '', gap)
            is_list = bool(_LIST_GAP.fullmatch(gap))
            from_suffix = not gap.strip() and text[a[0]:a[1]].endswith(('tól', 'től'))
            if gap and not from_suffix and (not _RANGE_GAP.fullmatch(gap) or (lang == 'en' and is_list)):
                continue
            ay, am, ad = a[2]
            by, bm, bd = b[2]
            crosses_year = not is_list
            if ay is None and by is not None:
                expanded[i - 1] = (a[0], a[1], (by - (crosses_year and am > bm), am, ad))
                changed = True
            elif by is None and ay is not None:
                expanded[i] = (b[0], b[1], (ay + (crosses_year and bm < am), bm, bd))
                changed = True
        if not changed:
            break

    # A year introducing a date group may precede a weekday or noun instead
    # of a month: "für 2027 ... 1. bis 7. Oktober". Use a unique, otherwise
    # unattached year with an explicit introductory preposition in the same
    # clause; never borrow an arbitrary nearby year, price or document ID.
    if lang != 'en':
        free_years = []
        suffix = r'(?P<s>-(?:ban|ben|ra|re))?' if lang == 'hu' else ''
        for match in re.finditer(r'(?<![\d/.-])(?P<y>' + _YEAR + r')' + suffix + r'(?![\d/.-])', text):
            hu_year_intro = lang == 'hu' and match['s'] in ('-ban', '-ben')
            introduced = (_YEAR_INTRO_BEFORE.search(text[max(0, match.start() - 20):match.start()])
                          or lang == 'hu' and match['s']
                          or lang == 'de' and (_GERMAN_YEAR_INTRO_AFTER.match(text[match.end():])
                          or text[:match.start()].rstrip().endswith('(')
                          and _GERMAN_PAREN_YEAR_INTRO_AFTER.match(text[match.end():])))
            if (introduced
                    and (hu_year_intro or not any(a <= match.start() < b and value[0] is not None
                                                  for a, b, value in expanded))
                    and not _MONEY_BEFORE.search(text[max(0, match.start() - 12):match.start()])):
                free_years.append((match.start(), int(match['y'])))
        for i, (start, end, value) in enumerate(expanded):
            if value[0] is not None:
                continue
            nearby = {year for pos, year in free_years
                      if abs(pos - start) < 240 and _same_clause(text[min(pos, start):max(pos, start) + 1], lang)}
            if len(nearby) == 1:
                expanded[i] = (start, end, (nearby.pop(), value[1], value[2]))
    return expanded


def date_tokens(lang, text):
    """Return calendar facts in text order, retaining repeated occurrences."""
    if lang == 'en':
        text = expand_english_seasons(text)
    return [value for _, _, value in _date_spans(lang, text)]


def expand_english_seasons(text):
    """Expand only a cross-year named-month range with consecutive short years."""
    aliases = {name.casefold(): i for i, names in enumerate(_MONTHS['en'], 1) for name in names}
    names = '|'.join(re.escape(n) for n in sorted(aliases, key=len, reverse=True))
    pattern = re.compile(r'(?<!\w)(?P<a>' + names + r')\s*[-–—]\s*(?P<b>' + names
                         + r')\s+(?P<y>\d{4})/(?P<short>\d{2})(?![\d/])', re.I)
    def expand(m):
        year = int(m['y'])
        if aliases[m['a'].casefold()] <= aliases[m['b'].casefold()] or (year + 1) % 100 != int(m['short']):
            return m.group()
        return f"{m['a']} {year}–{m['b']} {year + 1}"
    return pattern.sub(expand, text)


def expand_matching_season_years(lang, english, translated):
    """Expand a native short-year season only when its English source binds both months.

    This comparison-only spelling retains the full 2025 fact in
    "November–February 2024/25" without treating an unrelated 2024/25 code
    or a changed month/year as the same dated season.
    """
    aliases = {name.casefold(): i for i, names in enumerate(_MONTHS['en'], 1) for name in names}
    names = '|'.join(re.escape(n) for n in sorted(aliases, key=len, reverse=True))
    source = re.compile(r'(?<!\w)(?P<a>' + names + r')\s*[-–—]\s*(?P<b>' + names
                        + r')\s+(?P<y>\d{4})/(?P<short>\d{2})(?![\d/])', re.I)
    for found in source.finditer(english):
        first, second = aliases[found['a'].casefold()], aliases[found['b'].casefold()]
        year = int(found['y'])
        if first <= second or (year + 1) % 100 != int(found['short']):
            continue
        def month_pattern(index):
            forms = set(_MONTHS['en'][index - 1] + _MONTHS[lang][index - 1])
            return '(?:' + '|'.join(re.escape(n) for n in sorted(forms, key=len, reverse=True)) + ')'
        native = re.compile(r'(?<![^\W\d_])' + month_pattern(first)
                            + r'\s*(?:[-–—]|až|tot\s+en\s+met|til|a|to|do)\s*'
                            + month_pattern(second) + r'(?![^\W\d_])'
                            + rf'(?:\s+de)?\s+{year}/{(year + 1) % 100:02d}(?![\d/])', re.I)
        translated = native.sub(f'{found["a"]} {year} – {found["b"]} {year + 1}', translated)
    return translated


def _compatible(source, target):
    sy, sm, sd = source
    ty, tm, td = target
    return sm == tm and (sy is None or sy == ty) and (sd is None or sd == td)


def _label(value):
    year, month, day = value
    if year is None:
        return (f'{day:02d}-{month:02d}' if day else f'{month:02d}') + ' (no year)'
    return f'{year:04d}-{month:02d}' + (f'-{day:02d}' if day else '')


def date_issues(lang, english, translated):
    """Report English date occurrences missing or changed in the translation.

    English full dates require the same full tuple. A yearless day/month may
    acquire a year, and a month/year may acquire a day. A maximum one-to-one
    matching preserves multiplicity when precise and imprecise dates overlap.
    """
    source = date_tokens('en', english)
    if not source:
        return []
    target = date_tokens(lang, expand_matching_season_years(lang, english, translated))
    owners = {}

    def assign(i, seen):
        for j, value in enumerate(target):
            if j not in seen and _compatible(source[i], value):
                seen.add(j)
                if j not in owners or assign(owners[j], seen):
                    owners[j] = i
                    return True
        return False

    missing = []
    # Exact dates get first choice; reassigning via an augmenting path still
    # finds the largest possible match for less precise source expressions.
    order = sorted(range(len(source)), key=lambda i: sum(x is None for x in source[i]))
    for i in order:
        if not assign(i, set()):
            missing.append(source[i])
    issues = []
    if missing:
        issues.append('dates missing or changed: ' + ', '.join(_label(v) for v in missing))
    return issues


# Presence check (always an error): every English date must be findable in the translation as its parts
# (month in that language or as a number, day, year), wherever the sentence puts them. date_issues() above
# matches whole expressions and stays a warning: word order, weekdays and shared ranges defeat it too often.
# English month names count in every language: source titles and approved identical labels keep them.
_PRESENCE_FORMS = {lang: [{f.casefold() for f in forms + en} for forms, en in zip(months, _MONTHS['en'])] for lang, months in _MONTHS.items()}
_NUMERIC_DATES = [re.compile(r'(?<!\d)(?P<y>[12]\d{3})-(?P<m>\d{1,2})(?:-(?P<d>\d{1,2}))?(?!\d)'),
                  re.compile(r'(?<![\d.])(?P<d>\d{1,2})\.\s?(?P<m>\d{1,2})\.(?:\s?(?P<y>[12]\d{3}))?'),
                  re.compile(r'(?<!\d)(?P<y>[12]\d{3})\.\s?(?P<m>\d{1,2})\.\s?(?P<d>\d{1,2})(?!\d)'),   # hu 2026. 10. 16-án, 2013.09.01
                  re.compile(r'(?<!\d)(?P<d>\d{1,2})-(?P<m>\d{1,2})-(?P<y>[12]\d{3})(?!\d)'),          # nl 16-10-2026
                  re.compile(r'(?<!\d)(?P<y>[12]\d{3})\s?/\s?(?P<m>\d{1,2})\s?/\s?(?P<d>\d{1,2})(?!\d)'),  # 2026/10/16
                  re.compile(r'(?<!\d)(?P<d>\d{1,2})\s?/\s?(?P<m>\d{1,2})(?:\s?[/ ]\s?(?P<y>[12]\d{3}))?(?!\d)')]  # sv 16/10 2026, 16 / 10 / 2026


def _date_parts(lang, text):
    months, days, years = set(), set(), set()
    for _, first, last in _numeric_ranges(text):
        for year, month, day in (first, last):
            years.add(year)
            months.add(month)
            days.add(day)
    for word in re.findall(r'\w+', text.casefold()):
        for i, forms in enumerate(_PRESENCE_FORMS.get(lang, [])):
            if word in forms or any(len(f) >= 5 and word.startswith(f) for f in forms):
                months.add(i + 1)
    for rx in _NUMERIC_DATES:   # overlapping matches: "17:30. 28.5.2025" must still find 28.5.2025
        for m in re.finditer('(?=' + rx.pattern + ')', text):
            if m['m'] and 1 <= int(m['m']) <= 12: months.add(int(m['m']))
            if m['d']: days.add(int(m['d']))
            if m['y']: years.add(int(m['y']))
    for n in map(int, re.findall(r'(?<!\d)\d{1,4}(?!\d)', text)):
        if 1 <= n <= 31: days.add(n)
        if 1000 <= n <= 2999: years.add(n)
    return months, days, years


def date_presence_issues(lang, english, translated):
    """English dates whose month, day or year cannot be found anywhere in the translation."""
    source = date_tokens('en', english)
    if not source:
        return []
    months, days, years = _date_parts(lang, translated)
    missing = []
    for y, m, d in source:
        if y and str(y) not in english:   # a year the parser carried over, not one the English writes
            y = None
        if y and m and not d and re.search(rf'(?<!\d){y}-{m:02d}(?![\d-])', english) and int(str(y)[2:]) < m:
            continue   # a span of years (1904-06), not a month
        if (m == 5 and not d and not re.search(r'\bMay\b', english) and not re.search(rf'\bmay\s+{y}\b', english, re.I)
                and not re.search(rf'(?<!\d){y}-05(?![\d-])', english)):
            continue   # the verb "may", not a month written as May, "may 2027" or 2027-05
        if (m and m not in months) or (d and d not in days) or (y and y not in years):
            missing.append(_label((y, m, d)))
    return [f'date not found: {", ".join(missing)}'] if missing else []


def numeric_date_texts(lang, english, translated):
    """Normalize numeric months only inside verified matching date expressions.

    Date checks compare the original strings. Matching numeric target months
    are normalized too, so they cannot satisfy an unrelated missing quantity.
    """
    original = english, translated

    def plain(text):
        raw = unicodedata.normalize('NFC', text).translate(str.maketrans({'‐': '-', '‑': '-', '−': '-'}))
        chars, positions, cursor = [], [], 0
        while cursor < len(raw):
            if raw.startswith('**', cursor):
                cursor += 2
            elif raw[cursor] == '`':
                cursor += 1
            else:
                chars.append(raw[cursor])
                positions.append(cursor)
                cursor += 1
        return raw, ''.join(chars), positions

    raw_english, english, source_positions = plain(english)
    raw_translated, translated, target_positions = plain(translated)
    dates = []
    for match in _ISO_FULL_DATE.finditer(english):
        value = tuple(int(match[k]) for k in ('y', 'm', 'd'))
        before = english[max(0, match.start() - 20):match.start()]
        if (_valid(*value) and not (_MONEY_BEFORE.search(before) or _FISCAL_BEFORE.search(before)
                                  or _IDENTIFIER_BEFORE.search(before))):
            dates.append((match, value))
    ranges = list(_numeric_ranges(english))
    if not (dates or ranges):
        return original
    # An unrelated range warning must not disable an independently matched
    # full ISO date. Each ISO occurrence below still needs its exact tuple.
    # Range inference retains the stricter whole-pair date check.
    if date_issues(lang, english, translated):
        ranges = []
    source_edits, target_edits, claimed = [], [], set()
    spans = _date_spans(lang, translated)
    for match, value in dates:
        target = next((i for i, (_, _, fact) in enumerate(spans) if i not in claimed and fact == value), None)
        if target is None:
            continue
        claimed.add(target)
        source_edits.append((match.start('m'), match.end('m'), value[1]))
        start, end, _ = spans[target]
        for pattern in _NUMERIC_DATES:
            for numeric in pattern.finditer(translated, start, end):
                if numeric['m'] and int(numeric['m']) == value[1]:
                    target_edits.append((numeric.start('m'), numeric.end('m'), value[1]))

    source_edits.extend((match.start(k), match.end(k), int(match[k]))
                        for match, _, _ in ranges for k in ('m', 'lm'))
    for match, first, last in _numeric_ranges(translated):
        if any(first == a and last == b for _, a, b in ranges):
            target_edits.extend((match.start(k), match.end(k), int(match[k]))
                                for k in ('m', 'lm'))
    for _, first, last in ranges:
        for a, b in zip(spans, spans[1:]):
            gap = translated[a[1]:b[0]]
            if (not _compatible(first, a[2]) or not _compatible(last, b[2])
                    or gap.strip() and not _RANGE_GAP.fullmatch(gap)):
                continue
            for start, end, value in (a, b):
                for pattern in _NUMERIC_DATES:
                    for match in pattern.finditer(translated, start, end):
                        if match['m'] and int(match['m']) == value[1]:
                            target_edits.append((match.start('m'), match.end('m'), value[1]))

    def replace(raw, positions, changes):
        edits = []
        for start, end, month in set(changes):
            edits.append((positions[start], _MONTHS['en'][month - 1][0]))
            edits.extend((position, '') for position in positions[start + 1:end])
        # Edit only mapped digits, retaining markup even inside a month token.
        for position, value in sorted(set(edits), reverse=True):
            raw = raw[:position] + value + raw[position + 1:]
        return raw

    return replace(raw_english, source_positions, source_edits), replace(raw_translated, target_positions, target_edits)
