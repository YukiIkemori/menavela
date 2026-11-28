"""Checks translation overlays against their English source, and records review steps.

  python3 tools/translation_check.py thailand [lang ...]                 report every overlay
  python3 tools/translation_check.py --stamp thailand de bangkok          add bookkeeping (status translated)
  python3 tools/translation_check.py --mark reviewed thailand de bangkok mark one overlay
  python3 tools/translation_check.py --mark published thailand de bangkok

An overlay is content/<country>/<lang>/<slug>.json. It carries only translated text;
URLs, coordinates, photos, addresses and offer ids always come from the English file.
Checks: structure and item counts match English, every number in a text also appears in
its translation (12-hour times may become 24-hour), **bold** markers match, [anchor](country/slug) links
match English in number, target and order (only the anchor text is translated; numbers and English words
are checked on the anchor text, not the target), no paragraph
is left identical to English, no English function words left, SEO lengths, every English currency and
every English date (month, day, year in any local spelling) present in the translation; the finer
currency/amount pairing and date-expression comparison and the negation check are warnings. A file can be
marked `reviewed` only when it passes, and `published` only after `reviewed`.
"""
import hashlib, json, os, re, sys, unicodedata
from collections import Counter
from datetime import date
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inline_links import strip_valid_links, targets  # noqa: E402
from translation_currency import currency_issues, currency_presence_issues, number_context_text  # noqa: E402
from translation_dates import date_issues, date_presence_issues, numeric_date_texts, expand_english_seasons, expand_matching_season_years  # noqa: E402
from translation_negation import negation_issues  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
LANGS = [l for l in json.loads((ROOT / 'site' / 'content.json').read_text()) if l != 'en']
ENGLISH = re.compile(r"\b(the|and|with|from|which|should|would|your|you|before|after|there|their|this|that)\b", re.I)
ORDER = ['translated', 'reviewed', 'published']
# Roll out new factual checks without taking an existing published page offline.
STRICT_FACT_CHECKS = False

# Owner-approved on 2026-10-14: exactly 254 named-label/location rows (157+97).
# Binding the complete manifest prevents silent additions or edited approvals.
# A later edition or changed value must be reviewed again, never auto-allowed.
IDENTITY_EXCEPTIONS_SHA256 = '89de59d14134e1c6cc88191b610d9d7fb012346605c655a33e5ff34d2359d81d'


def approved_identity_rows(country, lang, slug, english_bytes):
    """Exact approved (path, source hash, target hash) tuples; fail closed."""
    try:
        raw = (ROOT / 'tools' / 'translation_identity_exceptions.json').read_bytes()
        if hashlib.sha256(raw).hexdigest() != IDENTITY_EXCEPTIONS_SHA256:
            return set()
        data = json.loads(raw)
        if data['version'] != 1 or len(data['entries']) != 254:
            return set()
        english_sha = hashlib.sha1(b'blob ' + str(len(english_bytes)).encode() + b'\0' + english_bytes).hexdigest()
        return {(r['path'], r['sourceStringSha256'], r['targetStringSha256'])
                for r in data['entries']
                if (r['country'], r['language'], r['file'], r['englishFileBlobSha'])
                == (country, lang, f'{slug}.json', english_sha)}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


def is_approved_identity(rows, label, source, target):
    return (label, hashlib.sha256(source.encode('utf-8')).hexdigest(),
            hashlib.sha256(target.encode('utf-8')).hexdigest()) in rows


ROMAN = {'I': 1, 'V': 5, 'X': 10}


def roman(t):
    v = [ROMAN[c] for c in t]
    return sum(-a if a < b else a for a, b in zip(v, v[1:] + [0]))


