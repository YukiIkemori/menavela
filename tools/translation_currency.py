"""Compare currency occurrences and their attached amounts in a translated string.

The explicit inventory in translation_currency.json excludes airport/agency codes.
Comparison is by currency and Decimal value, accepting prefix/suffix notation and
localized digit/group/decimal separators. A bare $ is deliberately not USD: the
guides also price things in Singapore, Brunei, Hong Kong and Taiwan dollars.
"""
import json
import re
import unicodedata
from collections import Counter, defaultdict
from decimal import Decimal
from functools import lru_cache
from pathlib import Path


CONFIG = json.loads(Path(__file__).with_suffix('.json').read_text())
ALIASES = {alias: code for code, aliases in CONFIG['currencies'].items()
           for alias in [code, *aliases]}
# Word boundaries allow USD10 and 10USD while excluding AUD in VAUD and RM
# in an ordinary word. Longest alternatives prevent overlapping code/symbols.
def _currency_pattern(alias, compact=True):
    escaped = re.escape(alias)
    if not alias[0].isalpha() and alias != '$':
        return escaped + r'(?![^\W\d])'
    bounded = r'(?<![^\W\d])' + escaped + r'(?![^\W\d])'
    # Compact research labels contain "ratesPHP999room" and "pickupPHP500".
    # A lower-case word before an explicit numeric price may run into the code;
    # upper-case airport identifiers such as VAUD must stay outside this rule.
    # Case-insensitive context forms never take the run-in branch: "hours 12"
    # would otherwise read as the rupee abbreviation "rs" before an amount.
    return bounded + r'|(?<=[a-z])' + escaped + r'(?=[ \t]*\d)' if alias != '$' and compact else bounded


CURRENCY = re.compile('|'.join(_currency_pattern(alias)
    for alias in sorted(ALIASES, key=lambda x: (-len(x), x))))
URL = re.compile(r'\b(?:[a-z][a-z0-9+.-]*://|www\.)[^\s<>]+', re.I)
LINK_TARGET = re.compile(r'(?<=\])\([^\n)]*\)')
# Only a full three-digit space/apostrophe group joins adjacent digits. Ordinary
# whitespace between two unrelated numbers must not become one monetary value.
NUMBER = re.compile(r'\d+(?:[\s\u00a0\u202f\u2009\u2007\u2019\']\d{3}(?!\d))*(?:[.,]\d+)*')
GAP = re.compile(r'[\s*+]*(?:[-\u2010-\u2011][\s*+]*)?\Z')
NON_MONEY_UNIT = re.compile(r'\s*(?:%|(?:km|cm|mm|m|kg|g|hours?|heures?|horas?|ore|uur|tim(?:mar)?|timer?|t|godz(?:in[ay]?)?|hod(?:in(?:y)?)?|h(?:rs?)?|Std|Stunden?|min|minutes?|years?|days?|jours?|días?|dias?|zile?|giorn[oi]|dag(?:ar|en|e|er)?|päiv(?:ä|ää)|'
    # Native age and data units also terminate a shared price list.
    r'Stunden?|horas?|Jahr(?:e[ns]?)?|jährig\w*|Tage?[ns]?|ans?|ann[oi]|años?|år(?:ig\w*)?|'
    r'jaar|jaren|jarig\w*|vuosi|vuotta|vuoden|[-\u2010-\u2011]?vuotia\w*|'
    r'rok(?:u|y)?|lat(?:a)?|let|let[ýáéí]\w*|anos?|év(?:es\w*|ig|nél)?|ani|'
    r'oz|ml|GB|MB|Go|Mo|Gt|Mt|lit\w*|week\w*|viik\w*|gram\w*|kil[oó]m\w*|quil[oó]m\w*|'
    r'minu\w*|de\s+minu\w*|perc\w*|ór(?:a|á)\w*|vendég\w*|felnőtt\w*|gyermek\w*|tunt\w*|'
    r'odotusminu\w*|matkustaj\w*|passengers?|slices?|pieces?)\b)', re.I)
SIZE_UNIT = re.compile(r'\s*(?:[-\u2010-\u2014](?:size|koko\w*)\b|(?:cm|kg|mm|g|gram\w*|km|minu\w*)\b)', re.I)
MONTHS = json.loads(Path(__file__).with_name('translation_dates.json').read_text())['months']


@lru_cache(maxsize=16)
def _month_after(lang):
    names = {name for code in ('en', lang) for month in MONTHS.get(code, []) for name in month}
    return re.compile(r'^\.?\s*(?:de\s+)?(?:' + '|'.join(
        re.escape(name) + (r'(?=\.)' if lang == 'cs' and name == 'pro' else '')
        for name in sorted(names, key=len, reverse=True)) + r')(?!\w)', re.I)


