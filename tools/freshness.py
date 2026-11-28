"""Freshness report: dated facts and time-bound items in every English article.

  python3 tools/freshness.py [--today YYYY-MM-DD] [--out docs/freshness] [--soon 60] [--soon-long 120] [--stale 180]

Reads content/<country>/en/*.json (reader text, sources and review dates; never edits anything) and sorts
what it finds into three lists, per country and article:

  expired   a deadline or change date that has passed: "until 29 October 2026", "valid to …", "refresh after …",
            "from 3 November 2026" (the change has happened, so the sentence describing it is out of date),
            the end of a dated range ("18 August-29 October 2026"), unless check wording ("checked on 15–23 October
            2026") or past-tense wording ("was in effect from 15 June to 20 October 2026") comes before the range
  soon      the same kinds of date, falling within the next --soon days (default 60), or --soon-long days (default
            120) for entry and transport facts: entry-/transport-/trains- guides, route guides ("x-to-y"), and any
            sentence about visas, waivers, K-ETA, arrival cards, timetables, trains, ferries, flights or buses, so
            a rule or timetable that ends on 31 December is listed from early September
  stale     a check date older than --stale days (default 180): "checked on …", "when we checked …",
            sources[].checkedOn, review.factCheckedOn / photosApprovedOn / offersCheckedOn

Dates are read in the forms the guides use: 2026-10-29, 29 October 2026, October 29, 2026, and a range
end "12 April to 25 May 2026" or "18 August-29 October 2026". A month alone ("until October 2026") counts as
the last day of that month. A date with no deadline or check wording before it (history, opening years) is
not listed. A deadline or change date that was already past when the text was checked (a check date in the same
string, else review.factCheckedOn, else modifiedAt) is a version stamp ("fares effective 20 September 2026") or
history, and is not listed either.

Writes <out>/<today>.json (every item) and <out>/<today>.md (counts and the expired / soon items), and prints
the counts. Fixing what it finds is a separate task.
"""
import argparse
import calendar
import json
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MONTHS = {m.lower(): i for i, m in enumerate(calendar.month_name) if m}
MON = '|'.join(calendar.month_name[1:])
DAY_MONTH_YEAR = rf'(\d{{1,2}})\s+({MON})\s+(\d{{4}})'
MONTH_DAY_YEAR = rf'({MON})\s+(\d{{1,2}}),\s+(\d{{4}})'
MONTH_YEAR = rf'({MON})\s+(\d{{4}})'
ISO = r'(\d{4})-(\d{2})-(\d{2})'
# "the end of 2026" / "end of December 2026": the last day of that year or month (Mongolia's waiver is worded so).
END_OF = rf'(?:the\s+)?end\s+of\s+(?:({MON})\s+)?(\d{{4}})\b'
DATE = re.compile(rf'{ISO}|{DAY_MONTH_YEAR}|{MONTH_DAY_YEAR}|{END_OF}|(?<!\d )\b{MONTH_YEAR}', re.I)
# A range whose end is the matched date: "12 April to 25 May 2026", "18 August-29 October 2026", "1–5 May 2026"
RANGE_END = re.compile(rf'(?:\d{{1,2}}(?:\s+(?:{MON}))?(?:\s+\d{{4}})?|\d{{4}}-\d{{2}}-\d{{2}})\s*(?:-|–|—|to|until|through)\s*$', re.I)
# Wording just before a date, nearest first.
CHECK = re.compile(r'(checked(?: on)?|when we checked|as of|listed on|confirmed on|retrieved|accessed|updated on|on)\s*[:,]?\s*$', re.I)
DEADLINE = re.compile(r'(until|till|through|valid (?:to|until|through)|expires?(?: on)?|ends?(?: on)?|closes?(?: on)?|closed until|'
                      r'suspended until|refresh(?:ed)? after|after|before|by|no later than|deadline|runs? to|calendar to|to)\s*[:,]?\s*$', re.I)
CHANGE = re.compile(r'(from|starting|effective(?: from)?|takes effect(?: on)?|opens?(?: on)?|reopens?(?: on)?|begins?(?: on)?|'
                    r'starts?(?: on)?|will (?:close|open|change|move|pass)[^.]{0,30}?(?:on|from)?)\s*[:,]?\s*$', re.I)
