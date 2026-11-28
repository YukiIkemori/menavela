# Turkey edition log

## Stage: english-drafted (2026-11-28)

- Branch: `claude/project-thread-7c8n5d`. Country policy: `hidden`; site noindex.
- Plan: `docs/turkey-plan.md`. Writer brief (shared facts, advisories, night splits): `docs/turkey-writing-brief.md`.
- 21 English guides in `content/turkey/en/`, all `review.status: drafted`, no `factCheckedOn`:
  - planning (11): first-trip-turkey, entry-turkey, transport-turkey, best-time-turkey, turkey-trip-cost,
    where-to-stay-turkey, festivals-and-events-turkey, turkey-food, money-turkey, health-and-safety-turkey,
    solo-female-travel-turkey
  - destinations (8): istanbul, canakkale-and-troy, ephesus-and-selcuk, pamukkale, antalya, fethiye, kas, cappadocia
  - itineraries (2): turkey-7-days (Istanbul 3, Cappadocia 2, Selçuk 1), turkey-10-days (+ Selçuk 2, Pamukkale 1,
    Fethiye 1); route maps in `content/turkey/routemaps/`.
- Each guide: written by one worker, blind-scored by a worker that did not edit it (editor brief; first scores
  5.5–7), then one fix round. Not re-scored after the fix round.
- Advisories (read 2026-11-28): UK, US, Germany, Canada — no guide routes into the south-east, the US Level 3
  provinces or the Syrian/Iraqi border zones; no routing via Adana or Mersin airports. Canonical wording: the
  health-and-safety-turkey paragraph.
- Ramadan 2027: 8 February–8 March on Diyanet's official calendar.
- `routes.json` ("Where to go next") is drafted in `docs/turkey-routes-draft.json`; validate.py refuses it while the
  guides are unpublished. Move it to `content/turkey/routes.json` at publish.

## Precheck (in progress)

- Claude thread "Verify English articles for 4 countries", skill menavela-precheck-english, on its own branch
  `claude/project-thread-gcvzqk` (`docs/precheck/turkey/`). Fixes come back as `fix-<slug>.json`
  (`tools/patch_strings.py`). The writer does not edit handed-over guides.