@lru_cache(maxsize=16)
def _month_before(lang):
    names = {name for code in ('en', lang) for month in MONTHS.get(code, []) for name in month}
    return re.compile(r'\b(?:' + '|'.join(
        re.escape(name) + (r'(?=\.)' if lang == 'cs' and name == 'pro' else '')
        for name in sorted(names, key=len, reverse=True))
                      + r')\.?\s*(?:de\s+)?\Z', re.I)
OTHER_CODES = '|'.join(re.escape(code) for code in CONFIG['currencies'] if code not in {'SAR', '$'})
LIST_WORDS = '|'.join(re.escape(word) for words in CONFIG['list_words'].values() for word in words)
CODE_BEFORE = re.compile(r'\b(?:' + OTHER_CODES + r')[\s,]*(?:(?:' + LIST_WORDS + r')\s*)?\Z')
CODE_AFTER = re.compile(r'\A[\s,]*(?:(?:' + LIST_WORDS + r')\s*)?(?:' + OTHER_CODES + r')\b')
WORD_ALIASES = {lang: {alias.casefold(): code for code, aliases in currencies.items()
                       for alias in aliases}
                for lang, currencies in CONFIG['word_aliases'].items()}
WORD_CURRENCY = {lang: re.compile(r'(?<!\w)(?:' + '|'.join(
    re.escape(alias) for alias in sorted(aliases, key=lambda x: (-len(x), x))) + r')(?!\w)', re.I)
                 for lang, aliases in WORD_ALIASES.items()}
CONTEXT_WORDS = [(set(rule['currencies']), {
    lang: re.compile('|'.join(_currency_pattern(alias, compact=False) for alias in sorted(forms, key=len, reverse=True)), re.I)
    for lang, forms in rule['forms'].items()}) for rule in CONFIG['context_word_aliases']]


def _plain(text):
    text = LINK_TARGET.sub('', URL.sub('', text))
    # Normalize decimal digits, not whole-string NFKC (which changes fractions).
    return ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                   for c in text).replace('\u066b', '.').replace('\u066c', ',')


