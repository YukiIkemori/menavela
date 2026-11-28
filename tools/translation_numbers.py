"""Write English-style numbers in each language's own style (run after translating, before the review).

  python3 tools/translation_numbers.py COUNTRY OUT.json LANG [LANG ...]
  python3 tools/patch_strings.py list OUT.json            # applies the list (it checks every string first)

Only a number whose exact English spelling also occurs in the English string at the same path is changed, so
codes, URLs, link targets of [anchor](country/slug) (only the anchor text is converted), decree numbers ("No. 5", "PP 36/2024"), BC years and 12-hour times are left alone.
  DOT    de it es da nl ro   150.000   1,5
  SPACE  fr sv no fi pl cs   150 000 (no-break space)   1,5
  PLAIN4 pt hu               1500 / 15 000   1,5
Named product versions and road/line identifiers are protected by context rules in
`translation_numbers_exceptions.json`; extend those rules rather than disabling decimal conversion.
`translation_check.py` accepts all of these. Run it once per language after the translation is applied.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import ROOT, read_json, scalar_entries, country_entries  # noqa: E402
LINK_TARGET = re.compile(r'(\]\([^()]*\))')   # "](target)" of a link: never rewritten

DOT = {'de', 'it', 'es', 'da', 'nl', 'ro'}
SPACE = {'fr', 'sv', 'no', 'fi', 'pl', 'cs'}
PLAIN4 = {'pt', 'hu'}
# a number like 150,000 / 1,098.75 / 1.5; also right after "Rp", "THB", "LAK", "KHR", "LKR", "NPR", "KRW", "RM" or "VND" and as the second half of a range or a slash pair (10,000-15,000)
TOK = re.compile(r'(?:(?<=Rp)|(?<=THB)|(?<=LAK)|(?<=KHR)|(?<=NPR)|(?<=LKR)|(?<=KRW)|(?<=RM)|(?<=VND)|(?<=INR)|(?<=\d/)|(?<=\d[-–])|(?<![\w.,/:-]))(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+)(?!\w|,\d|\.\d)')
SKIP_AFTER = re.compile(r'^\s?(?:am|pm|a\.m|p\.m)\b', re.I)
# clock times in the English ("05.45 AM", "the 05.45 Yal Devi", "17.00 to 18.00"): never decimals, even when the
# translation drops the AM/PM
HHMM = r'(?:[01]?\d|2[0-3])\.[0-5]\d'
EN_TIME = [re.compile(rf'(?<![\w.,/:$-])({HHMM})(?=\s?(?:am|pm|a\.m|p\.m)\b)', re.I),
           re.compile(r'(?<![\w.,/:$-])(0\d\.[0-5]\d)(?![\w]|,\d|\.\d)'),
           re.compile(rf'(?<![\w.,/:$-])({HHMM}) to ({HHMM})(?![\w]|,\d|\.\d|\s?(?:km|m|kg)\b)'),
           # dash ranges of clock times ("lunch 12.00-3.00 pm", "09.00–21.00"): quarter-hour minutes only, so fare
           # bands ("21.01-28.00 km") and prices ("RM1.50-2.50", after a currency code) still convert
           re.compile(rf'(?<![\w.,/:$-])(?<!USD )(?<!RM )(?<!KRW )((?:[01]?\d|2[0-3])\.(?:00|15|30|45))\s?[-–]\s?((?:[01]?\d|2[0-3])\.(?:00|15|30|45))(?![\w]|,\d|\.\d|\s?(?:km|m|kg|million|billion|%)\b)')]


def en_times(en):
    out = set()
    for rx in EN_TIME:
        for m in rx.finditer(en):
            out.update(g for g in m.groups() if g)
    return out


def style(lang, tok):
    intpart, _, dec = tok.partition('.')
    groups = intpart.split(',')
    if len(groups) > 1:
        if lang in DOT:
            ip = '.'.join(groups)
        elif lang in PLAIN4 and len(groups) == 2 and len(groups[0]) == 1:
            ip = ''.join(groups)
        else:
            ip = ' '.join(groups)
    else:
        ip = intpart
    return ip + (',' + dec if dec else '')


def convert(lang, text, en):
    parts = LINK_TARGET.split(text)
    return ''.join(p if i % 2 else convert_plain(lang, p, en) for i, p in enumerate(parts))


def convert_entry(lang, path, text, en):
    # An unchanged English source label quotes a publication's original title.
    # Its number punctuation belongs to that title, not the overlay's locale.
    if path.startswith('sources[') and path.endswith('.label') and text == en:
        return text
    return convert(lang, text, en)


def convert_plain(lang, text, en):
    entoks = set(TOK.findall(en))
    times = en_times(en)
    identifiers = identifier_spans(text, en)

    def rep(m):
        t = m.group(1)
        if t not in entoks or t in times or SKIP_AFTER.match(text[m.end():]) or any(a <= m.start() and m.end() <= b for a,b in identifiers):
            return t
        before = text[max(0, m.start() - 12):m.start()]
        if 'http' in before or re.search(r'\bBC\s$', before) or re.search(r'\b(?:No|Nr|n°|KM|PP|SE)\.?\s$', before):
            return t
        return style(lang, t)
    return TOK.sub(rep, text)



# Editable, context-bound identifiers. A source match authorises only the same value in a
# matching translated identifier span; an ordinary fare/measurement with that value still converts.
EXCEPTIONS_PATH = Path(__file__).with_name('translation_numbers_exceptions.json')
EXCEPTIONS = [(re.compile(r['source'], re.I), [re.compile(t, re.I) for t in r['targets']])
              for r in json.loads(EXCEPTIONS_PATH.read_text())]


def identifier_spans(text, english):
    spans = []
    for source, targets in EXCEPTIONS:
        values = {m.group('value') for m in source.finditer(english)}
        if not values:
            continue
        for target in targets:
            for match in target.finditer(text):
                if match.group('value') in values:
                    spans.append(match.span('value'))
    return spans

def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    country, out_p, langs = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    photos_p = ROOT / 'content' / country / 'photos.json'
    photos = read_json(photos_p) if photos_p.exists() else {}
    out = []
    for lang in langs:
        for en_p in sorted((ROOT / 'content' / country / 'en').glob('*.json')):
            f = f'content/{country}/{lang}/{en_p.name}'
            if not (ROOT / f).exists():
                continue
            en = dict(scalar_entries(read_json(en_p), photos))
            for path, text in scalar_entries(read_json(ROOT / f)):
                if path.endswith('url'):
                    continue
                new = convert_entry(lang, path, text, en.get(path, ''))
                if new != text:
                    out.append({'file': f, 'path': path, 'old': text, 'new': new})
        f = f'content/{country}/{lang}/country.json'
        if (ROOT / f).exists():
            enc = dict(country_entries(read_json(ROOT / 'content' / country / 'country.json')))
            for path, text in country_entries(read_json(ROOT / f)):
                new = convert(lang, text, enc.get(path, ''))
                if new != text:
                    out.append({'file': f, 'path': path, 'old': text, 'new': new})
    out_p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n')
    by = {}
    for x in out:
        by[x['file'].split('/')[2]] = by.get(x['file'].split('/')[2], 0) + 1
    print(len(out), 'strings', by, '->', out_p)


if __name__ == '__main__':
    main()