- Recurring open items: TCDD timetables are script-only (Selçuk–Denizli times from a third-party copy); airline
  sites blocked (fares from obilet); hotel rates from KAYAK hotel pages (rate only); several fares from news reports
  of council decisions (Istanbul transport, taxis); Hagia Sophia €25 rests on a news report of the ministry
  statement; Viator URLs found by search only.

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk`, precheck commit on top of the writer head
  d9a7269 of `claude/project-thread-7c8n5d`. Next: the independent review, then merge.
- Guides checked: all 21. Ledger `docs/precheck/turkey/english-claims.json`: 1,535 live claims (ok 1,204, general 316,
  unverifiable 15) plus 592 resolved (fixed 522, softened 37, removed 33). `claims.py check turkey`: 0 problems.
  edition_lint 0/0/0.
- Two rounds per guide (claims against official pages with quotes; reader-voice rewrite and a second verdict pass),
  then a consistency sweep over all 21. Each guide's review.notes has a "Prechecked by Claude" line with its open items.
- Sweep decisions: one advisory form (short: the warned areas lie in the far south-east along the Syrian and Iraqi
  borders, away from the routes; detailed form in entry, first-trip and the itineraries); Istanbul fares from the
  council decision as reported (named outlet and date); KAYAK rates = median of "nightly with fees" offers; daily food
  levels are trip-cost's labelled estimates; ministry museum and site tickets in euros (ages 8+), Topkapı (National
  Palaces) in lira; Ephesus summer hours per EFS01; Selçuk–Ephesus about 3 km; Kayseri–Izmir: SunExpress flies it and
  Pegasus sells two a week connecting at Sabiha Gökçen (its own route page); İZBAN gaps 60–95 min by day, 120 min late
  evening; Pamukkale Antique Pool separate ticket, no swimming claim; balloon prices depend on the date.
- Sample: seed 3391 failed (37/40: Antique Pool swimming, İZBAN late gap, "tickets in euros"); patterns fixed across
  the edition. New sample seed 3392: 38 agree, 2 miss (Pegasus "non-stop" — its page says flights connect at Sabiha
  Gökçen; Hagia Sophia's own ticket had no official page), both fixed everywhere.
- Open for the reviewer / Yuki: balloon €65 still quoted as the price in first-trip-turkey and turkey-trip-cost (Skyway's
  /flights page starts at €100; date-dependent); TCDD Selçuk–Denizli times rest on a republished copy (TCDD site is
  script-only); Hagia Sophia fee, e-Visa fee and Grand Bazaar hours have no readable official page; Kayseri–Izmir
  wording in cappadocia vs transport now aligned; the writer thread's research note
  (/mnt/project-files/menavela/turkey-gap-research.md: İBB 2027 fare PDF, Istanbulkart limits) to use in the review;
  Viator offers not opened.

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 21 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). Turkey stays **hidden** (noindex, not in
  the sitemap); the next-stops table stays in `docs/turkey-routes-draft.json` until publish. Translations start from
  the commit that merges this review into `main`.
- Process (skill `menavela-review-english`): independent audit and sample (37/40; misses sent to the packets); offer
  check (one replaced, two removed, four retitled, Şişli-only transfer removed); two photo checks; five blind editors
  writing a numbered contract per guide; fix packets (decisions D1-D12); a consistency sync; photo fixes (11
  replaced, the banknote specimen composite removed); fresh checklist checkers; a second and last fix round; a final
  consistency pass. `claims.py check turkey`: 0 problems.
- Key figures: trip-cost TRY 44,300 / 69,400 / 101,000 per person (comfort lowered when the unsourced EUR 40-50
  Selçuk taxi was dropped); 7 days TRY 138,800 for two; 10 days TRY 184,000 for two with Venus Hotel for the
  Pamukkale night; Hagia Sophia: foreign visitors pay EUR 25 for the upper gallery, 09:00-19:30 outside prayer times,
  closed Friday 12:30-14:30; Grand Bazaar 08:30-19:00, closed Sundays and religious holidays; Denizli-Fethiye
  Pamukkale Turizm about 2 h 45, TRY 550; Dalaman taxi cooperative TRY 3,000 to Fethiye; Havabus Kadıköy TRY 300,
  Taksim TRY 485; Australian passports visa-free since 17 April 2026.
- Ephesus hours: the ministry's own pages disagree (EFS01 page 08:00-18:00; brochure 08:00-19:30 summer, 08:30-17:00
  winter). Every guide now says to plan on 08:30-17:00 in winter and 08:00-18:00 otherwise and to check muze.gov.tr.
- OPEN-OK: AntRay fare (contactless card or Antalyakart), Kaş minibuses and Patara (ask at the bus station), Antique
  Pool price and closing time (ask at its desk), TCDD regional trains from İzmir airport (search TCDD), Troy minibus
  fare, House of the Virgin Mary fee, Gallipoli tour price (ask when booking), mixed-cash customs rule (declare it all).
- Open polish items: antalya meals, Düden lines and fee; canakkale flight time; cappadocia Ihlara and underground-city
  distances, Uçhisar fee; entry IST time and e-Visa fee; festivals ticket prices, Republic Day openings, marathon
  closures; fethiye meals, Lycian Way stages, Butterfly Valley; istanbul Bosphorus tour fare (sehirhatlari 403),
  Havaist time, Blue Mosque entry; kas paragliding price, shared Kekova boat, named food places; money Istanbulkart
  for two, tipping; pamukkale airport shuttle, local dishes; transport fast-train stations and fares, Havaş Dalaman;
  turkey-food fish-market ordering, kahvaltı price, an Istanbul food-tour offer.
- Out of scope by edition decision (travel advice): the south-east (US level 3 provinces such as Adana, Mersin,
  Gaziantep, Hatay) and within 10 km of the Syrian and Iraqi borders; no routes via Adana or Mersin airports.
- For Yuki: Viator offers were confirmed by search snippets only; hotel and car rates are dated KAYAK snapshots.
- Scratch (not committed): `.work/review/turkey/`.