def number_context_text(text, lang='en'):
    """Disambiguate source-note grouping before numeric/currency tokenisation.

    A comma followed by whitespace joins a three-digit group only beside an
    amount or measurement context. Explicit route lists and a date's year
    followed by a grouped measurement remain separate numeric claims.
    """
    text = re.sub(r'(?<![\d.,])([12]\d{3}),\s*(?=\d{1,3}(?:,\d{3})+(?!\d))',
                  r'\1; ', text)
    identifiers = re.compile(
        r'\b(?:buses|bus|routes?|lines?|ages|nos?\.?)\s*'
        r'(?P<ids>\d+(?:,\s*\d+)+)', re.I)
    def separate_identifiers(match):
        # A numbered monument followed by a grouped count has one list comma:
        # "No. 473, 10,000 pines" must retain the comma inside 10,000.
        if re.match(r'(?i:no\.?\s)', match.group()) and re.search(
                r',\s+\d{1,3}(?:,\d{3})+(?!\d)', match.group()):
            return re.sub(r',\s+(?=\d{1,3}(?:,\d{3})+(?!\d))',
                          '; ', match.group(), count=1)
        return match.group().replace(',', ';')

    text = identifiers.sub(separate_identifiers, text)
    # A route or line number followed by a separate price is an identifier,
    # not a suffix-code amount: "(route 202, AED 80.75)".
    text = re.sub(
        r'(?i)\b((?:routes?|lines?|ligne|linea|l[ií]nea|linha|linie|linje|lijn|'
        r'rute|linja|linia|linka|j[áa]rat|ruta|rut[ăa]|bus)\s+\d+)\s*,(?=\s*(?:'
        + CURRENCY.pattern + r'))', r'\1;', text)
    if lang != 'en':
        return text
    grouped = re.compile(r'(?<![\d.,])\d{1,3}(?:,[ \t\u00a0\u202f]+\d{3})+(?!\d)')

    def join(match):
        before, after = text[:match.start()], text[match.end():]
        # Never start inside a native space-grouped amount. In French
        # "224 000, 316 000", the comma separates two complete prices.
        if re.search(r'\d[ \t\u00a0\u202f]+\Z', before):
            return match.group()
        immediate = list(CURRENCY.finditer(before + match.group()))
        prefix = bool(immediate and immediate[-1].end() <= len(before)
                      and not before[immediate[-1].end():].strip(' *+'))
        # A price followed by a separate data allowance, age or duration is
        # not one large amount: "USD 50, 100 GB" / "USD 50, 100 days".
        duration_range = re.match(
            r'\s*[-–—]\s*\d+(?:[.,]\d+)?\s*'
            r'(?:hours?|minutes?|days?|weeks?|months?|years?)\b', after, re.I)
        if prefix and (duration_range or re.match(
                r'\s*(?:GB|MB|hours?|minutes?|years?|days?|aged?|km|m|ha|kg|g|visitors?|passengers?)\b',
                after, re.I)):
            right = re.split(r',[ \t\u00a0\u202f]+', match.group())[-1]
            last = list(re.finditer(r',[ \t\u00a0\u202f]+', match.group()))[-1]
            return re.sub(r',[ \t\u00a0\u202f]+', ',', match.group()[:last.start()]) + '; ' + right
        if re.match(r'\s*(?:GB|MB|hours?|minutes?|years?|days?|aged?)\b', after, re.I):
            return match.group()
        # These comma-separated identifiers precede a distinct measurement.
        # "Exit 2, 203 m", "T2, 850 m", "founded in 660, 330 m" and a
        # duration "02 h 30, 112 km" are not thousands-grouped measurements.
        if re.match(r'\s*(?:km|m|ha|kg|g)\b', after, re.I) and re.search(
                r'(?i:(?:\b(?:exit|gate|platform|terminal|factor)\s*|\b(?:founded|built|established)\s+in\s*|\d\s*h\s*|[A-Za-z]|:)\Z)',
                before):
            return match.group()
        # The minutes of an "02 h 30" duration followed by a distance: "02 h 30, 112 km".
        if re.match(r'\s*(?:km|m)\b', after, re.I) and re.search(r'\d\s*h\s*\Z', before):
            return match.group()
        # Three comma/conjunction-separated prices are a list, not a large
        # amount followed by a second price: "LKR 850, 450 and 220 rupees".
        conjunctions = '|'.join(re.escape(w) for words in CONFIG['list_words'].values() for w in words)
        if re.match(r'\s+(?:and|or|' + conjunctions + r')\s+\d', after, re.I):
            return match.group()
        # A list of price ranges is not one grouped amount: in "TRY 200–400, 400–600"
        # the comma ends the first range and the next number starts a second one.
        if re.search(r'\d\s*[-–—]\s*\Z', before) and re.match(r'\s*[-–—]\s*\d', after):
            return match.group()
        clause = re.split(r'[;!?\n]', before)[-1]
        inherited_money = bool(CURRENCY.search(clause) and (
            re.search(r'[-–—/]\s*\Z', before)
            or re.search(r'\bone way,\s*\Z', before, re.I)
            or re.search(r'\bincluding\s+\d+\s+\w+\s*\Z', before, re.I)
            or re.search(r'\d{1,3},\s*\d{3}\s*[-–—]\s*\d{1,3},\s*\d{3}\s*\([^)]*\)\s+and\s*\Z', before, re.I)))
        money = prefix or inherited_money or bool(CURRENCY.match(after.lstrip(' *'))) or bool(re.match(
            r'\s*(?:tenge|soms?|rupees?|yen|dollars?|euros?|pounds?)\b', after, re.I))
        quantity = bool(re.match(r'\s*(?:km|m|ha|kg|g|visitors?|passengers?)\b', after, re.I))
        # A repeated count can inherit its unit, like "2, 000 visitors on
        # weekdays and up to 6, 000 at weekends".
        quantity |= bool(re.search(r'\b(?:visitors?|passengers?)\b', clause, re.I)
                         and re.match(r'\s+at\s+weekends?\b', after, re.I))
        room = bool(re.search(r'\b(?:room|standard|deluxe|tariff|rate)\b', clause, re.I)
                    and re.match(r'\s+(?:single|double|per\s+day)\b', after, re.I))
        return re.sub(r',[ \t\u00a0\u202f]+', ',', match.group()) if money or quantity or room else match.group()

    return grouped.sub(join, text)


def _values(token, english):
    """Possible exact values; a translated 1.234 can retain English decimals.

    A single separator before three digits is ambiguous across the supported
    locales. Preserve both interpretations in the translation and resolve it
    against the English amount. English comma grouping and decimal dots are
    unambiguous; mixed punctuation also covers quoted Indonesian notation.
    """
    token = re.sub(r'[\s\u2019\']', '', token)
    if ',' in token and '.' in token:
        decimal = ',' if token.rfind(',') > token.rfind('.') else '.'
        grouping = '.' if decimal == ',' else ','
        normalized = token.replace(grouping, '').replace(decimal, '.')
        if not re.fullmatch(r'\d+(?:\.\d+)?', normalized):
            return frozenset()
        return frozenset([Decimal(normalized)])
    separator = ',' if ',' in token else '.' if '.' in token else None
    if separator is None:
        return frozenset([Decimal(token)])
    parts = token.split(separator)
    # Western and Indian grouping, including 1,00,000 and 1.00.000.
    grouped = (len(parts[-1]) == 3 and 1 <= len(parts[0]) <= 3
               and (all(len(p) == 3 for p in parts[1:-1])
                    or (len(parts[0]) <= 2
                        and all(len(p) == 2 for p in parts[1:-1]))))
    if len(parts) > 2:
        return frozenset([Decimal(''.join(parts))]) if grouped else frozenset()
    decimal_value = Decimal(token.replace(separator, '.'))
    if english:
        return frozenset([Decimal(''.join(parts)) if separator == ',' and grouped
                          else decimal_value])
    if grouped:
        return frozenset([decimal_value, Decimal(''.join(parts))])
    return frozenset([decimal_value])


