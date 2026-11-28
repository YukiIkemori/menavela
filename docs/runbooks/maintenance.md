# Monthly maintenance: links, prices, dated facts

One report tells what on the site has gone out of date. It is built by `tools/maintenance.py`, which only reads;
every fix is a normal edit and PR.

## Where the report comes from

- `.github/workflows/menavela-maintenance.yml` runs on the 28th of each month (18:00 UTC) and on demand
  (Actions → "MenaVela maintenance report" → Run workflow; untick "links" for a two-minute run without the network
  check). It pushes `reports/<date>.md` and the JSON files to the branch `menavela-maintenance-reports`, and copies
  the report into the run summary. It never touches `main` or the deploy.
- Locally or in a Claude session: `python3 tools/maintenance.py` (writes to `.work/maintenance/`), or
  `--no-links` for prices and dates only. The parts run alone too: `tools/linkcheck.py`, `tools/prices.py`,
  `tools/freshness.py`.
- The monthly review on the 1st (the scheduled freshness check) reads the newest report on that branch.
- Weekly deadline notices (since 2026-11-02): `.github/workflows/menavela-freshness.yml` runs every Monday 00:00 UTC
  (about a minute, no network check, no build). `tools/freshness.py` lists deadlines 60 days ahead (120 for entry and
  transport facts) and `tools/freshness_issues.py` opens one GitHub Issue per week of deadlines: a "30-day notice" up
  to four weeks ahead and a "7-day notice" in the week itself, each with a checklist of guides and sentences.
  "until the end of 2026" counts as 31 December 2026.
- Reader notices: `site/alerts.json`. A notice can carry `showFrom`/`showUntil`, so one written before a deadline
  ("ends on 31 December") and one for after it ("was set to end") switch on by date without a rebuild. When the rule
  is extended or the guides are rewritten, delete the notices. Prepared 2026-11-02: K-ETA exemption, China 30-day
  waiver, Mongolia 30-day waiver (December "-ends", from 1 January 2027 "-ended"), and KTMB's 1 January 2027
  timetable (no Butterworth-JB Sentral through train; shown now).

## What is in it

| Section | Meaning | What to do |
|---|---|---|
| Broken links | 404/410, unknown host, Viator product gone | Open it in a browser first: a few government sites (boi.gov.in) answer 404 to any script; if so, add it to the ack file. Otherwise find the page that now holds the fact and re-read it, or drop the claim. A gone Viator product: choose another real product from a Viator search or remove the offer. **repeat** = broken in the previous report too: fix first. |
| Expired dates | a deadline or change date has passed (`tools/freshness.py`) | Re-check the fact; rewrite the sentence so it is true today. |
| Old prices | price checked over 180 days ago, or resting on a price list over a year old (`tools/prices.py`) | Re-read the official price. Change the amount, or keep it and date the new check. |
| Coming up | dates due within 60 days (120 for entry and transport); prices not checked for 90 days | Plan the next round; the weekly Issues give the 30- and 7-day notices. |
| Check by hand | redirected to a home page, refused the script (403), built by JavaScript (`script`: giotaugiave.dsvn.vn and dsvn.vn answer 200 with an empty shell), server errors | Open in a browser. Many government sites and Viator refuse scripts (all ~400 Viator offers did from the Claude session on 2026-10-26): that is not breakage, so spot-check a few offers in a browser each month. Act on errors only when they repeat. |

## Rules when fixing

1. Fix English (`content/<country>/en/`) first, then the same digits in the 14 translations
   (`tools/translation_numbers.py` for number formats); `tools/validate.py` checks the digits match.
2. Move a check date (in the text, `sources[].checkedOn`, `review.factCheckedOn`) only after a real check.
   `modifiedAt` moves only on a real body edit. Never bulk-refresh dates.
3. A budget stays an all-in total: when one price changes, recompute the total.
4. Something checked and kept as it is (a fee regulation still in force, a site that always answers 403):
   add it to `docs/runbooks/maintenance-ack.json` with the reason, the day checked and an `until` date
   (usually a year on), so later reports stop listing it:

```json
"price:thailand/trang:sections[1].paragraphs[3]": {"reason": "DNP fee regulation of 9 Dec 2021 still in force, checked on dnp.go.th", "checked": "2026-11-01", "until": "2027-11-01"}
```

Keys: `price:<country>/<slug>:<json path>`, `date:<country>/<slug>:<json path>:<YYYY-MM-DD>`, `link:<url>`.
