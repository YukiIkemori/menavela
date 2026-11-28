# Egypt edition log

## Stage: english-drafted (2026-11-28)

- Branch `claude/project-thread-kmqid5`. Plan `docs/egypt-plan.md`, brief `docs/egypt-writing-brief.md`.
- 21 guides, all `review.status: drafted`, no `factCheckedOn`: 11 planning, 8 destinations, 2 itineraries
  (route maps for both). Each was written by its own worker; one worker per guide end to end.
- Precheck: the verification thread (branch `claude/project-thread-gcvzqk`, `docs/precheck/egypt/`) checks the
  guides in batches; fixes come back as `fix-<slug>.json` for `tools/patch_strings.py`.

## Open items across the edition

- Offers: most guides have none, because the shared web-search quota ran out; only abu-simbel, nile-cruise,
  hurghada, giza-pyramids, best-time-egypt and egypt-trip-cost carry Viator offers (from search results only).
- Blind editor score (`menavela-review-english/briefs/editor.md`) not run for any guide.
- Not done (shared or docs files): `content/egypt/routes.json` rows, area maps, the region map for
  where-to-stay-egypt (`docs/research/area-maps/regions-egypt.json`), official-sources and entry-table rows,
  ministry pages in `site/readers.json`, country photo and OG image.
- Consistency to settle: one 10-day route for egypt-10-days and egypt-trip-cost; Abu Simbel ticket (EGP 822 on
  EgyMonuments vs 750 in abu-simbel); nights per base across first-trip, where-to-stay and the itineraries;
  emergency numbers (UK 122/123/126 vs Canada 112/113/110).
- Recurring weak sources: Grand Egyptian Museum price (EGP 1,830) from Egyptian Streets (gem.eg and
  visit-gem.com blocked); sleeper times from the JSON abelatrains.com loads; ticket prices partly from the
  ministry's 5 November 2024 PDF; train fares from Seat61 in trip-cost.
- Blocked domains seen by several writers: egypt.travel (502), whc.unesco.org (403/Cloudflare), travel.state.gov
  (403), smartraveller.gov.au (empty), enr.gov.eg (login/JS), egyptair.com timetable (JS), gem.eg (403),
  english.ahram.org.eg and egyptindependent.com (403), uber.com (406), viator.com.
- Per-guide gaps are in each guide's `review.notes`.
