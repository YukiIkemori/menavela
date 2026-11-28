# Jordan edition log

- Stage: english-drafted (2026-11-28). Next: precheck (thread "Verify English articles for 4 countries",
  branch claude/project-thread-gcvzqk, fixes in docs/precheck/jordan/), then review, then merge.
- Branch: claude/project-thread-jsa4s7 (PR #5, draft). Country stays `hidden`; site noindex.
- Articles: 20 (plan: docs/jordan-plan.md; shared decisions: docs/jordan-writing-brief.md).
- Checks at handover: edition_lint 0 errors / 0 warnings; validate passes; article_check only reports the expected
  "published without review.factCheckedOn" on every draft.
- Advisory (read 2026-11-28): Germany against non-essential travel to all of Jordan; France against Aqaba and
  surroundings, Ma'an city, the north-east and the border zone with the Palestinian territories except for an imperative
  reason, strongly against Azraq and Mafraq; UK 3 km of the Syrian border; Canada 5 km of both borders, east of
  Ruwaished, non-essential Zarqa and Mafraq. Itineraries start and end at AMM, no Aqaba base, no desert castles.
  US (travel.state.gov) not readable from scripts. Decide the German edition's timing before publishing (Yuki).
- Open items (details in each guide's review.notes): no hotel's own rate readable, so rooms are left out of every
  budget; car hire and flights rest on KAYAK pages (not official); food per day is an estimate; Viator offers found by
  search, not opened; Dead Sea / Baptism Site vs France's undefined border-zone width; 2027 lunar holidays are expected
  dates; blocked: wadirum.jo, UNESCO, customs.gov.jo, jerashfestival.jo, custodia.org, travel.state.gov.

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk` (precheck commit on top of the writer head
  4ae8d2e of `claude/project-thread-jsa4s7`). Next: the independent review (`menavela-review-english`), then merge.
- Guides checked: all 20. Ledger `docs/precheck/jordan/english-claims.json`: 1,346 live claims (ok 1,085,
  general 233, unverifiable 28) plus 318 resolved (fixed 242, softened 43, removed 33). `claims.py check jordan`:
  0 problems. edition_lint 0/0. generate + validate pass. article_check: only the expected missing factCheckedOn.
- Every guide had two rounds: claims against official pages with quotes, then a reader-voice rewrite with
  translation-friendly sentences (one idea per sentence, no ambiguous "it"/"which") and a second verdict pass.
  Each guide's review.notes has a "Prechecked by Claude (Opus) on 2026-11-28" line with its own counts and open items.
- Consistency sweep (all 20): one advisory paragraph everywhere (Germany non-essential travel to all of Jordan; France
  zones; UK 3 km; Canada 5 km / east of Ruwaished), JETT JOD 10 a seat / JOD 11 per adult online, Wadi Rum JOD 5
  (JTB fee table; one camp site says 7), Petra by Night about 22:30, customs JOD 10,000 notice (Germany JOD 15,000),
  Jordan Pass waiver wording, budgets owned by jordan-trip-cost / -7-days / -10-days (JOD 1,390 for two / 700 each,
  mid-range Toledo Hotel from its own site), destination guides carry areas only (no named hotels or rates).
- Sample: seed 7311, 40 `ok` claims rechecked by a fresh worker: **40 agree, 0 miss** (customs from a page saved the
  same day; JETT from its saved API responses).
- Fixes by kind (approximate, from the ledger notes): wrong or widened numbers and fares; missing conditions and
  fees; news-only or booking-site facts attributed or cut; unsourced filler cut; hotel scope; cross-guide alignment.
- Blocked or unreadable (never got around): travel.state.gov, wadirum.jo, whc.unesco.org, customs.gov.jo (script),
  jerashfestival.jo, custodia.org; auswaertiges-amt.de rate-limits (saved copy in .work).
- Open for the reviewer / Yuki: the 28 unverifiable claims (listed in the ledger; mostly camp practice, festival
  programmes, a few hotel descriptions); KAYAK rates are snapshots for default dates; food per day is our estimate;
  Viator offers not yet opened; German edition timing (Yuki); France's undefined border-zone width for the Dead Sea
  and Baptism Site.

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 20 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). The country stays **hidden**
  (noindex, not in the sitemap); publishing is a separate step (`menavela-publish`). Translations start from
  the commit that merges this review into `main`.
- Process (skill `menavela-review-english`): independent audit and 40-claim sample; offer check; two photo checks;
  five blind editors writing a numbered contract per guide; fix packets P1-P5; a consistency sync across guides;
  photo fixes (13 actions, new heroes where flagged); fresh checklist checkers (FIXED / OPEN-OK / NOT FIXED);
  a second and last fix round for every NOT FIXED item. Ledger `claims.py check jordan`: 0 problems.
- Booking-critical items are fixed or OPEN-OK (no official page; the text gives the reader a step), among them:
  Sariyah airport bus JOD 3 (JTB airports page) and airport taxi about JOD 15; Mujib Siq Trail usually 1 April to
  31 October (RSCN PDF); Egypt visa step for the Aqaba-Nuweiba ferry (gov.uk); Amman-Madaba BRT 105
  (Greater Amman Municipality statement via jordannews.jo, no fare published); Wadi Rum offer retitled to the
  3-hour jeep tour; Bedouin Lifestyle Camp replaces Memories Aicha (no own site) as the upper Wadi Rum pick.
  OPEN-OK: Dead Sea and short-leg drive times (map-app step), Jerash summer closing months (ask the visitor
  centre), St George's and Mount Nebo hours (ask the Madaba Visitors Center), half-day driver price.
- Open polish items (no official page found; left for a later pass): amman mansaf place, Citadel dates and hand
  fragments, JETT's extra JOD 1 online; aqaba second seafood dish, South Beach shuttle and beach-club prices;
  best-time Dead Sea/Petra climate figures and crowd months; dead-sea Ma'in day entry and named food places;
  festivals what Christmas is like for a visitor; jerash church mosaics; jordan-10-days St George's price;
  madaba restaurants, Shrine of the Beheading and Brazen Serpent detail; jordan-food Arabic coffee; money foreign-card
  ATM fees; petra mansaf/zarb places in Wadi Musa; solo Dead Sea swimwear and Petra touts; trip-cost Amman and
  Dead Sea menu prices.
- For Yuki: Viator offers were confirmed by search snippets only (viator.com blocks scripts); hotel and car rates
  are dated KAYAK snapshots; German edition timing; France's undefined border-zone width for the Dead Sea and
  Baptism Site.
- Scratch (not committed): `.work/review/jordan/` (editor contracts, checklists, edit and verdict files, photo-fix.md).
