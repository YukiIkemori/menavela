"""Open a GitHub Issue when dated facts in the guides are 30 days, and again 7 days, from their deadline.

  python3 tools/freshness_issues.py REPORT.json [--repo OWNER/NAME] [--dry-run]

REPORT.json is the output of tools/freshness.py. Every "soon" item whose date is a deadline or a change date
("until 31 December 2026", "from 1 January 2027") and falls in the next five weeks is grouped by the week (Monday to
Sunday) of that date; one Issue per week and notice is opened ("30-day notice" up to four weeks ahead, then
"7-day notice" in the week itself), listing the guides and the sentences to recheck, so the weekly run opens about two Issues a week. An Issue whose title already exists, open or closed, is not opened again, so the weekly
run (`.github/workflows/menavela-freshness.yml`) can repeat safely. Uses the `gh` CLI (GH_TOKEN in Actions);
--dry-run prints the Issues instead.
"""
import argparse
import json
import subprocess
import sys
from collections import defaultdict
from datetime import date, timedelta

MAX_LINES = 120       # body lines per Issue before "... and N more"


def notice_for(week, today):
    """7 for the current week (Monday to Sunday), 30 for the four weeks after it, else None. Counting in whole weeks
    means every date gets both notices from a weekly run, whichever weekday it falls on."""
    lead = (week - (today - timedelta(days=today.weekday()))).days
    return 7 if lead == 0 else 30 if 0 < lead <= 28 else None


def issues_from_report(report):
    """[(title, body)] for the report, newest notice per date."""
    today = date.fromisoformat(report['today'])
    groups = defaultdict(list)
    for x in report['items']:
        if x['category'] != 'soon' or x['kind'] not in ('deadline', 'change'):
            continue
        d = date.fromisoformat(x['date'])
        week = d - timedelta(days=d.weekday())
        n = notice_for(week, today)
        if n and d >= today:
            groups[(week, n)].append(x)
    out = []
    for (wk, n), xs in sorted(groups.items()):
        dates = sorted({x['date'] for x in xs})
        d = dates[0] if len(dates) == 1 else f'{dates[0]} to {dates[-1]}'
        guides = defaultdict(list)
        for x in xs:
            guides[f"{x['country']}/{x['slug']}"].append(x)
        title = f'Freshness: dated facts in the week of {wk.isoformat()} ({n}-day notice)'
        lines = [f'`tools/freshness.py` on {report["today"]} found {len(xs)} sentences in {len(guides)} English guides whose '
                 f'deadline or change date is **{d}** ({"this week" if n == 7 else "within about a month"}).', '',
                 'Recheck each fact at its official source. If it changed, fix the English guide, then the same digits in the '
                 '14 translations (`tools/translation_numbers.py`), and update or remove the matching notice in '
                 '`site/alerts.json`. Move dates only after a real check (runbook: `docs/runbooks/maintenance.md`).', '']
        body = []
        for g, its in sorted(guides.items()):
            body.append(f'- [ ] **{g}**')
            for x in its:
                body.append(f'  - {x["date"]} `{x["path"]}`: {x["text"]}')
        if len(body) > MAX_LINES:
            body = body[:MAX_LINES] + [f'- ... and {len(body) - MAX_LINES} more lines in the report']
        out.append((title, '\n'.join(lines + body) + f'\n\n<!-- freshness:{wk.isoformat()}:{n} -->\n'))
    return out


def existing_titles(repo):
    r = subprocess.run(['gh', 'issue', 'list', '--repo', repo, '--state', 'all', '--search', 'Freshness: in:title',
                        '--limit', '500', '--json', 'title'], check=True, capture_output=True, text=True)
    return {i['title'] for i in json.loads(r.stdout)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('report')
    ap.add_argument('--repo', default='YukiIkemori/menavela')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    issues = issues_from_report(json.loads(open(a.report).read()))
    if a.dry_run:
        for t, b in issues:
            print(f'=== {t}\n{b}')
        print(f'{len(issues)} Issues (dry run)')
        return 0
    have = existing_titles(a.repo) if issues else set()
    made = 0
    for t, b in issues:
        if t in have:
            print(f'exists: {t}')
            continue
        subprocess.run(['gh', 'issue', 'create', '--repo', a.repo, '--title', t, '--body', b], check=True)
        made += 1
    print(f'{made} Issues opened, {len(issues) - made} already existed')
    return 0


if __name__ == '__main__':
    sys.exit(main())