def _range_separator(text, lang):
    words = CONFIG['range_words'].get(lang, []) + CONFIG['list_words'].get(lang, [])
    # English source spelling may remain in a quoted operator's label.
    alternatives = ['to', 'and', 'or', *words]
    if lang == 'es':
        alternatives.append('u')   # "o" becomes "u" before an /o/ sound: 1.000 u 800.
    if lang == 'nl':
        alternatives.append('naar')
    if lang == 'pt':
        alternatives.append('para')
    if lang == 'ro':
        alternatives.append('la')  # "de la KGS 200 la 250".
    if lang == 'fi':
        # Finnish writes a from/to price range with cases rather than a
        # dash: "KZT 16 723:sta 25 228:aan". Only the elative from-case
        # can itself connect the endpoints; a possessive :n cannot.
        if re.fullmatch(r'\s*:(?:sta|stä)\s*', text, re.I):
            return True
        text = re.sub(r'^\s*:[a-zäö]+', '', text, flags=re.I)
    if lang == 'hu':
        # Inflected amounts retain the shared currency: "3000-et, 8984-et
        # vagy 11 125-öt", and "200-ról 250-re" is a price change.
        if re.fullmatch(r'\s*-(?:ról|ről)\s*', text, re.I):
            return True
        text = re.sub(r'^\s*-(?:et|öt|at|ot|t)\b', '', text, flags=re.I)
    pattern = r'[\s*]*(?:[-\u2010-\u2014/]|,?[\s*]*(?:' + '|'.join(
        re.escape(word) for word in alternatives) + r')|,)[\s*]*'
    return re.fullmatch(pattern, text, re.I) is not None


def _non_money_unit(after, lang):
    return bool(NON_MONEY_UNIT.match(after)
        or lang == 'hu' and re.match(r'\s*(?:óra|órát|perc|percet|éves|év)\b', after, re.I)
        or lang == 'ro' and re.match(r'\s*(?:de\s+)?(?:minute|ore)\b', after, re.I))