# A bare "on" is a check date only after one of these verbs ("Prices were read on 17–23 October 2026").
CHECK_VERB = re.compile(r'(checked|listed|confirmed|stated|published|showed|shown|quoted|read)\b[^.]{0,40}$', re.I)
# A range told in the past tense is history, not a deadline.
PAST = re.compile(r'\b(was|were) in (effect|force)\b[^.;]{0,20}$|\b(ran|lasted|applied)\b[^.;]{0,20}$', re.I)
LONG_SLUG = re.compile(r'^(entry|transport|trains)-|-to-')
LONG_TEXT = re.compile(r'\b(visas?|visa-free|waivers?|exempt(?:ion)?|K-ETA|e-?Arrival|arrival card|e-?visa|immigration|'
                       r'timetables?|schedules?|trains?|railways?|ferry|ferries|flights?|bus(?:es)?)\b', re.I)
SKIP_KEYS = {'photos', 'offers', 'related', 'coordinates', 'slug', 'url', 'address', 'lat', 'lng', 'iata'}


def parse(m):
    g = m.groups()
    try:
        if g[0]:
            return date(int(g[0]), int(g[1]), int(g[2])), 'day'
        if g[3]:
            return date(int(g[5]), MONTHS[g[4].lower()], int(g[3])), 'day'
        if g[6]:
            return date(int(g[8]), MONTHS[g[6].lower()], int(g[7])), 'day'
        if g[10]:
            y, mo = int(g[10]), MONTHS[g[9].lower()] if g[9] else 12
            return date(y, mo, calendar.monthrange(y, mo)[1]), 'month'
        y, mo = int(g[12]), MONTHS[g[11].lower()]
        return date(y, mo, calendar.monthrange(y, mo)[1]), 'month'
    except (ValueError, KeyError):
        return None, None