def nums(s, end_punct=False, lang='en'):
    """Numbers in a text; Roman centuries (XVII, XX) count as numbers too.
    end_punct=True also joins a thousands group followed by a full stop or comma ("¥45,270.")."""
    s = number_context_text(s, lang)
    # Unit exponents are part of a unit, not an additional factual quantity.
    # "19 m²", "19 m2" and a translated spelled-out unit all contain 19.
    s = re.sub(r'(?<![A-Za-z])(?:km|cm|mm|m|ft)[23²³](?!\w)',
               lambda m: m.group(0)[:-1], s)
    # Normalise decimal digits only. Whole-string NFKC would merge NBSP-grouped
    # prices with adjacent measurements and turn "1½" into "11⁄2".
    s = ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in s)
    # Indian grouping has two-digit groups before the final three digits.
    # Normalize its complete spelling, keeping incorrect values detectable.
    s = re.sub(r'(?<![\d.,])\d{1,2}(?:,\d{2})+,\d{3}(?!\d|,\d)',
               lambda m: m.group().replace(',', ''), s)
    # 6,982 = 6.982 = 6 982 = 6982 and 1,000,000 = 1.000.000 = 1 000 000 (one separator per number); after the
    # last group a decimal part with the other separator may follow (1,098.75 = 1.098,75 = 1098,75).
    end = r'(?!\d)(?!\2\d{3}(?!\d))(?![.,]\d{3}(?!\d))' + ('' if end_punct else r'(?![.,](?!\d))')
    s = re.sub(r'(?<![\d.,])(\d{1,3})([,.\u00a0\u202f\u2009 ])(\d{3}(?:\2\d{3})*)' + end,
               lambda m: m.group(1) + m.group(3).replace(m.group(2), ''), s)
    found = [int(x) for x in re.findall(r'\d+', s)]
    found += [roman(x) for x in re.findall(r'(?<![A-Za-z])[XVI]{2,6}(?![a-z]{3})', s)]
    # A lone I/V/X is a numeral only with an explicit century word. Otherwise
    # English "I", electrical "V", etc. must not introduce spurious numbers.
    century = r'(?i:century|siècle|secolo|Jahrhundert|århundr(?:ade|ede|e)t?|eeuw|wiek(?:u)?|století|század|vuosisata)\b'
    found += [roman(x) for x in re.findall(
        r'(?<![A-Za-z])([IVX])(?:[eèº°]|\.)?\s*(?=' + century + r')', s)]
    found += [roman(x) for x in re.findall(
        r'(?i:\b(?:siglo|século|secolul)(?:\s+al)?)\s+([IVX])(?![A-Za-z])', s)]
    return Counter(found)