def _non_money(number, text, lang):
    after = text[number.end():]
    before = text[:number.start()]
    # The digits in a product code such as FRL16-1 are not a suffix price
    # in "FRL16-1 BND 155". Keep compact currency notation (BND155) valid.
    identifier = re.search(r'\b[A-Za-z][A-Za-z0-9]*(?:[-\u2010-\u2011][A-Za-z0-9]+)*[-\u2010-\u2011]?\Z', before)
    if identifier and not CURRENCY.fullmatch(identifier.group()):
        return True
    # Hungarian room capacity (3–6 fős) is a count, not a shared price.
    # főnként instead means per person and can follow a monetary amount.
    if lang == 'hu' and (re.match(r'\s*fős\b', after, re.I) or
            re.match(r'\s*[-–—]\s*\d+\s*fős\b', after, re.I)):
        return True
    # A digit at the end of a hyphenated product identifier (Combi-2,
    # FRL16-1) is not a price immediately before a currency code.
    if re.search(r'(?<!\w)[^\W\d_]\w*[-\u2010\u2011]\Z', before):
        return True
    # A numeric suffix in a product identifier is not an adjacent price;
    # compact currency prefixes such as USD50 remain monetary amounts.
    identifier = re.search(r'[A-Z]{3,}\Z', before)
    if identifier and not CURRENCY.fullmatch(identifier.group()):
        return True
    unit = _non_money_unit(after, lang)
    # German "an Beispielterminen" follows a price. French singular "an"
    # means a year, but must not suppress that German monetary endpoint.
    if unit and lang == 'de' and re.match(r'^\s*an\b', after, re.I):
        unit = False
    if unit:
        return True
    if lang == 'fi' and re.match(r'[-\u2010-\u2011]koon\b', after, re.I):
        return True  # A 160-koon parcel is a size category beside the fare.
    if lang == 'hu' and re.match(
            r'^-(?:es|as|os|ös)\s+(?:(?:a|az)\s+)?(?:busz|marsrutka)', after, re.I):
        return True  # "KGS 20, 109-es a buszállomástól": a route, not a fare.
    month_date = _month_after(lang).match(after)
    # A grouped fare or an amount such as 646 can precede a named month.
    # Only an actual day or ungrouped calendar year ends a shared price list.
    if month_date and re.fullmatch(r'(?:0?[1-9]|[12]\d|3[01]|[12]\d{3})', number.group()):
        return True
    if lang == 'de' and re.match(r'\s*(?:Tag(?:e[ns]?)?|Stunde[ns]?)\b', after, re.I):
        return True
    if lang == 'fi' and re.match(r'\s*peräkkäistä\s+päivää\b', after, re.I):
        return True
    if _month_before(lang).search(before):
        return True
    if re.search(r'\b(?:Level|Terminal|Line|Gates?|portes?|puertas?|Ausg(?:ang|änge(?:n)?)|utgang(?:er)?|Platform|buss?|autobus(?:u)?|autocarro|Phase|Fase|Faza|Fazele|aged|age)\s*\Z', before, re.I):
        return True
    # A gate range immediately before a fare is still location information:
    # "between Gates 4 and 7, THB 50" / "entre les portes 4 et 7, THB 50".
    if re.search(r'\b(?:Gates?|portes?|puertas?|Ausg(?:ang|änge(?:n)?)|utgang(?:er)?)\s+\d+\s+(?:and|et|y|und|og)\s*\Z', before, re.I):
        return True
    # French "jour 6 à KZT 3 000" and "n° 92 à KZT 120" introduce
    # itinerary/route identifiers, not a second endpoint of a price range.
    if lang == 'fr' and re.search(r'(?:\b(?:jour|ligne|bus)|\bn[°º])\s*\Z', before, re.I):
        return True
    if lang == 'es' and re.search(r'(?:\b(?:d[ií]a|l[ií]nea|autob[uú]s)|\bn\.?[°º])\s*\Z', before, re.I):
        return True
    if lang == 'it' and re.search(r'(?:\b(?:giorno|linea|autobus)|\bn(?:\.|[°º]))\s*\Z', before, re.I):
        return True
    # Danish/Norwegian "bus nr. 92 til KZT 120" uses til (also a range word) to
    # introduce the fare. The explicitly numbered route is not another price.
    if lang in ('da', 'no') and re.search(r'\bnr\.?\s*\Z', before, re.I):
        return True
    # "bussi nro 92, KZT 120" labels a route, not another price in the
    # comma-separated list. Ordinary Finnish price ranges keep both values.
    if lang == 'fi' and re.search(r'\bnro\.?\s*\Z', before, re.I):
        return True
    # Portuguese "no dia 6 a KZT 3 000" labels an itinerary day.
    # Keep genuine "KZT 6 a KZT 3 000" ranges monetary.
    if lang == 'pt' and re.search(r'\bdia\s*\Z', before, re.I):
        return True
    if lang == 'ro' and re.search(r'\bziua\s*\Z', before, re.I):
        return True  # "ziua 6, la KZT 3.000" labels the day, not a price.
    # "65 or over ¥200" is an age followed by a fare, not two yen prices.
    # Require the next explicit price so ordinary "¥65 or over" stays money.
    senior = re.match(r'\s+(?:or\s+(?:over|older)|ans?\s+et\s+plus|'
                      r'(?:años?\s+)?o\s+más|(?:anos?\s+)?ou\s+mais|'
                      r'år(?:\s+(?:och|og)\s+(?:äldre|eldre|derover))?)\s*', after, re.I)
    if senior:
        currency = CURRENCY.match(after, senior.end())
        if currency and re.match(r'[\s*]*\d', after[currency.end():]):
            return True
    # Bare age limits can sit directly before a repeated price code. Require
    # child context so an ordinary "under 10 USD" budget remains an amount.
    if re.search(r'\b(?:children|child|bambin[oi]|niñ[oa]s?|kinderen|kind)\b[^.;:!?]{0,60}'
                 r'\b(?:under|over|below|above|inferiore\s+a|superiore\s+a|'
                 r'menores?\s+de|mayores?\s+de|jonger\s+dan|ouder\s+dan|'
                 r'onder(?:\s+de)?)\s*\Z', before, re.I):
        following = after.lstrip(' \t*')
        currency = CURRENCY.match(following)
        # "Children under 10 USD" can mean a price. Only disambiguate that
        # suffix code as an age when it heads another amount: "under 10 USD 15".
        if not currency or re.match(r'[\s*+]*\d', following[currency.end():]):
            return True
    # "Free under 3, and ¥200" introduces an age, not a shared yen price.
    if re.search(r'\bfree\s+(?:under|below)\s*\Z', before, re.I):
        return True
    if re.search(r'\b(?:aged?|ages)\s*(?:\d+\s*(?:[-\u2010-\u2014]|to)\s*)?\Z', before, re.I):
        return True
    if lang == 'ro' and re.search(r'\bautobuz(?:ul)?\s*(?:nr\.?\s*)?\Z', before, re.I):
        return True
    # "2 h 55 and KGS 679" gives a duration and a separate fare. Keep
    # "2 h 55 GBP" eligible as an explicitly suffixed 55-pound price.
    if re.fullmatch(r'[0-5]?\d', number.group()) and re.search(r'\b\d+\s*(?:h|Std\.?)\s*\Z', before, re.I):
        following = re.match(r'\s+(?:and|und|et|y|e|en)\s*', after, re.I)
        currency = CURRENCY.match(after, following.end()) if following else None
        if currency and re.match(r'\s*\d', after[currency.end():]):
            return True
    # Bare child-age ranges ("kinderen van 7 tot 14", "børn på 7 til 14")
    # need a separate following fare before excluding the age endpoint.
    if ((lang == 'nl' and re.search(r'\bkinderen\s+van\s+\d+\s+tot\s*\Z', before, re.I))
            or (lang == 'da' and re.search(r'\bbørn\s+på\s+\d+\s+til\s*\Z', before, re.I))
            or (lang == 'no' and re.search(r'\bbarn\s+fra\s+\d+\s+til\s*\Z', before, re.I))):
        following = after.lstrip()
        currency = CURRENCY.match(following)
        if currency and re.match(r'\s*\d', following[currency.end():]):
            return True
    # A clock has a valid hour and two minute digits. "2026:596–959 GBP"
    # introduces a dated fare range, not minute 596 of a clock.
    if ((re.search(r'(?<!\d)(?:[01]?\d|2[0-3]):\Z', before)
         and re.fullmatch(r'[0-5]\d', number.group()))
            or (re.fullmatch(r'(?:[01]?\d|2[0-3])', number.group())
                and re.match(r':[0-5]\d(?!\d)', after))):
        return True
    # Finnish dot-separated clocks need an explicit clock label, so ordinary
    # decimal amounts such as "17.00 USD" remain monetary values.
    if (lang == 'fi' and re.fullmatch(r'(?:[01]?\d|2[0-3])\.[0-5]\d', number.group())
            and re.search(r'\b(?:klo|kello)\.?\s*(?:(?:[01]?\d|2[0-3])\.[0-5]\d'
                          r'\s*[-–—]\s*)?\Z', before, re.I)):
        return True
    # A comma can introduce the next overstay age/duration bracket rather than
    # another price: "VND 10,000,000, 30 to under 60 days ...".
    ro_range = r'la\s*|' if lang == 'ro' else ''
    next_range = re.match(r'\s*(?:' + ro_range + r'[-\u2010-\u2014]|to\s+(?:under\s+)?|à\s*|a\s*|až\s*|tot\s*|til\s*)'
                          r'\s*\d+(?:[.,]\d+)?', after, re.I)
    return bool(next_range and _non_money_unit(after[next_range.end():], lang))


