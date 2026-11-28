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

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk`, precheck commit on top of the writer head
  6e45642 of `claude/project-thread-kmqid5`. Next: the independent review, then merge.
- Guides checked: all 21. Ledger `docs/precheck/egypt/english-claims.json`: 1,486 live claims (ok 1,155, general 295,
  unverifiable 36) plus 415 resolved (fixed 295, softened 71, removed 49). `claims.py check egypt`: 0 problems.
  edition_lint 0/0.
- Two rounds per guide (claims against official pages with quotes; reader-voice rewrite with one idea per sentence
  and a second verdict pass), then a consistency sweep over all 21. Each guide's review.notes has a "Prechecked by
  Claude (Opus) on 2026-11-28" line with its own open items.
- Sweep decisions: FCDO wording "west of the Nile Valley and the Nile Delta" with its exceptions everywhere; visa on
  arrival USD 30 cash at approved airports / USD 36 by card at Cairo; Sharm stamp only for under 15 days in the four
  resorts; one CBE rate (EGP 54.91 per USD, 71.97 per GBP, owner egypt-trip-cost); GEM EGP 1,830 / 920 credited to
  Egyptian Streets (27 Oct 2026; visit-gem.com bot wall); card-only ticketing only as the attributed June 2023
  report; Giza plateau 08:00–16:00; Medinet Habu EGP 230; koshari EGP 40 (Egypt Telegraph); Abela sleeper trains for
  foreigners from Giza 20:00–22:50; per-day ranges: first-trip and trip-cost use the 10-day cruise model
  (EGP 9,200 / 9,700 / 13,000 pp a day), egypt-7-days its own train-and-hotels total (EGP 39,900 pp), each stated;
  egypt-10-days equals trip-cost mid-range (EGP 96,800 pp); named hotels removed from luxor and abu-simbel.
- Sample: seed 5813, 40 `ok` claims rechecked by a fresh worker: 39 agree, 1 miss (Sharm visa trigger; fixed).
- Open for the reviewer / Yuki: luxor food box names the Nefertiti Hotel rooftop restaurant (food, not lodging);
  tickets.gem.eg and visit-gem.com both say "only official website"; Cairo–Aswan flight time 1 h 20 (FlightMapper)
  vs "about an hour" elsewhere; where-to-stay street addresses from KAYAK only; Karnak/Luxor hours rest on the 2024
  MoTA ticket PDF; alexandria day-trip train timing is a plan (ENR timetable needs a login); photo issues from the
  writer stage (trip-cost photo 3 watermark; luxor-3 and festivals photo-3 alt text).

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 21 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). Egypt stays **hidden** (noindex, not in the
  sitemap); publishing is a separate step (`menavela-publish`). Translations start from the commit that merges this
  review into `main`.
- Process (skill `menavela-review-english`): independent audit and sample; offer check (14 writer offers added from
  /mnt/project-files/menavela/egypt-offers.json where a snippet ties code to title, 32 offers after the sync); two
  photo checks; five blind editors writing a numbered contract per guide; fix packets; a consistency sync; photo fixes
  (11 replaced, licences re-read on each Commons file page: 6 "Public domain" entries were really CC BY-SA 4.0 and are
  corrected); fresh checklist checkers; a second and last fix round. `claims.py check egypt`: 0 problems.
- Key figures: 7-day plan about EGP 85,300 for two / 42,600 each (Cairo airport ride included), with the flight to
  Egypt 145,600 for two; first-trip adds a 7-day eSIM (USD 32) for about 44,600 each; 10-day trip-cost EGP 90,900 /
  99,100 / 141,800 per person before meals off the ship (about 94,700 / 103,900 with them); Abu Simbel road tour
  04:30-12:30 (operator page) and EgyptAir Aswan-Abu Simbel flights; Giftun island fee USD 5 per foreign visitor
  (EEAA decree), reported to rise to USD 10.
- OPEN-OK (no official page; the text gives the reader a step): Luxor public ferry fare, Philae boat fare, tombs on
  the Valley of the Kings general ticket (ask at the office), tip amounts (ask the hotel or guide), Sofitel Winter
  Palace rate (check with the box button), taxi fares (app upfront fare or agree first), stay per e-visa entry,
  Aqaba ferry fare.
- Excluded by edition decision (travel advice and distance): Sinai (Sharm, Dahab, St Catherine), Siwa and the
  Western Desert, Marsa Alam. The Hurghada-Sharm ferry is not offered.
- Open polish items: abu-simbel dimensions and food places (UNESCO 403); alexandria Montaza, al-Mursi, catacomb and
  pillar detail, sayadeya place, Raml tram; aswan High Dam; cairo Tanoura, Al-Azhar Park, felucca price, molokhiya and
  hamam places; 10-days dishes; food Nubian dish, ahwa and sugarcane, a Cairo street-food offer; entry extension
  office and phone rule; festivals moulids and Ramadan places; giza Panorama and named food places, SPX ride; hurghada
  dive sites, sea temperature; money ATM limits and card-in-app line; solo-female "making it easier" section;
  where-to-stay Giza drive time; a felucca offer.
- For Yuki: Viator offers were confirmed by search snippets only; hotel rates are dated KAYAK snapshots;
  `tools/photos.py` reads the licence from the Commons summary, which says "Public domain" for some Wiki Loves
  uploads that are CC BY-SA 4.0: new approvals must be checked on the file page until the tool is fixed.
- Scratch (not committed): `.work/review/egypt/`.
