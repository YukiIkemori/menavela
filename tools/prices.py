"""Price-age report: every price a reader sees in an English article, and when it was last checked.

  python3 tools/prices.py [--today YYYY-MM-DD] [--recheck 90] [--old 180]

Reads content/<country>/en/*.json (never edits anything). A reader string (body, FAQ, table, budget line; not
sources or review notes) counts as a price when it holds an amount with a currency ("THB 1,200", "¥3,000",
"about USD 30", "450 baht"). Its check date is, first match wins:

  1. a check date in the same string ("checked on 23 October 2026", "when we checked on …"),
  2. the newest checkedOn among the article's sources whose `supports` text holds the same amount,
  3. review.factCheckedOn (the last fact check of the whole guide).

A price older than --recheck days (default 90) is "recheck"; older than --old days (default 180) is "old". A price
whose own list is dated an earlier year ("the 2024 tariff", "2018 price") or more than a year back ("fares as of
March 2025", "last updated on …", "published on …") is "old list" whatever its check date: the operator may have
replaced the list since.
Sources whose `supports` text holds a price and whose checkedOn is older than --recheck days are listed too:
they are what to re-read first.

Returns the result to tools/maintenance.py (which writes the report); run alone, it prints counts per country and
the articles with the oldest prices. Fixing is a separate task: re-read the source, change the amount or keep it,
and set the new check date in the text and in sources[].checkedOn (never move dates without a real check).
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from freshness import scan_text, snippet, strings  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CODES = (r'THB|JPY|US\$|USD|RM|MYR|VND|NT\$|TWD|HK\$|HKD|S\$|SGD|KRW|INR|Rs\.?|PHP|LKR|NPR|IDR|Rp\.?|KHR|LAK|MOP|'
         r'CNY|RMB|UZS|EUR|GBP|AUD|A\$|CAD|CHF|NOK|SEK|DKK|PLN|CZK|HUF|RON')
SYMBOLS = r'[¥₩₹₱₫€£$]'
WORDS = r'baht|yen|won|dong|ringgit|rupiah|rupees?|pesos?|kip|riel|patacas?|yuan|sum|soms?|dollars|euros?|pounds'
NUM = r'\d[\d,.   ]*\d|\d'
PRICE = re.compile(rf'(?:\b(?:{CODES})|{SYMBOLS})\s?({NUM})|\b({NUM})\s?(?:{WORDS}|(?:{CODES})\b)', re.I)
OLD_YEAR = re.compile(r'\b(20\d\d)\s+(?:fares?|prices?|price lists?|price tables?|rates?|tariffs?|fees?)\b|'
                      r'\b(?:fares?|prices?|rates?|fees?)\s+(?:for|in)\s+(20\d\d)\b')
VERSION = re.compile(r'\b((?:re)?published|dated|issued|gazette|announced|effective)\b[^.]{0,40}$', re.I)
HEAD_CURRENCY = re.compile(rf'(?:\b(?:{CODES})\b|{SYMBOLS}|\b(?:{WORDS})\b)', re.I)
READER_SKIP = ('sources[', 'experience.')


def norm(n):
    n = re.sub(r'\.0+$', '', re.sub(r'[,\u202f\u00a0 ]', '', n))
    return n if n.strip('0.') else None


def table_amounts(text):
    """Bare amounts in the columns of a Markdown table whose header names the currency ("| 7 days, about UZS |")."""
    rows = [r for r in text.splitlines() if r.strip().startswith('|')]
    if len(rows) < 3:
        return set()

    def cells(r):
        return [c.strip() for c in r.strip().strip('|').split('|')]
    money = {i for i, h in enumerate(cells(rows[0])) if HEAD_CURRENCY.search(h)}
    out = set()
    for r in rows[2:]:
        for i, c in enumerate(cells(r)):
            if i in money:
                out |= {n for n in map(norm, re.findall(NUM, c)) if n}
    return out


def amounts(text):
    """Normalised amounts in a string: '1,200' and '1200' and '1 200' are the same."""
    out = {n for m in PRICE.finditer(text) if (n := norm(m.group(1) or m.group(2) or ''))}
    return out | table_amounts(text) if '|' in text else out


def scan(today, recheck=90, old=180):
    recheck_before, old_before = today - timedelta(days=recheck), today - timedelta(days=old)
    # A price list counts as old when it names an earlier year, or its own date is over a year back.
    list_before = today - timedelta(days=365)
    prices, sources, articles = [], [], 0
    for f in sorted(ROOT.glob('content/*/en/*.json')):
        country, slug = f.parts[-3], f.stem
        art = json.loads(f.read_text())
        articles += 1
        rev = art.get('review', {})
        fact = date.fromisoformat(rev['factCheckedOn']) if rev.get('factCheckedOn') else None
        src_dates = []          # (amounts, checkedOn) for every source that states a price
        for i, src in enumerate(art.get('sources', [])):
            am = amounts(src.get('supports', ''))
            try:
                d = date.fromisoformat(src.get('checkedOn') or '')
            except ValueError:
                d = None
            if am and d:
                src_dates.append((am, d))
                if d < recheck_before:
                    sources.append({'country': country, 'slug': slug, 'path': f'sources[{i}]', 'date': d.isoformat(),
                                    'category': 'old' if d < old_before else 'recheck', 'label': src.get('label', ''),
                                    'url': src.get('url', ''), 'text': src.get('supports', '')[:200]})
        for path, text in strings(art):
            if path.startswith(READER_SKIP):
                continue
            am = amounts(text)
            if not am:
                continue
            # A check date is when the price was read ("checked on …"); a version date is when the operator issued its
            # list ("data as of …", "last updated on …", "published on …"), which can be old while the check is new.
            checks, versions = [], []
            for kind, d, cue, st, en in scan_text(text):
                if kind != 'check':
                    continue
                version = cue in ('as of', 'updated on') or (cue == 'on' and VERSION.search(text[max(0, st - 50):st]))
                (versions if version else checks).append((d, st, en))
            pm = PRICE.search(text)
            at = (pm.start(), pm.end()) if pm else (0, 0)     # the snippet shows the first price, or the date it rests on
            matched = [d for a, d in src_dates if a & am]
            if checks:
                when, st, en = max(checks)
                basis, at = 'in text', (st, en)
            elif matched:
                when, basis = max(matched), 'source'
            else:
                when, basis = fact, 'guide check'
            listed = None                   # the price list's own date, when the text gives one
            m = OLD_YEAR.search(text)
            named_year = int(next(y for y in m.groups() if y)) if m else None
            if m:
                listed, at = date(named_year, 12, 31), m.span()
            if versions:
                d, st, en = min(versions)
                if listed is None or d < listed:
                    listed, at = d, (st, en)
            if (named_year and named_year < today.year) or (listed and listed < list_before):
                cat = 'old list'
            elif when is None or when < old_before:
                cat = 'old'
            elif when < recheck_before:
                cat = 'recheck'
            else:
                cat = 'current'
            prices.append({'country': country, 'slug': slug, 'path': path, 'category': cat, 'basis': basis,
                           'date': when.isoformat() if when else None, 'listed': listed.isoformat() if listed else None, 'amounts': sorted(am),
                           'text': snippet(text, *at)})
    return {'today': today.isoformat(), 'recheckDays': recheck, 'oldDays': old, 'articles': articles,
            'prices': prices, 'sources': sources}


def summary(r):
    by_country = defaultdict(lambda: defaultdict(int))
    by_article = defaultdict(lambda: {'n': 0, 'due': 0, 'oldest': None})
    for p in r['prices']:
        by_country[p['country']][p['category']] += 1
        a = by_article[(p['country'], p['slug'])]
        a['n'] += 1
        if p['category'] != 'current':
            a['due'] += 1
            if p['date'] and (a['oldest'] is None or p['date'] < a['oldest']):
                a['oldest'] = p['date']
    return by_country, by_article


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--today', default=date.today().isoformat())
    ap.add_argument('--recheck', type=int, default=90)
    ap.add_argument('--old', type=int, default=180)
    a = ap.parse_args()
    r = scan(date.fromisoformat(a.today), a.recheck, a.old)
    by_country, by_article = summary(r)
    print(f'{len(r["prices"])} price strings in {r["articles"]} English articles (recheck > {a.recheck} days, old > {a.old}):')
    for c, n in sorted(by_country.items()):
        print(f'  {c:14} ' + ', '.join(f'{k} {v}' for k, v in sorted(n.items())))
    due = sorted(((k, v) for k, v in by_article.items() if v['due']), key=lambda kv: (kv[1]['oldest'] or '', -kv[1]['due']))
    for (c, s), v in due[:20]:
        print(f'  due: {c}/{s}: {v["due"]} of {v["n"]}, oldest {v["oldest"]}')
    print(f'{len(r["sources"])} price sources older than {a.recheck} days')


if __name__ == '__main__':
    sys.exit(main())