def _inventory(text, lang, english=False, allowed_words=None):
    text = number_context_text(_plain(text), 'en' if english else lang)
    if lang == 'hu':
        # Keep a plan ID separate from its space-grouped, suffix-code fare:
        # "HVN7 120 000 VND" is ID 7 followed by VND 120000.
        text = re.sub(r'\b(HVN\d+)\s+(?=\d{1,3}(?:[\s\u00a0\u202f]\d{3})+\s+VND\b)',
                      r'\1: ', text)
    tokens = []
    for token in CURRENCY.finditer(text):
        if token.group() in {'SR', 'QR', 'BD'}:
            # Gulf abbreviations are prices only beside an amount. QR also
            # appears in QR codes and as the Qatar Airways flight prefix.
            before, after = text[:token.start()], text[token.end():]
            if token.group() == 'QR' and (re.match(r'[-\s]+codes?\b', after, re.I)
                                          or re.search(r'\bflights?\s*\Z', before, re.I)):
                continue
            if not (re.match(r'[\s*]*\d', after) or re.search(r'\d[\s*]*\Z', before)):
                continue
        if token.group() == 'SAR':
            # Hong Kong/Macao SAR means Special Administrative Region. The
            # Saudi riyal occurs in the site's exchange-rate currency list.
            before, after = text[:token.start()], text[token.end():]
            if re.search(r'(?:Hong\s*Kong|Maca[ou])\s*\Z', before, re.I):
                continue
            if not (re.match(r'[\s*]*\d', after)
                    or re.search(r'\d[\s*]*\Z', before)
                    or CODE_BEFORE.search(before) or CODE_AFTER.match(after)):
                continue
        if token.group() in {'Nu', 'Nu.'}:
            # Romanian "Nu" (no) and Dutch "Nu" (now) are ordinary words.
            # Accept the Bhutan abbreviation beside an amount or in the site's
            # explicit "(Nu, BTN)" currency definition, never by capitals alone.
            before, after = text[:token.start()], text[token.end():]
            definition = text[max(0, token.start() - 10):token.end() + 10]
            next_amount = re.match(r'[\s*]*(\d+(?:[\s.,]\d+)*)[\s*]*', after)
            if next_amount:
                following_code = CURRENCY.match(after[next_amount.end():])
                if following_code and ALIASES[following_code.group()] != 'BTN':
                    # Romanian "Nu 20 USD" means "not 20 USD", not a second
                    # Bhutan currency amount sharing the dollar price.
                    continue
            if not (re.match(r'[\s*]*\d', after)
                    or re.search(r'\d[\s*]*\Z', before)
                    or re.search(r'\b(?:Nu\.?[\s,/]+BTN|BTN[\s,/]+Nu\.?)\b', definition)):
                continue
        tokens.append(token)
    coded = [(token, ALIASES[token.group()], False) for token in tokens]
    if english:
        allowed_words = {code for _, code, _ in coded}
    for family, patterns in CONTEXT_WORDS:
        candidates = family.intersection(allowed_words or set())
        if len(candidates) == 1 and lang in patterns:
            code = next(iter(candidates))
            for token in patterns[lang].finditer(text):
                # Qualified native aliases already cover the complete phrase.
                if any(a.start() <= token.start() < a.end()
                       for a in WORD_CURRENCY.get(lang, re.compile(r'(?!)')).finditer(text)):
                    continue
                coded.append((token, code, not english))
    if not english and lang in WORD_CURRENCY:
        for token in WORD_CURRENCY[lang].finditer(text):
            code = WORD_ALIASES[lang][token.group().casefold()]
            if code in (allowed_words or set()):
                coded.append((token, code, True))
    counts = Counter()
    bare_words = Counter()
    amounts = defaultdict(list)
    if not coded:
        return counts, amounts
    numbers = []
    for number in NUMBER.finditer(text):
        # "¥5 780 160-size case" has a grouped fare followed by a separate
        # measurement. A unit on the final group disambiguates the whitespace.
        last_group = re.search(r'\s+(\d{3})\Z', number.group())
        if last_group and SIZE_UNIT.match(text[number.end():]):
            split = number.start() + last_group.start()
            numbers.extend([NUMBER.match(text, number.start(), split),
                            NUMBER.match(text, number.start() + last_group.start(1), number.end())])
        else:
            numbers.append(number)
    bindings = []
    owners = {}
    for index, (currency, code, word) in enumerate(coded):
        # The first endpoint is immediately adjacent, with optional whitespace
        # and emphasis. Do not associate numbers elsewhere in the sentence.
        right = next((i for i, n in enumerate(numbers)
                      if n.start() >= currency.end()), None)
        left = next((i for i in range(len(numbers) - 1, -1, -1)
                     if numbers[i].end() <= currency.start()), None)
        right_gap = text[currency.end():numbers[right].start()] if right is not None else None
        has_right = right is not None and (GAP.fullmatch(right_gap)
            or re.fullmatch(r'\s*(?:notes|de|di)\s*', right_gap, re.I))
        has_left = left is not None and GAP.fullmatch(text[numbers[left].end():currency.start()])
        # In "KZT 1.298 + KZT 433", the preceding amount already belongs
        # to its prefix code. A repeated ISO code cannot steal it merely
        # because translated prices may also use suffix notation.
        if has_left and left in owners:
            has_left = False
        # "USD-to-GBP conversion rate 0.75" and "USD vers GBP de 0,75"
        # attach the same rate to the destination code. Keep its value checked.
        if right is not None and index and re.fullmatch(
                r'\s*(?:(?:(?:inverse|conversion|exchange)\s+)?rate|-Kurses\s+von|-kurs|'
                r'-(?:kurssin\s+käänteislukua?|muuntokurssi)|fordított\s+árfolyam)\s*',
                right_gap, re.I):
            previous = coded[index - 1][0]
            if re.fullmatch(r'[\s-]*(?:to|zu|vers|a|til)[\s-]*',
                            text[previous.end():currency.start()], re.I) or (
                    lang in ('fi', 'hu') and re.fullmatch(
                        r'\s*(?:[-–]|:n)\s*' if lang == 'fi' else r'\s*[-–]\s*',
                        text[previous.end():currency.start()])):
                has_right = True
        if has_left and _non_money(numbers[left], text, lang):
            has_left = False
        # In a translated "1 049 USD 4. June", the left number is the fare,
        # while the immediately following number starts its validity date.
        right_date = has_right and _non_money(numbers[right], text, lang)
        prefix_notation = (not currency.group()[0].isalpha() or currency.group().endswith('$')
                           or currency.group() in {'Nu', 'Nu.', 'RM', 'Rp'})
        left_year = has_left and re.fullmatch(r'(?:19|20)\d{2}', numbers[left].group())
        if has_left and (not has_right or (not english and
                (right_date or not (prefix_notation or left_year)))):
            selected, direction = left, -1
        elif has_right:
            selected, direction = right, 1
        else:
            bindings.append(None)
            if word:
                bare_words[code] += 1
            else:
                counts[code] += 1
            continue
        if word and selected in owners:
            bindings.append(None)
            bare_words[code] += 1
            continue
        bindings.append(selected)
        owners[selected] = index
    claimed = set()
    for index, ((currency, code, word), selected) in enumerate(zip(coded, bindings)):
        if selected is None:
            continue
        selected_numbers = {selected}
        # A currency can head, trail or appear before the last item of a price
        # list. Stop at another token's directly attached price to avoid counting
        # USD10 + USD10 as three amounts when walking the shared list.
        for direction in (-1, 1):
            current = selected
            while 0 <= current + direction < len(numbers):
                following = current + direction
                a, b = sorted([current, following])
                start, end = numbers[a].end(), numbers[b].start()
                gap = text[start:end]
                if start <= currency.start() and currency.end() <= end:
                    if direction == 1 and numbers[selected].end() <= currency.start():
                        break
                    gap = text[start:currency.start()] + text[currency.end():end]
                if (following in claimed
                        or following in owners and owners[following] != index
                        or not _range_separator(gap, lang)
                        or _non_money(numbers[following], text, lang)):
                    break
                selected_numbers.add(following)
                current = following
        attached = 0
        for selected in sorted(selected_numbers):
            number = numbers[selected]
            values = _values(number.group(), english)
            if values:
                amounts[code].append(values)
                attached += 1
                claimed.add(selected)
        if word and not attached:
            bare_words[code] += 1
        else:
            counts[code] += max(1, attached)
    # A natural currency name may replace a bare English ISO-code mention.
    # Extra names in prose do not create extra monetary claims; attached prices
    # above always retain their full value and multiplicity checks.
    for code, count in bare_words.items():
        counts[code] += min(count, max(0, allowed_words.get(code, 0) - counts[code]))
    return counts, amounts