def missing_numbers(na, nb, century_context=True):
    """English numbers (Counter na) not found in the translation (Counter nb). 12-hour times may become
    24-hour ones; "17th century" may become "1600s" (Nordic usage); a decade ("1950s") may become
    decade + century ("lata 50. XX wieku")."""
    return [n for n in (na - nb) if not (1 <= n <= 12 and nb[n + 12] > na[n + 12]) and not (n == 12 and nb[0])
            and not (century_context and 2 <= n <= 21 and nb[(n - 1) * 100])
            and not (century_context and n % 100 == 0 and nb[n // 100 + 1])
            and not (1000 <= n <= 2099 and n % 10 == 0 and nb[n % 100] and nb[n // 100 + 1])]


def without_named_ordinals(english):
    """English text with numerals that translations write as words removed: "World War II" is
    "Zweiter Weltkrieg", "Seconde Guerre mondiale", so its Roman numeral is not required."""
    return re.sub(r'\bWorld War (?:II|I)\b', 'World War', english)


def number_comparison_text(lang, english, translated):
    """Canonicalize native number spellings only with matching English facts.

    These are paired, unit-bound conversions, not allowances for a missing
    number elsewhere (in particular, a price cannot stand in for a duration).
    """
    def paired(pattern, facts, value):
        nonlocal translated
        remaining = Counter(facts)

        def replace(match):
            fact, replacement = value(match)
            if remaining[fact]:
                remaining[fact] -= 1
                return replacement
            return match.group()

        translated = re.sub(pattern, replace, translated, flags=re.I)

    if lang == 'de':
        hours = {'ein': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5,
                 'sechs': 6, 'sieben': 7, 'acht': 8, 'neun': 9, 'zehn': 10,
                 'elf': 11, 'zwölf': 12}
        translated = re.sub(
            r'\b(' + '|'.join(hours) + r')stündig(?:e[mnrs]?)?\b',
            lambda m: str(hours[m.group(1).casefold()]) + ' Stunden',
            translated, flags=re.I)
    if lang == 'fr':
        # French omits zero minutes in whole-hour clock times: 18:00 -> 18 h.
        clocks = [int(m[1]) for m in re.finditer(r'(?<![\d:])(\d{1,2}):00(?!\d)', english)
                  if int(m[1]) < 24]
        paired(r'(?<![\w\d])(\d{1,2})\s*h\b(?!\s*\d)', clocks,
               lambda m: (int(m[1]), m.group() + '00'))
        # Decimal hours and hours + minutes express the same duration.
        durations = {}
        for match in re.finditer(r'(?<![\d.])(\d+\.\d+)\s*hours?\b', english, re.I):
            durations.setdefault(Fraction(match[1]), []).append(match[1])
        # Match native decimals first. Otherwise an already-correct 3 h 30
        # elsewhere could be consumed for a source 3.5 hours that is itself
        # already present as 3,5 heures (e.g. two operators' journey times).
        remaining = Counter({value: len(forms) for value, forms in durations.items()})
        native_decimals = Counter(Fraction(m[1].replace(',', '.')) for m in re.finditer(
            r'(?<![\d.,])(\d+[,.]\d+)\s*(?:heures?|h)\b', translated, re.I))
        remaining -= native_decimals
        # Reserve each exact source hours/minutes or clock occurrence before
        # using surplus native H/M occurrences for unmatched decimal facts.
        reserved = Counter()
        source_hm = r'(?<![\w.])(\d+)\s*h(?:ours?|rs?)?\s*(\d{1,2})(?!\d)(?:\s*(?:minutes?|mins?|m)\b)?'
        for match in re.finditer(source_hm, english, re.I):
            if int(match[2]) < 60:
                reserved[Fraction(int(match[1])) + Fraction(int(match[2]), 60)] += 1
        for match in re.finditer(r'(?<![\d:])(\d{1,2}):(\d{2})(?!\d)', english):
            if int(match[1]) < 24 and int(match[2]) < 60:
                reserved[Fraction(int(match[1])) + Fraction(int(match[2]), 60)] += 1

        # Literal clocks and fully written native H/M forms are already
        # counted unchanged. Do not reserve a second shorthand H/M for them.
        represented = Counter()
        for match in re.finditer(r'(?<![\d:])(\d{1,2}):(\d{2})(?!\d)', translated):
            if int(match[1]) < 24 and int(match[2]) < 60:
                represented[Fraction(int(match[1])) + Fraction(int(match[2]), 60)] += 1
        for match in re.finditer(r'(?<![\w.,])(\d+)\s*heures?\s+(\d{1,2})(?!\d)(?:\s*minutes?\b)?', translated, re.I):
            if int(match[2]) < 60:
                represented[Fraction(int(match[1])) + Fraction(int(match[2]), 60)] += 1
        reserved -= represented

        def duration(match):
            if int(match[2]) >= 60:
                return match.group()
            value = Fraction(int(match[1])) + Fraction(int(match[2]), 60)
            if reserved[value]:
                reserved[value] -= 1
            elif remaining[value]:
                remaining[value] -= 1
                return durations[value][0] + ' hours'
            return match.group()

        translated = re.sub(r'(?<![\w\d])(\d+)\s*h\s*(\d{1,2})(?!\d)',
                            duration, translated, flags=re.I)

    # Native small-number words remain ordinary prose except immediately
    # beside their matching unit and when that exact source quantity exists.
    if lang == 'de':
        for word, n in [('zwölf', 12), ('sechs', 6)]:
            source = len(re.findall(rf'\b{n}[- ]year[- ]olds?\b', english, re.I))
            literal = len(re.findall(rf'\b{n}[- ]?jährig\w*\b', translated, re.I))
            paired(rf'\b{word}jährig\w*\b', [n] * max(0, source - literal),
                   lambda m: (n, re.sub(word, str(n), m.group(), flags=re.I)))
        source = len(re.findall(r'(?<!\d)24\s*/\s*7(?!\d)', english))
        literal = len(re.findall(r'(?<!\d)24\s*/\s*7(?!\d)', translated))
        paired(r'\brund\s+um\s+die\s+Uhr\b', [1] * max(0, source - literal),
               lambda m: (1, '24/7'))
    if lang == 'cs':
        # A written Czech day count can replace a numeric English plan length,
        # but not an unrelated fare or route number.
        for word, n in (('osmi', 8), ('deseti', 10), ('patnácti', 15)):
            source = len(re.findall(rf'(?<!\d){n}[- ]days?\b', english, re.I))
            literal = len(re.findall(rf'(?<!\d){n}\s+(?:dní|denní\w*)\b', translated, re.I))
            paired(rf'\b{word}denní\w*\b', [n] * max(0, source - literal),
                   lambda m: (n, re.sub(word, str(n), m.group(), count=1, flags=re.I)))
        # "Nepřetržitě" states continuous service availability, not a
        # 24-hour plan validity, room booking or per-day limit.
        nonstop = r'\bnepřetržit(?:ě|ou\s+dostupnost)\b'
        source = len(re.findall(
            r'\b(?:sold|open|available)\b[^.;!?]{0,120}(?<!\d)24\s*/\s*7(?!\d)',
            english, re.I))
        literal = len(re.findall(r'(?<!\d)24\s*/\s*7(?!\d)', translated))
        paired(nonstop, [1] * max(0, source - literal), lambda m: (1, '24/7'))
        source = len(re.findall(
            r'(?<!\d)24[- ]hours?\b(?=[^.;!?]{0,60}\bavailability\b)'
            r'|\b(?:taxis?|desks?|counters?|shops?)\b[^.;!?]{0,50}\b24\s+hours\b',
            english, re.I))
        literal = len(re.findall(r'(?<!\d)24\s+hodin\b', translated, re.I))
        paired(nonstop, [1] * max(0, source - literal), lambda m: (1, '24 hodin'))
    if lang == 'hu':
        translated = re.sub(
            r'\b(HVN\d+)\s+(?=\d{1,3}(?:[\s\u00a0\u202f]\d{3})+\s+VND\b)',
            r'\1: ', translated)
        source = len(re.findall(r'(?<!\d)24\s*/\s*7(?!\d)[^.;!?]{0,60}\bsupport\b',
                                english, re.I))
        literal = len(re.findall(r'(?<!\d)24\s*/\s*7(?!\d)', translated))
        paired(r'\béjjel-nappali\b', [1] * max(0, source - literal),
               lambda m: (1, '24/7'))
    minute_words = {'de': ('sechs', 'Minuten'), 'pt': ('seis', 'minutos')}
    if lang in minute_words:
        word, unit = minute_words[lang]
        paired(rf'\b{word}\s+{unit}\b',
               [6 for _ in re.finditer(r'\b6\s+minutes?\b', english, re.I)],
               lambda m: (6, re.sub(word, '6', m.group(), flags=re.I)))
    ordinals = {
        'pl': [('piątego', 'dnia', 'day', 5), ('drugą', 'noc', 'night', 2)],
        'cs': [('druhou', 'noc', 'night', 2)],
    }
    for word, unit, source_unit, number in ordinals.get(lang, []):
        paired(rf'\b{word}\s+{unit}\b',
               [number for _ in re.finditer(rf'\b{source_unit}\s+{number}\b', english, re.I)],
               lambda m: (number, re.sub(word, str(number), m.group(), flags=re.I)))
    if lang == 'pl':
        for word, decade in (('trzydziestych', '1930'), ('siedemdziesiątych', '1970')):
            if re.search(rf'(?<!\w){decade}s(?!\w)', english):
                translated = re.sub(rf'\blat\s+{word}\s+XX\s+wieku\b', decade + 's', translated, flags=re.I)
    return translated


def swedish_minute_interval_text(lang, english, translated):
    """Pair Swedish ordinal 5–7-minute intervals with exact source occurrences.

    Keep this unit-bound and counted: nearby prices, days or century
    spellings must not replace a missing interval or its second occurrence.
    """
    if lang != 'sv':
        return translated, []
    count = len(re.findall(r'\bevery\s+5\s*(?:[-\u2010-\u2014]|to)\s*7\s+min(?:ute)?s?\b', english, re.I))
    if not count:
        return translated, []
    numeric = len(re.findall(r'\bvar(?:je)?\s+5(?::[ea])?\s*(?:[-\u2010-\u2014]|till)\s*7(?::[ea])?\s+minut(?:er|ers)?\b', translated, re.I))
    pattern = r'\bvar\s+femte\s*(?:[-\u2010-\u2014]|till)\s*sjunde\s+minut\b'
    native = len(re.findall(pattern, translated, re.I))
    remaining = max(0, count - numeric)

    def replace(match):
        nonlocal remaining
        if remaining:
            remaining -= 1
            return 'var 5–7 minut'
        return match.group()

    translated = re.sub(pattern, replace, translated, flags=re.I)
    issues = ([f'minute interval missing or changed: every 5–7 minutes ({count} required, {numeric + native} found)']
              if numeric + native < count else [])
    return translated, issues


def czech_sixth_day_text(lang, english, translated):
    """Count source day-six references against unit-bound Czech equivalents."""
    if lang != 'cs':
        return translated, []
    months = r'January|February|March|April|May|June|July|August|September|October|November|December'
    count = len(re.findall(r'\b(?:day\s+6(?!\s*(?:[-\u2010-\u2014/]\s*\d|(?:' + months + r')\b))|6th\s+day)\b', english, re.I))
    if not count:
        return translated, []
    numeric = len(re.findall(r'(?<!\w)(?:6\.?\s+(?:den|dne|dni|dnem)|(?:den|dne|dni|dnem)\s+(?:passu\s+)?6(?!\s*[-\u2010-\u2014/]\s*\d))(?!\w)', translated, re.I))
    pattern = r'(?<!\w)šestého(?=\s+dne\b)'
    native = len(re.findall(pattern, translated, re.I))
    remaining = max(0, count - numeric)

    def replace(match):
        nonlocal remaining
        if remaining:
            remaining -= 1
            return '6'
        return match.group()

    translated = re.sub(pattern, replace, translated, flags=re.I)
    issues = ([f'day 6 missing or changed: {count} required, {numeric + native} found']
              if numeric + native < count else [])
    return translated, issues


def romanian_hour_text(lang, english, translated):
    """Count numeric English 1/2-hour durations against Romanian hour phrases.

    A nearby route number or fare must not stand in for a missing duration.
    Only matching, unit-bound native phrases are turned into comparison digits.
    """
    if lang != 'ro':
        return translated, []
    issues = []
    for value, native in ((1, r'o\s+oră'), (2, r'două\s+ore')):
        required = len(re.findall(rf'(?<!\w){value}\s+hours?\b', english, re.I))
        if not required:
            continue
        numeric = len(re.findall(rf'(?<!\w){value}\s+{("oră" if value == 1 else "ore")}\b', translated, re.I))
        pattern = rf'(?<!\w){native}\b'
        native_count = len(re.findall(pattern, translated, re.I))
        if numeric + native_count < required:
            issues.append(f'{value}-hour duration missing or changed: {required} required, {numeric + native_count} found')
        remaining = max(0, required - numeric)

        def replace(match):
            nonlocal remaining
            if remaining:
                remaining -= 1
                return f'{value} {"oră" if value == 1 else "ore"}'
            return match.group()

        translated = re.sub(pattern, replace, translated, flags=re.I)
    return translated, issues


def comparison_text(text):
    """Check link anchors and prose, never link targets or bare URLs."""
    return re.sub(r'https?://[^\s<>]+|www\.[^\s<>]+', '', strip_valid_links(text))


def text_checks(lang, english, translated, label='', published=False, strict=None):
    """Shared number/factual checks for overlays and the site's translated copy."""
    a, b = comparison_text(english), comparison_text(translated)
    number_a = without_named_ordinals(a)
    number_b = number_comparison_text(lang, number_a, b)
    number_b, interval_errors = swedish_minute_interval_text(lang, number_a, number_b)
    number_b, day_errors = czech_sixth_day_text(lang, number_a, number_b)
    number_b, hour_errors = romanian_hour_text(lang, number_a, number_b)
    number_b = expand_matching_season_years(lang, number_a, number_b)
    expanded = expand_english_seasons(number_a)
    if expanded != number_a and not date_issues(lang, expanded, number_b):
        number_a = expanded
    number_a, number_b = numeric_date_texts(lang, number_a, number_b)
    # An unrelated price of 100 cannot replace a missing "2 h" duration.
    # Century/century-decade spellings retain the existing numeric allowance.
    century_context = bool(re.search(r'\bcentur(?:y|ies)\b|\b[12]\d00s\b', number_a, re.I))
    best = None
    for end_punct in (False, True):
        na, nb = nums(number_a, end_punct), nums(number_b, end_punct, lang)
        missing = missing_numbers(na, nb, century_context=century_context)
        extra = [n for n in (nb - na) if not (13 <= n <= 24 and na[n - 12]) and not (n % 100 == 0 and na[n // 100 + 1])]
        if best is None or (len(missing), len(extra)) < (len(best[0]), len(best[1])):
            best = (missing, extra)
    missing, extra = best
    errs = ([f'numbers missing {missing}'] if missing else []) + interval_errors + day_errors + hour_errors
    # Plan identifiers contain numeric suffixes that may also occur as days;
    # compare the identifier itself rather than letting a day replace it.
    source_plans = Counter(re.findall(r'\bHVN\d+\b', a)) if lang in ('de', 'hu') else Counter()
    target_plans = Counter(re.findall(r'\bHVN\d+\b', b)) if lang in ('de', 'hu') else Counter()
    missing_plans = sorted((source_plans - target_plans).elements())
    if missing_plans:
        errs.append(f'plan identifiers missing {missing_plans}')
    warns = [f'extra numbers {extra}'] if extra else []
    # Every English currency and date must be present in the translation (always an error); the finer
    # expression-by-expression comparison stays a warning on published text unless strict is set.
    errs += currency_presence_issues(lang, a, b) + date_presence_issues(lang, a, b)
    factual = currency_issues(lang, a, b) + date_issues(lang, a, b)
    strict = STRICT_FACT_CHECKS if strict is None else strict
    (warns if published and not strict else errs).extend(factual)
    warns.extend(negation_issues(lang, a, b))
    prefix = f'{label}: ' if label else ''
    return [prefix + m for m in errs], [prefix + m for m in warns]


def pairs(en, tr):
    """(label, english text, translated text) for every translatable string."""
    out = [(k, en.get(k, ''), tr.get(k, '')) for k in ('title', 'description', 'intro', 'answer', 'duration', 'base', 'season', 'cta') if en.get(k)]
    for i, (s, t) in enumerate(zip(en['sections'], tr.get('sections', []))):
        out.append((f'sections[{i}].title', s['title'], t.get('title', '')))
        for j, (p, q) in enumerate(zip(s['paragraphs'], t.get('paragraphs', []))):
            out.append((f'sections[{i}].p{j}', p, q))
        for j, (p, q) in enumerate(zip(s.get('bullets', []), t.get('bullets', []))):
            out.append((f'sections[{i}].b{j}', p, q))
    for i, (f, g) in enumerate(zip(en['faqs'], tr.get('faqs', []))):
        out += [(f'faqs[{i}].q', f['q'], g.get('q', '')), (f'faqs[{i}].a', f['a'], g.get('a', ''))]
    for key, fields in (('food', ('name', 'description', 'whereToLook', 'mealPlan', 'caution')), ('hotelBases', ('note',)),
                        ('offers', ('title', 'location', 'fit')), ('sources', ('label', 'supports'))):
        for i, (f, g) in enumerate(zip(en.get(key, []), tr.get(key, []))):
            out += [(f'{key}[{i}].{k}', f[k], g.get(k, '')) for k in fields if f.get(k)]
    if en.get('airport', {}).get('onward'):
        out.append(('airport.onward', en['airport']['onward'], tr.get('airport', {}).get('onward', '')))
    for key in ('name', 'note'):
        alternative = en.get('airport', {}).get('alternative') or {}
        if alternative.get(key):
            out.append((f'airport.alternative.{key}', alternative[key],
                        (tr.get('airport', {}).get('alternative') or {}).get(key, '')))
    for k in ('text', 'alt'):   # the founder's travel note
        if en.get('experience', {}).get(k):
            out.append((f'experience.{k}', en['experience'][k], tr.get('experience', {}).get(k, '')))
    if en.get('pick'):   # the "MenaVela pick" box
        tp = tr.get('pick', {})
        out.append(('pick.title', en['pick']['title'], tp.get('title', '')))
        for j, (p, q) in enumerate(zip(en['pick']['paragraphs'], tp.get('paragraphs', []))):
            out.append((f'pick.p{j}', p, q))
        for j, (ph, t) in enumerate(zip(en['pick'].get('photos', []), tp.get('photos', []))):
            out.append((f'pick.photos[{j}].alt', ph['alt'], t.get('alt', '')))
    return out


def check(country, lang, slug):
    english_bytes = (ROOT / 'content' / country / 'en' / f'{slug}.json').read_bytes()
    en = json.loads(english_bytes)
    identity_rows = approved_identity_rows(country, lang, slug, english_bytes)
    path = ROOT / 'content' / country / lang / f'{slug}.json'
    try:
        tr = json.loads(path.read_text())
    except json.JSONDecodeError as err:
        return [f'invalid JSON: {err}'], []
    errs, warns = [], []
    if tr.get('sourceModifiedAt') != en['modifiedAt']: errs.append(f'sourceModifiedAt {tr.get("sourceModifiedAt")} != English {en["modifiedAt"]}')
    for k in ('title', 'description', 'keywords', 'intro', 'answer', 'duration', 'base', 'season', 'sections', 'faqs', 'food', 'hotelBases', 'sources', 'photos'):
        if not tr.get(k) and en.get(k): errs.append(f'missing {k}')
    if en.get('offers') and len(tr.get('offers', [])) != len(en['offers']): errs.append('offers count')
    if en.get('cta') and not tr.get('cta'): errs.append('missing cta')
    for k in ('text', 'alt'):
        if en.get('experience', {}).get(k) and not tr.get('experience', {}).get(k): errs.append(f'missing experience.{k}')
    if en.get('pick'):
        tp = tr.get('pick', {})
        if not tp.get('title'): errs.append('missing pick.title')
        if len(tp.get('paragraphs', [])) != len(en['pick']['paragraphs']): errs.append('pick.paragraphs count')
        if len(tp.get('photos', [])) != len(en['pick'].get('photos', [])): errs.append('pick.photos count')
    for k in ('sections', 'faqs', 'food', 'hotelBases', 'sources'):
        if len(tr.get(k, [])) != len(en.get(k, [])): errs.append(f'{k}: {len(tr.get(k, []))} items, English {len(en.get(k, []))}')
    for i, (s, t) in enumerate(zip(en['sections'], tr.get('sections', []))):
        if len(s['paragraphs']) != len(t.get('paragraphs', [])) or len(s.get('bullets', [])) != len(t.get('bullets', [])):
            errs.append(f'sections[{i}]: paragraph/bullet count')
    for pid in en['photos']:
        p = tr.get('photos', {}).get(pid, {})
        if not (p.get('alt') and p.get('caption')): errs.append(f'photo {pid}: alt/caption missing')
    if set(tr.get('photos', {})) - set(en['photos']): errs.append('photos: unknown ids')
    if not 50 <= len(tr.get('description', '')) <= 170: errs.append(f'description length {len(tr.get("description", ""))}')
    if len(tr.get('title', '')) > 80: errs.append(f'title length {len(tr["title"])}')
    if len(tr.get('keywords', [])) < 3: errs.append('fewer than 3 keywords')
    for label, a, b in pairs(en, tr):
        # Preserve deliberately empty source slots for structural parity without
        # requiring translators to invent text that is absent from English.
        if not a.strip():
            if b.strip(): errs.append(f'{label}: translation present for empty English')
            continue
        if not b.strip(): errs.append(f'{label}: empty'); continue
        # sources[].label quotes the publisher and the page title, kept in the page's own language (rules section 13)
        source_label = label.startswith('sources[') and label.endswith('.label')
        if a == b and not source_label and (len(a) > 60 or not label.endswith(('.location', '.label', '.name'))) and len(a) > 25:
            if not is_approved_identity(identity_rows, label, a, b): errs.append(f'{label}: identical to English')
        if a.count('**') != b.count('**'): errs.append(f'{label}: bold markers {a.count("**")} vs {b.count("**")}')
        ta, tb = targets(a, only_valid=True), targets(b, only_valid=True)
        if ta != tb: errs.append(f'{label}: inline links {tb} differ from English {ta} (same targets, same count, same order)')
        new_errs, new_warns = text_checks(lang, a, b, label, tr.get('review', {}).get('status') == 'published')
        errs.extend(new_errs); warns.extend(new_warns)
        b = comparison_text(b)
        hits = ENGLISH.findall(b)
        if len(hits) >= 3: warns.append(f'{label}: English words {hits[:5]}')
    return errs, warns


def report(country, langs):
    bad = 0
    for lang in langs:
        folder = ROOT / 'content' / country / lang
        files = sorted(f for f in folder.glob('*.json') if f.name != 'country.json') if folder.is_dir() else []
        status = Counter()
        for f in files:
            errs, warns = check(country, lang, f.stem)
            st = json.loads(f.read_text()).get('review', {}).get('status', '?') if not errs or 'invalid JSON' not in errs[0] else '?'
            status[st] += 1
            for m in errs: print(f'ERROR {lang}/{f.stem}: {m}'); bad += 1
            for m in warns: print(f'warn  {lang}/{f.stem}: {m}')
        if files: print(f'{lang}: {len(files)} overlays {dict(status)}')
    return bad


def stamp(country, lang, slug):
    """Add bookkeeping to a freshly written overlay: language, English version, status `translated`."""
    en = json.loads((ROOT / 'content' / country / 'en' / f'{slug}.json').read_text())
    path = ROOT / 'content' / country / lang / f'{slug}.json'
    tr = json.loads(path.read_text())
    out = {'lang': lang, 'source': slug, 'sourceModifiedAt': en['modifiedAt']}
    out.update({k: v for k, v in tr.items() if k not in out and k != 'review'})
    out['review'] = tr.get('review') or {'status': 'translated', 'translatedAt': date.today().isoformat(), 'translator': os.environ.get('MENAVELA_TRANSLATOR', 'Claude (direct translation, no MT engine)')}
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')


def mark(level, country, lang, slug):
    errs, _ = check(country, lang, slug)
    if errs:
        sys.exit(f'{lang}/{slug} fails checks: ' + '; '.join(errs))
    path = ROOT / 'content' / country / lang / f'{slug}.json'
    tr = json.loads(path.read_text())
    cur = tr.setdefault('review', {}).get('status', 'translated')
    if ORDER.index(level) > ORDER.index(cur) + 1:
        sys.exit(f'{lang}/{slug} is {cur}; cannot jump to {level}')
    tr['review']['status'] = level
    tr['review'][level + 'At'] = date.today().isoformat()
    path.write_text(json.dumps(tr, ensure_ascii=False, indent=1) + '\n')
    print(f'{lang}/{slug}: {level}')


if __name__ == '__main__':
    args = sys.argv[1:]
    if args[0] == '--stamp':
        country, lang, *slugs = args[1:]
        for slug in slugs:
            stamp(country, lang, slug)
    elif args[0] == '--mark':
        level, country, lang, *slugs = args[1:]
        for slug in slugs:
            mark(level, country, lang, slug)
    else:
        sys.exit(1 if report(args[0], args[1:] or LANGS) else 0)
