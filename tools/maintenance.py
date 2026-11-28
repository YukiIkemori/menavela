"""Monthly maintenance report: links, prices and dated facts in one place.

  python3 tools/maintenance.py [--out DIR] [--today YYYY-MM-DD] [--no-links] [--photos]

Runs, reading only (nothing in content/ is changed):

  tools/linkcheck.py   every external URL in the content and site data (sources, Viator offers, site copy)
  tools/prices.py      every reader-facing price and the age of its check
  tools/freshness.py   deadlines that have passed or are near, and old check dates

and writes <out>/<today>.md (what to act on, most urgent first), <out>/links-<today>.json,
<out>/prices-<today>.json and <out>/freshness/<today>.json/.md. The default --out is .work/maintenance/;
the GitHub workflow `menavela-maintenance.yml` runs this monthly and pushes the files to the
`menavela-maintenance-reports` branch (folder reports/). Rules for acting on the report are in
docs/runbooks/maintenance.md: fix English first, then the same digits in the 14 translations; move a check date
only after a real check; never bulk-refresh modifiedAt or lastReviewed.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linkcheck  # noqa: E402
import prices  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ACK = ROOT / 'docs' / 'runbooks' / 'maintenance-ack.json'


def load_ack(today):
    """Items a person checked and chose to keep: {key: {reason, until}}; an entry stops applying after `until`."""
    if not ACK.exists():
        return {}
    data = json.loads(ACK.read_text()).get('items', {})
    return {k: v for k, v in data.items() if v.get('until', '9999') >= today}


def where(used, n=3):
    """'thailand/bangkok, site/content.json (home.links[2])' for the first n uses."""
    out = []
    for u in used[:n]:
        f, _, path = u.partition(':')
        parts = Path(f).parts
        if len(parts) == 4 and parts[0] == 'content' and parts[2] == 'en':
            out.append(f'{parts[1]}/{Path(f).stem}')
        else:
            out.append(f'{f} ({path})' if path and parts[-1] != 'photos.json' else f)
    more = f' +{len(used) - n}' if len(used) > n else ''
    return ', '.join(dict.fromkeys(out)) + more


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(ROOT / '.work' / 'maintenance'))
    ap.add_argument('--today', default=date.today().isoformat())
    ap.add_argument('--no-links', action='store_true', help='skip the network check (prices and freshness only)')
    ap.add_argument('--photos', action='store_true', help='also check photo provenance pages')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    today = date.fromisoformat(a.today)

    fresh_out = out / 'freshness'
    subprocess.run([sys.executable, str(ROOT / 'tools' / 'freshness.py'), '--today', a.today, '--out', str(fresh_out)],
                   check=True, stdout=subprocess.DEVNULL)
    fresh = json.loads((fresh_out / f'{a.today}.json').read_text())
    pr = prices.scan(today)
    (out / f'prices-{a.today}.json').write_text(json.dumps(pr, ensure_ascii=False, indent=1) + '\n')
    links = None if a.no_links else linkcheck.run(str(out), a.today, a.photos)

    # Drop what docs/runbooks/maintenance-ack.json says was checked and kept (until its date).
    ack = load_ack(a.today)
    acked = Counter()
    for p in pr['prices']:
        if p['category'] != 'current' and f'price:{p["country"]}/{p["slug"]}:{p["path"]}' in ack:
            p['category'] = 'acknowledged'
            acked['price'] += 1
    for x in fresh['items']:
        if f'date:{x["country"]}/{x["slug"]}:{x["path"]}:{x["date"]}' in ack:
            x['category'] = 'acknowledged'
            acked['date'] += 1
    if links:
        for u, r in links['urls'].items():
            if r['status'] != 'ok' and f'link:{u}' in ack:
                r['status'] = 'acknowledged'
                acked['link'] += 1

    md = [f'# MenaVela maintenance report {a.today}', '',
          'Made by `tools/maintenance.py` (read only). Act on **Fix now** first; **Check by hand** needs a browser '
          'before anything changes. How to fix: `docs/runbooks/maintenance.md`.', '']

    # Summary
    fc = Counter(x['category'] for x in fresh['items'])
    pc = Counter(p['category'] for p in pr['prices'])
    md += ['| Check | Result |', '|---|---|']
    if links:
        lc = links['counts']
        md.append(f'| External links ({len(links["urls"])}) | broken {lc.get("broken", 0)}, moved {lc.get("moved", 0)}, '
                  f'blocked {lc.get("blocked", 0)}, script-only {lc.get("script", 0)}, error {lc.get("error", 0)}, ok {lc.get("ok", 0)}; Stay22 endpoint '
                  f'{links["stay22"]["status"]} |')
    else:
        md.append('| External links | not run (--no-links) |')
    md.append(f'| Prices ({len(pr["prices"])}) | old (> {pr["oldDays"]} days) {pc.get("old", 0)}, old price list '
              f'{pc.get("old list", 0)}, recheck (> {pr["recheckDays"]} days) {pc.get("recheck", 0)}; '
              f'price sources to re-read {len(pr["sources"])} |')
    md.append(f'| Dated facts ({fresh["articles"]} guides) | expired {fc.get("expired", 0)}, due within '
              f'{fresh["soonDays"]}/{fresh.get("soonLongDays", fresh["soonDays"])} days {fc.get("soon", 0)}, stale checks {fc.get("stale", 0)} |')
    if acked:
        md.append(f'| Checked and kept (`maintenance-ack.json`) | ' + ', '.join(f'{k} {v}' for k, v in sorted(acked.items())) + ' |')

    # Fix now
    md += ['', '## Fix now', '']
    n0 = len(md)
    if links:
        bad = sorted(((u, r) for u, r in links['urls'].items() if r['status'] == 'broken'),
                     key=lambda ur: (not ur[1].get('repeat'), ur[1]['kind'] != 'offer', ur[0]))
        if bad:
            md += [f'### Broken links ({len(bad)})', '',
                   'Open each in a browser first (a few sites answer 404 to any script). If it is gone, replace the URL '
                   'with the page that now carries the fact (re-read it), or drop the claim. A Viator '
                   'offer whose product is gone: pick a new product or remove the offer. "repeat" = also broken in '
                   f'the previous report ({links["previous"] or "none"}).', '']
            for u, r in bad:
                md.append(f'- {"**repeat** " if r.get("repeat") else ""}{r["kind"]}: {u} — {r["detail"]} — {where(r["used"])}')
            md.append('')
    exp = defaultdict(list)
    for x in fresh['items']:
        if x['category'] == 'expired':
            exp[(x['country'], x['slug'])].append(x)
    if exp:
        md += [f'### Expired dates ({sum(map(len, exp.values()))})', '',
               'The date in the sentence has passed: re-check the fact and rewrite the sentence.', '']
        for (c, s), xs in exp.items():
            for x in xs:
                md.append(f'- {c}/{s} `{x["path"]}` {x["date"]}: {x["text"]}')
        md.append('')
    old = [p for p in pr['prices'] if p['category'] in ('old', 'old list')]
    if old:
        md += [f'### Old prices ({len(old)})', '',
               f'Checked more than {pr["oldDays"]} days ago, or resting on a price list more than a year old. Re-read the '
               'official price, then change the amount or confirm it and date the check.', '']
        for p in sorted(old, key=lambda p: (p['date'] or '', p['country'], p['slug'])):
            label = f'price list dated {p["listed"]}' if p['category'] == 'old list' else f'checked {p["date"]} ({p["basis"]})'
            md.append(f'- {p["country"]}/{p["slug"]} `{p["path"]}` {label}: {p["text"]}')
        md.append('')
    if len(md) == n0:
        md += ['Nothing.', '']

    # Coming up
    md += ['## Coming up', '']
    soon = defaultdict(list)
    for x in fresh['items']:
        if x['category'] == 'soon':
            soon[(x['country'], x['slug'])].append(x['date'])
    rech = defaultdict(list)
    for p in pr['prices']:
        if p['category'] == 'recheck':
            rech[(p['country'], p['slug'])].append(p['date'])
    if soon:
        md += [f'Dates due within {fresh["soonDays"]} days ({fresh.get("soonLongDays", fresh["soonDays"])} for entry and transport; details in `freshness/{a.today}.md`):', '']
        md += [f'- {c}/{s}: ' + ', '.join(sorted(set(ds))) for (c, s), ds in sorted(soon.items(), key=lambda kv: min(kv[1]))]
        md.append('')
    if rech:
        md += [f'Prices checked more than {pr["recheckDays"]} days ago, per guide (oldest first):', '']
        md += [f'- {c}/{s}: {len(ds)} price strings, oldest {min(ds)}' for (c, s), ds in
               sorted(rech.items(), key=lambda kv: min(kv[1]))]
        md.append('')
    if pr['sources']:
        md += [f'Price sources not re-read for {pr["recheckDays"]} days: {len(pr["sources"])} (list in '
               f'`prices-{a.today}.json`, key sources).', '']
    if not (soon or rech or pr['sources']):
        md += ['Nothing.', '']

    # Check by hand
    if links:
        md += ['## Check by hand', '']
        moved = [(u, r) for u, r in links['urls'].items() if r['status'] == 'moved']
        if moved:
            md += [f'Redirected to a home page ({len(moved)}); the page may have been removed:', '']
            md += [f'- {"**repeat** " if r.get("repeat") else ""}{u} — {where(r["used"])}' for u, r in sorted(moved)]
            md.append('')
        for status, text in (('blocked', 'Refused the script (open in a browser; usually fine)'),
                             ('script', 'Built by JavaScript, so the check could not read the content (open each in a browser and re-read the fact)'),
                             ('error', 'Server error, timeout or connection failure (act only if it repeats)')):
            hosts = Counter(u.split('/')[2] for u, r in links['urls'].items()
                            if r['status'] == status)
            if hosts:
                md += [f'{text}: {sum(hosts.values())} URLs on {len(hosts)} sites. Most: '
                       + ', '.join(f'{h} {n}' for h, n in hosts.most_common(12)) + f'. Full list in `links-{a.today}.json`.', '']
        rep = sorted((u, r) for u, r in links['urls'].items() if r['status'] == 'error' and r.get('repeat'))
        if rep:
            md += [f'Errors in this and the previous report ({len(rep)}); open each, and replace or drop it if it is gone:', '']
            md += [f'- {u} — {r["detail"]} — {where(r["used"])}' for u, r in rep[:80]]
            md += ([f'- … {len(rep) - 80} more in `links-{a.today}.json`'] if len(rep) > 80 else []) + ['']
        offers = [u for u, r in links['urls'].items() if r['kind'] == 'offer' and r['status'] in ('blocked', 'error')]
        if offers:
            md += [f'Viator offers that could not be read ({len(offers)} of '
                   f'{sum(r["kind"] == "offer" for r in links["urls"].values())}): Viator often refuses scripts; '
                   'spot-check a few in a browser.', '']

    (out / f'{a.today}.md').write_text('\n'.join(md).rstrip() + '\n')
    print(f'-> {out}/{a.today}.md')
    print('\n'.join(md[4:9]))


if __name__ == '__main__':
    sys.exit(main())