def _same_amounts(expected, actual):
    """Match multisets without a greedy choice losing ambiguous separators."""
    if len(expected) != len(actual):
        return False
    assigned = {}

    def match(i, seen):
        for j, value in enumerate(actual):
            if j in seen or not expected[i].intersection(value):
                continue
            seen.add(j)
            if j not in assigned or match(assigned[j], seen):
                assigned[j] = i
                return True
        return False

    return all(match(i, set()) for i in range(len(expected)))


def _display(amounts):
    return '[' + ', '.join('/'.join(str(v) for v in sorted(values))
                           for values in amounts) + ']'


@lru_cache(maxsize=100_000)
def _english_inventory(text):
    return _inventory(text, 'en', english=True)


def currency_issues(lang, english, translated):
    """Return warning/error-ready messages; this function does not set severity."""
    source_counts, source_amounts = _english_inventory(english)
    if not source_counts:
        return []
    target_counts, target_amounts = _inventory(translated, lang, allowed_words=source_counts)
    issues = []
    missing = sorted((source_counts - target_counts).elements())
    extra = sorted((target_counts - source_counts).elements())
    if missing:
        issues.append(f'currency missing {missing}')
    if extra:
        issues.append(f'currency extra {extra}')
    for code in sorted(source_counts.keys() & target_counts.keys()):
        expected, actual = source_amounts[code], target_amounts[code]
        if not _same_amounts(expected, actual):
            issues.append(f'currency/value mismatch {code}: English {_display(expected)}'
                          f' vs translation {_display(actual)}')
    return issues


def currency_presence_issues(lang, english, translated):
    """Currencies of the English string that do not occur in the translation at all (always an error).

    currency_issues() above also compares counts and attached amounts and stays a warning; the amounts
    themselves are covered by the number check in translation_check.py.
    """
    source, _ = _english_inventory(english)
    if not source:
        return []
    target, _ = _inventory(translated, lang, allowed_words=source)
    missing = sorted(set(source) - set(target))
    return [f'currency not found: {missing}'] if missing else []