def strings(node, path=''):
    """(path, text) for every string worth reading; review notes are internal and skipped."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in SKIP_KEYS or (path == '' and k == 'review'):
                continue
            yield from strings(v, f'{path}.{k}' if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings(v, f'{path}[{i}]')
    elif isinstance(node, str):
        yield path, node


def snippet(text, a, b, width=90):
    s, e = max(0, a - width), min(len(text), b + width // 2)
    return ('…' if s else '') + text[s:e].replace('\n', ' ') + ('…' if e < len(text) else '')


def scan_text(text):
    """Yield (kind, date, cue, start, end): kind is check, deadline or change."""
    for m in DATE.finditer(text):
        d, _ = parse(m)
        if not d or not 2000 <= d.year <= 2100:
            continue
        before = text[max(0, m.start() - 45):m.start()]
        r = RANGE_END.search(before)
        if r:
            # What precedes the whole range decides: "checked on 15–23 October 2026" is a check date, "was in effect
            # from 15 June to 20 October 2026" is history; any other range end is a deadline.
            lead = text[max(0, m.start() - len(before) + r.start() - 45):m.start() - len(before) + r.start()]
            c = CHECK.search(lead)
            if c and (c.group(1).lower() != 'on' or CHECK_VERB.search(lead)):
                yield 'check', d, c.group(1).lower(), m.start(), m.end()
            elif not PAST.search(lead):
                yield 'deadline', d, 'range end', m.start(), m.end()
            continue
        for kind, pat in (('check', CHECK), ('deadline', DEADLINE), ('change', CHANGE)):
            c = pat.search(before)
            if c:
                cue = c.group(1).lower()
                if kind == 'check' and cue == 'on' and not CHECK_VERB.search(before):
                    break   # a bare "on <date>" is an event date, not a check
                yield kind, d, cue, m.start(), m.end()
                break


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--today', default=date.today().isoformat())
    ap.add_argument('--out', default=str(ROOT / 'docs' / 'freshness'))
    ap.add_argument('--soon', type=int, default=60)
    ap.add_argument('--soon-long', type=int, default=120, help='horizon for entry and transport facts')
    ap.add_argument('--stale', type=int, default=180)
    a = ap.parse_args()
    today = date.fromisoformat(a.today)
    soon_until, long_until = today + timedelta(days=a.soon), today + timedelta(days=a.soon_long)
    stale_before = today - timedelta(days=a.stale)

    items = []
    for f in sorted(ROOT.glob('content/*/en/*.json')):
        country, slug = f.parts[-3], f.stem
        art = json.loads(f.read_text())
        rev = art.get('review', {})
        for key in ('factCheckedOn', 'photosApprovedOn', 'offersCheckedOn'):
            if rev.get(key):
                d = date.fromisoformat(rev[key])
                if d < stale_before:
                    items.append({'country': country, 'slug': slug, 'category': 'stale', 'kind': 'review', 'date': rev[key],
                                  'path': f'review.{key}', 'text': f'{key} {rev[key]}'})
        for i, src in enumerate(art.get('sources', [])):
            if src.get('checkedOn'):
                try:
                    d = date.fromisoformat(src['checkedOn'])
                except ValueError:
                    continue
                if d < stale_before:
                    items.append({'country': country, 'slug': slug, 'category': 'stale', 'kind': 'source', 'date': src['checkedOn'],
                                  'path': f'sources[{i}].checkedOn', 'text': src.get('label', '')})
        # modifiedAt is the last edit (a travel note, a reworded paragraph), not a fact check, so it dates a text only
        # when the guide has no factCheckedOn.
        art_ref = date.fromisoformat(v) if (v := rev.get('factCheckedOn') or art.get('modifiedAt')) else None
        seen = set()
        for path, text in strings(art):
            if path.startswith('sources[') and path.endswith('.checkedOn'):
                continue
            found = list(scan_text(text))
            # When was this text written? A check date in the same string, else the article's review/modified date.
            checks = [d for kind, d, *_ in found if kind == 'check']
            ref = max(checks) if checks else art_ref
            long = bool(LONG_SLUG.search(slug) or LONG_TEXT.search(text))
            for kind, d, cue, s, e in found:
                if kind == 'check':
                    cat = 'stale' if d < stale_before else None
                elif ref and d <= ref:
                    cat = None      # already past when written: a version date ("effective 20 September 2026") or history
                elif d < today:
                    cat = 'expired'
                elif d <= (long_until if long else soon_until):
                    cat = 'soon'
                else:
                    cat = None
                key = (path, d, cat)
                if not cat or key in seen:
                    continue
                seen.add(key)
                items.append({'country': country, 'slug': slug, 'category': cat, 'kind': kind, 'cue': cue, 'date': d.isoformat(),
                              'path': path, 'long': long, 'text': snippet(text, s, e)})

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    order = {'expired': 0, 'soon': 1, 'stale': 2}
    items.sort(key=lambda x: (x['country'], x['slug'], order[x['category']], x['date'], x['path']))
    counts = defaultdict(lambda: {'expired': 0, 'soon': 0, 'stale': 0})
    for x in items:
        counts[x['country']][x['category']] += 1
    report = {'today': a.today, 'soonDays': a.soon, 'soonLongDays': a.soon_long, 'staleDays': a.stale,
              'articles': len(list(ROOT.glob('content/*/en/*.json'))),
              'counts': dict(sorted(counts.items())), 'items': items}
    (out / f'{a.today}.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n')

    md = [f'# Freshness report {a.today}', '',
          f'Generated by `tools/freshness.py` from {report["articles"]} English articles. **expired** = a deadline or change '
          f'date has passed; **soon** = within {a.soon} days ({a.soon_long} for entry and transport facts); **stale** = checked more than {a.stale} days ago. '
          f'Every item, with its JSON path and text, is in `{a.today}.json`. The tool reads only; fixes are a separate task.', '',
          '| Country | Expired | Soon | Stale |', '|---|---|---|---|']
    for c, n in report['counts'].items():
        md.append(f'| {c} | {n["expired"]} | {n["soon"]} | {n["stale"]} |')
    for cat, title in (('expired', 'Expired'), ('soon', f'Due within {a.soon} days ({a.soon_long} for entry and transport)')):
        md += ['', f'## {title}', '']
        by = defaultdict(list)
        for x in items:
            if x['category'] == cat:
                by[(x['country'], x['slug'])].append(x)
        if not by:
            md.append('None.')
        for (c, s), xs in by.items():
            dates = sorted({x['date'] for x in xs})
            md.append(f'- **{c}/{s}** ({len(xs)}): ' + ', '.join(dates))
    (out / f'{a.today}.md').write_text('\n'.join(md) + '\n')
    tot = {k: sum(n[k] for n in counts.values()) for k in ('expired', 'soon', 'stale')}
    print(f'{report["articles"]} articles: {tot["expired"]} expired, {tot["soon"]} due within {a.soon}/{a.soon_long} days, '
          f'{tot["stale"]} stale (> {a.stale} days) -> {out}/{a.today}.json, .md')


if __name__ == '__main__':
    sys.exit(main())
