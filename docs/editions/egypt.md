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


## Stage: translation-prechecked (2026-11-28)

- Translation from the reviewed English on main 1ef936a (PR #7), branch `claude/project-thread-kmqid5`.
  14 languages × 21 guides, translator Claude (6 chunks per language), statuses `translated`, country `hidden`.
- English change during translation: `egypt-7-days` got `keywords` (it had none, translation_check failed
  in every language); festivals answer now says "16 May 2027" for Eid al-Adha (the checker read "16 May. In 2026"
  as one date).

## Translation precheck

Four fresh fidelity reviewers per language (groups by guide), then a 150-row residual sample by another worker
(`tools/translation_sample.py`), then one cross-language pass (booking-critical fixes compared in all 14,
named passes, one term per site/airport/operator; fix list `.work/qa/egypt/xlang-r1.json`, 43 strings).
Seeds used: 28114101-28114114 (one per language, in the order below); the reviewer must draw with other seeds.

| Lang | Strings read | Fixes (real / booking) | Sample seed | Sample errors / booking | Result |
|---|---|---|---|---|---|
| de | 3231 | 41 / 2 | 28114101 | 1 / 0 | pass |
| fr | 3231 | 29 / 5 | 28114102 | 1 / 0 | pass |
| it | 3177 | 20 / 0 | 28114103 | 0 / 0 | pass |
| es | 3229 | 47 / 3 | 28114104 | 3 / 0 | pass |
| sv | 3231 | 58 / 0 | 28114105 | 0 / 0 | pass |
| nl | 3231 | 48 / 2 | 28114106 | 0 / 0 | pass |
| da | 3177 | 66 / 1 | 28114107 | 0 / 0 | pass |
| no | 3231 | 55 / 3 | 28114108 | 3 / 1 | pass |
| fi | 3231 | 87 / 7 | 28114109 | 2 / 0 | pass |
| pl | 3220 | 71 / 2 | 28114110 | 1 / 0 | pass |
| pt | 3231 | 40 / 0 | 28114111 | 5 / 1 | pass |
| cs | 3231 | 45 / 1 | 28114112 | 3 / 0 | pass |
| hu | 3231 | 78 / 10 | 28114113 | 1 / 0 | pass |
| ro | 3236 | 75 / 3 | 28114114 | 4 / 0 | pass |

Open: German "Flughafen Kairo" vs "Internationaler Flughafen Kairo" and "Cheops-Boote"/"Cheops-Barken" left as
variants in some guides; Romanian "trenul de dormit" understandable but not idiomatic; the "2.45 minutes" metro
headway in transport-egypt sources is probably 2 min 45 s in the English (check before review).
Next: `menavela-review-translation` by an agent that did not precheck, then `menavela-publish` only when Yuki asks.


## Translation review (Claude, 2026-11-28)

- Stage: **translation-reviewed** (skill `menavela-review-translation`, step 0b). Reviewer: a separate Claude thread that
  neither translated nor prechecked. All overlays marked `reviewed`; the country stays **hidden**, site noindex.
- Mechanical: `translation_check.py egypt` 0 errors in every language (before and after the fixes); generate + validate pass
  (1981 pages, 0 indexable); unit tests 320 OK.
- Residual sample: 150 long strings per language with new seeds (31128601-31128614, de..ro in site order), by fresh
  workers. Acceptance: at most 5 real errors and at most 1 booking-critical. Every error found was fixed and grepped.
- Cross-language sweeps (all six countries, every language, by fresh workers) of the sentences misread somewhere in the
  samples: governments' / advisories' "lines" and "draw the line(s)" rendered as national borders (the most common
  error, in nearly every language); "return" fares read as the way back (da, pl, de, fi); a named pass written as the
  word for passport (de da no sv nl fi cs); "plan visits around the prayer times" turned into "outside/avoid" (Turkey,
  most languages); "per seat"; "for two sharing" per-person costs read as a total for two (oman-trip-cost, several
  languages); "book X first around [holiday]" read as "not until"; Giza "tickets are for one date".
- Strings changed in this review (sample fixes + sweeps + full re-reviews), per language: see the last column.

| Lang | Sample seed | Errors / booking-critical | Result | Strings changed |
|---|---|---|---|---|
| de | 31128601 | 0 / 0 | PASS | 10 |
| fr | 31128602 | 1 / 0 | PASS | 10 |
| it | 31128603 | 0 / 0 | PASS | 4 |
| es | 31128604 | 0 / 0 | PASS | 9 |
| sv | 31128605 | 3 / 0 | PASS | 11 |
| nl | 31128606 | 1 / 0 | PASS | 14 |
| da | 31128607 | 1 / 0 | PASS | 16 |
| no | 31128608 | 2 / 0 | PASS | 14 |
| fi | 31128609 | 2 / 0 | PASS | 20 |
| pl | 31128610 | 2 / 0 | PASS | 15 |
| pt | 31128611 | 2 / 0 | PASS | 11 |
| cs | 31128612 | 2 / 0 | PASS | 14 |
| hu | 31128613 | 0 / 0 | PASS | 9 |
| ro | 31128614 | 1 / 1 | PASS | 12 |


## Cross-country and theme guides (English drafted) (2026-11-28)

- Branch `x32-egypt`. Two new English guides, `review.status: drafted`, registry `drafted`, no `factCheckedOn`,
  not translated; Egypt stays hidden.
  - `egypt-14-days` (itineraries): 13 nights, Cairo 4 (Alexandria day trip by Talgo), Aswan 2 (Abu Simbel by road,
    flight as the alternative), cruise 3, Luxor 1, Hurghada 3; route map `routemaps/egypt-14-days.json`; all-in
    budget about EGP 141,300 per person; 5 photos, 6 offers.
  - `day-trips-from-cairo` (planning): Giza and the Grand Egyptian Museum, Saqqara and Dahshur, Alexandria; table,
    weekday rules, `tripNeeds` with 3 Viator tours; 5 photos. No hotel or food box.
- Facts, prices and advisory wording are reused from the reviewed guides with their sources; the pages this writer
  re-opened are listed in each guide's `review.notes`. Offers are products already accepted in the edition.
- Left out on advisory grounds: Fayoum, Wadi El Rayan and Wadi al-Hitan (FCDO excepts the Faiyum Governorate; France
  advises against the area west of Medinet el-Fayoum, Canada against the Western Desert west of the
  Giza-Luxor-Aswan-Abu Simbel road); Sinai and Siwa as in the edition.
- Gate: `edition_lint egypt` 0 errors (new warnings: "EgyptAir" in a source, twice); generate + validate pass;
  `article_check` prints only "published without review.factCheckedOn" for both (expected for a draft; both print OK
  in a trial build with the status set).
- Open: blind editor score not run (no worker tool in the writer session); no ministry page for Memphis (Mit Rahina);
  no published price for a Cairo car and driver to Saqqara; the geography of Wadi El Rayan and Wadi al-Hitan relative
  to Fayoum town is unsourced; Aracan Eatabe rate and the London fare as in the seven-day guide; the two guides link
  to each other, so publish them together.
- Blocked or not found: whc.unesco.org (403, not tried again), egymonuments.gov.eg Memphis page (not found),
  viator.com (not opened). The Commons API rate-limited two licence checks, repeated later.


## Cross-country and theme guides (English reviewed) (2026-11-28)

- Branch `x32-egypt`. Independent check of `egypt-14-days` and `day-trips-from-cairo` by an agent that did not write
  them (skills `menavela-precheck-english` and `menavela-review-english`, these two guides only). Both are marked
  reviewed (`review.status: published`, `factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` 2026-11-28; registry
  `published`). Egypt stays **hidden**; nothing was translated or published.
- Claims ledger (`docs/precheck/egypt/english-claims.json`): 264 current claims for the two guides. `egypt-14-days`
  181 (ok 106, general 74, unverifiable 1); `day-trips-from-cairo` 83 (ok 65, general 18). 27 old sentences fixed and
  1 softened (in `resolved`), none removed. Every cited source was opened on 2026-11-28; 166 of 171 evidence quotes
  were found on their pages by script and 5 were read by hand (the ministry's 2024 ticket PDF, the scanned EEAA
  decree, one page that answered empty on the second fetch). The itinerary's `general` share is over 25% like the
  seven- and ten-day guides: the at-a-glance lines and night markers.
- **Abu Simbel (decision).** France formally advises against road travel outside towns at night, even with a
  reputable agency; the UK says not to drive outside main cities and resorts at night; Germany says to avoid night
  drives. The 14-day plan therefore flies on day 6 (Luxor and Aswan Travel's flying day, USD 625 per adult for two)
  and recommends Wednesday or Friday sailings, so that day 6 has a flight. The 04:30 road trip stays only as a priced
  fact; the road is offered in daylight with a hired car. All-in total: about EGP 167,000 per person (was 141,300).
  The route-map leg is now a flight; the Viator car tour was replaced by the flight day already accepted in
  `abu-simbel`.
- Other fixes: Fayoum paragraph and FAQ (France allows the Valley of the Whales and advises against going further
  into the desert; the draft said France advised against the valleys' side of Fayoum); Memphis price now from the
  ministry's ticket site (`egymonuments.com/details/Memphis`: EGP 200, last entry 16:00); Dahshur last entry 16:00;
  CBE source URL (the draft cited the average-market page, 54.8695, for the 54.9097 rate); Luxor Museum evening hours
  by season; felucca (two-hour trip, about one hour on the water); the 41 °C figure is Luxor's only; night-driving
  advice now names the UK, France and Germany; two unsourced descriptions replaced.
- Advisories read on 2026-11-28: GOV.UK (main, safety, entry), Auswärtiges Amt (Stand 28.11.2026), France Diplomatie
  (updated 05/03/2026), travel.gc.ca (updated 26 May 2026). No stop, base, offer or transfer lies in an area any of
  them advises against; the Abu Simbel flight and the daylight road both stay on the line Canada names.
- Editor read (`briefs/editor.md`, by the checker itself, no worker available): 8.5 for each after one fix round.
- Gate: `article_check` OK for both; `edition_lint egypt` 0 errors (5 warnings, none on these guides); generate +
  validate pass (1983 pages, 0 indexable, 127 published articles); unit tests 320 OK; `claims.py check` passes for the
  two guides. Route map rendered and viewed in English.
- Photos: all ten viewed; licences, sha1 and warning templates read on Commons for nine (the API rate-limited the
  tenth, `egypt-14-days-4`). Offers by search only; viator.com was not opened.
- Open items:
  - The reviewed guides `abu-simbel`, `aswan`, `egypt-7-days`, `egypt-trip-cost` and `best-time-egypt` still present
    the pre-dawn road trip as the usual way (with the advisory sentence). Decide whether they follow the 14-day guide.
  - `aswan` says "two-hour sail" for the felucca; the operator's page gives a two-hour trip with about one hour afloat.
  - `festivals-and-events-egypt` has one sentence that is not in the ledger (`claims.py check egypt` reports it; it
    was so before this check).
  - Aracan Eatabe at USD 66 is one of several KAYAK rates (from USD 31), not the cheapest like the other hotels.
  - No published price for a daylight car from Aswan to Abu Simbel or for a car and driver to Saqqara and Dahshur.
  - The Giftun fee increase was postponed to mid-December 2026: recheck then. The Great Pyramid's midday closure and
    the extra tomb tickets rest on the ministry's 2024 list only. uber.com refused the check (EGP 293 not re-read).
  - The two guides link to each other: translate and publish them together.
- Next: `menavela-translate` for the two guides from this commit.

## Cross-country and theme guides (translation prechecked) (2026-11-28)

- fr it es pt ro (checker B, did not translate): full read of the 225 new strings per language of `egypt-14-days` and `day-trips-from-cairo` against the English, five languages side by side; the 241 strings reused verbatim from reviewed overlays have identical English. Meaning errors 0, booking-critical 0. 72 strings changed: fr 67 (one ambiguity, "Prenez une nuit à Hurghada" → "Retirez"; "Il couvre" → "Ce montant couvre"; "10 %"; "petit-déjeuner"; apostrophes made uniform in 61 strings), it 1 (Grande Sala / Grande Scalinata), es 0, pt 2 (Museu da Núbia; falsa abóbada), ro 2 (boltă în consolă; Kom Ombo grammar).
- Residual sample seeds 81128111–81128115 (fr it es pt ro), 20 long strings each from the two slugs, drawn after the fixes and read by the same checker: 0 errors / 0 booking-critical in each. The reviewer must draw with other seeds.
- Hard sentences compared across the five languages: Abu Simbel flight on day 6 and road only in daylight; advisory strengths (UK, Canada, France, Germany); every "by X" deadline; night ranges in the fr/pt strings adapted from the ten-day guide; "three corbelled chambers"; "fortified gatehouse"; "flying day"; "private van"; return flights from London.
- Open for the reviewer: es/pt "halfway" for "part of the way up" kept to match reviewed `giza-pyramids`; Fayoum spellings differ between these guides and reviewed `giza-pyramids` (it, pt) and `health-and-safety-egypt` (ro).
- fi, pl, cs, hu (checker C, did not translate): every new string of `egypt-14-days` (105 paths) and `day-trips-from-cairo` (85 paths) read against the English, the four languages side by side, then 29 new source strings; 241 strings reused verbatim from reviewed overlays not re-read. Fixes: fi 1, pl 1, cs 1, hu 11 strings; 0 booking-critical. Patterns: gendered second-person past in pl ("powinieneś"); "corbelled" as "krokevně zaklenutý" in cs; "part of the way up" as "halfway" in hu; mixed hu case endings for Szakkara; fi "yöltä 10" for "for night 10". Samples: seeds 81128121–81128124 (fi, pl, cs, hu), 20 rows each from the two slugs: 0 real errors, 0 booking-critical in each.
- Open for the reviewer (reviewed overlays, not touched): cs `giza-pyramids` "krokevně zaklenutá" for corbelled; cs "kmínem" for cumin in a reused food string; hu "Asszuáni-gát" vs "Nagy-gát" for the High Dam; pl "Chufu" vs "Cheops"; hu Szakkara endings in `giza-pyramids`; fi clock times mix "klo 08.00" and "kello 08:00".
- de nl sv da no (checker A, did not translate): every new string (219 per language) read against the English, 241 reused strings checked for fit, sources included. Fixes: de 0, nl 1, sv 1, da 2, no 11; 0 booking-critical. Patterns: 'back by late afternoon' in the day-trip table lost 'at the latest' (nl sv da no); Danish `province` read as 'and the route to the Red Sea'; Norwegian term mix (Luxortempelet/Luxor-tempelet, felucca/felukk) and France's 'formally' written as 'på det sterkeste'. Sample seeds 81128101–81128105, 20 rows each restricted to the two slugs: 0/20 in each language. Generate + validate pass; route map viewed in de and no.
- `translation_check.py` 0 errors in all 14 languages; statuses stay `translated`.
## Founder travel notes (2026-11-28)

9 guides carry a first-hand note by Yuki Ikemori (`experience`), taken from Yuki's own trip diary (WordPress
export supplied by Yuki) and Yuki's own photos (`<slug>-note.webp`). Nothing in a note is invented; where the diary
was thin the note is short. Old prices are left out unless the price is the point of the story. Notes are dated by
`visited` and describe that visit, not today's rules.
Translated into the 14 languages by one set of workers and checked sentence by sentence by workers that did not
translate them (fixes applied; `translation_check.py` shows no error for `experience`). Overlay statuses and
`sourceModifiedAt` were not changed.

## Corrections 2026-11-29

English fixes from the region-data checks (plan `.work/region/guide-fixes-plan.md`), applied by Claude on the branch `local-guide-fixes`. Guides changed (8): `abu-simbel`, `aswan`, `best-time-egypt`, `egypt-7-days`, `egypt-trip-cost`, `entry-egypt`, `festivals-and-events-egypt`, `transport-egypt`. Each has `modifiedAt` 2026-11-29 and a `review.notes` line; the claims ledger was re-extracted and `claims.py check egypt` passes.

- **Ramadan 2027.** Every guide now says "expected to begin on or around 8 February 2027" (coordinator's decision, 2026-11-29), in step with the site calendar (Diyanet calculation, 1 Ramadan 1448 = 8 February 2027). This replaces the edition decision of 2026-11-28 for 7 February; Canada's page still says "on or around February 7", and the source notes that quote it are unchanged. Guides: `best-time-egypt`, `festivals-and-events-egypt`.
- `entry-egypt`: the Aqaba-Nuweiba ferry sails every day (AB Maritime home page, as in jordan/aqaba; source added); the reader is still told to check the sailing 24 hours before.
- `best-time-egypt`: "sightsee through the whole day" limited to November.
- **Night road to Abu Simbel** (reported by the region verifier; confirmed against the sources already in `health-and-safety-egypt` and `abu-simbel`: UK "do not drive outside main cities and resorts at night", France against night travel outside towns even by agency bus; no page re-read). The UK and French advice now stands beside the pre-dawn road trip in `abu-simbel` (answer, FAQ 1), `aswan`, `egypt-7-days`, `egypt-trip-cost` and `transport-egypt`, with the flight (or a daylight drive and a night there, or the daily bus) as the alternative. `best-time-egypt` already said it. UK, France and road-trip sources copied from `abu-simbel` into `aswan`, `egypt-7-days` and `egypt-trip-cost` (UK and France only).
- **Felucca**: Luxor and Aswan Travel's product is a two-hour trip with about one hour on the boat (page re-read 2026-11-29: "Duration: 2 hours", "Felucca ride for about 01 hour"). "Two-hour sail" corrected in `aswan` (three strings and the source note) and `egypt-7-days` (one string and the source note); `checkedOn` and `factCheckedOn` moved to 2026-11-29 in both.
- Claims ledger: one sentence of `festivals-and-events-egypt` ("... Eid al-Adha on or around 16 May 2027") had been edited without `extract`; it now carries the verdict of its earlier wording.
- **Translations (2026-11-29).** The changed strings were carried into the 14 overlays of these guides (de fr it es sv nl da no fi pl pt cs hu ro) by one agent per language and checked against the English by a different agent per language, which then marked them `reviewed`; `translation_check.py egypt` shows 0 ERROR and every overlay of the country is `reviewed`. Strings the checkers fixed: pt `aswan` agreement; cs `entry-egypt` currency format; fi "klo" before clock times (`aswan`, `egypt-7-days`, `entry-egypt`, `festivals-and-events-egypt`).
- Tool problem found in this round: `translation_batch.py apply` rebuilt each overlay without its top-level `experience` block (Yuki's travel note), so the translated note was lost in six overlays per language; they were restored from HEAD. Fixed in `tools/content_paths.py` (`scalar_entries` and `translated_skeleton` now carry `experience.text` and `experience.alt`; test `tools/test_experience_translation.py`); `claims.py` skips the note. `apply` still leaves out `review` on purpose, so run `--stamp` and, after the independent check, `--mark reviewed`.
- `entry-egypt` (English only): the AB Maritime source note read "USD 150 return over two years"; it now reads "USD 150 return for passengers over two years old", as the Aqaba guide. All 14 overlays already gave it as an age; none changed.

## red-sea-diving-egypt (new theme guide, english-drafted, 2026-11-28)

- Stage: english-drafted. Branch `x-egypt-diving` from `origin/main` 2a59309b. Not translated, not published,
  not built (`review.status: drafted`, registry row `drafted`). Next: independent verification
  (`menavela-precheck-english` / `menavela-review-english`), by an agent that did not write it.
- Guide: `content/egypt/en/red-sea-diving-egypt.json`, kind planning, region "", 11 sections (which coast;
  a dive-boat day; a dive week's cost; snorkelling; try dive and Open Water; liveaboards; water temperature;
  park fees; fee changes, insurance and chambers; Sharm el-Sheikh and Dahab advice; getting there and Aqaba),
  7 FAQs, 3 Viator offers, 27 sources, 5 photos (`content/egypt/photos.json`, files in
  `site/assets/photos/egypt/`).
- Sibling changes: `red-sea-diving-egypt` added to `related` in the English hurghada and
  health-and-safety-egypt (no text change, no date moved). The overlays carry no `related` field, so they need no change.
- Checks: article_check OK apart from the expected missing `factCheckedOn`; edition_lint egypt 0 errors (no
  warning for this guide); generate + validate pass (2161 pages, 0 indexable); unit tests 337 OK.

### Open points for the verifier

1. Advisories: the Sinai paragraph quotes UK, Canada, France and Germany as read on 2026-11-28; the guide plans
   only the mainland coast and tells Sinai readers to fly in, because Germany advises against unaccompanied
   excursions and overland journeys anywhere in South Sinai. No Sinai dive sites, fees or liveaboard routes.
2. Aqaba is linked with France's advice against travel there (except for an imperative reason), not as a plan.
3. Marsa Alam is included although the edition had left it out "by decision"; no advisory names it. Confirm.
4. Fees: decree 204/2019 amounts as in hurghada; decree 360/2025 increase postponed to about mid-December 2026
   (recheck before publishing); a July 2020 news item (search only) reports a temporary 50% cut, not reflected;
   "fee doubles after sunset" is the writer's reading of decree item 12.
5. Business pages: Diving Around Hurghada (prices; "€10 a day" for equipment assumes its €10 full set is per day)
   and Master Liveaboards (30 logged dives, USD 200 park and port fees on board). padi.com returned 403.
6. No official source names Elphinstone, the Brothers or Daedalus, and no Hurghada–Marsa Alam journey time.
7. No independent blind editor score was possible in the writing session (writer's own read about 8/10).

## red-sea-diving-egypt (English verified and reviewed, 2026-11-28)

- Stage: **english-reviewed** for this guide only. Verifier: Claude (Opus), not the writer. Branch `x-egypt-diving`
  (writer head 1efa80e1, merged with `origin/main`). `review.status: published` with `factCheckedOn`,
  `photosApprovedOn`, `offersCheckedOn` 2026-11-28, registry row `published`; Egypt stays `hidden`. Not translated:
  next is `menavela-translate` for this guide (it then needs the translation precheck and review before it goes live).
- Claims ledger: 76 claims (ok 67, general 9, unverifiable 0); `claims.py check egypt` 0 problems. Every source
  re-read on 2026-11-28 (WMO through its JSON; decree 204/2019 read page by page from the scan).
- Fixes (wrong or unsourced fact 9, attribution to the business page 5, missing condition 2, description 2, offer 2):
  Elphinstone no longer "beyond the reach of any day boat"; "one long reef", "yacht marina where the dive boats tie
  up", "low" Giftun islands, "Wadi El Gemal starts on this coast", "long transfer from Hurghada", "Prices are low by
  European standards", "Hurghada has no railway", "is typical", "usually" (liveaboard fees) and "one-day" Discover
  Scuba removed or softened; equipment price now states that the centre gives no period (the €280 total says
  "charged daily"); Sinai entry stamp limited to arrival by air at Sharm el-Sheikh; Dolphin House and Giftun
  described from the pages; Master Liveaboards' 2027 price (USD 1,743 a place before discounts, from Hurghada or
  Port Ghalib) added; France's Jordan page added as the Aqaba source.
- **Marsa Alam: kept.** UK (updated 27 October 2026), Germany (Stand 28.11.2026), France (21 September 2026) and
  Canada (26 May 2026) re-read on 2026-11-28: none advises against travel to Marsa Alam or the mainland Red Sea
  coast. Their nearest lines are the Hala'ib Triangle and Bir Tawil (UK) and the Sudan border zone (France,
  Germany); Canada names Marsa Alam among the Red Sea resorts at its country-wide "high degree of caution". The
  plan's earlier exclusion ("advisories and reach") is therefore lifted for this guide on the advisory side; reach is
  handled by sending readers to Marsa Alam International Airport rather than by road.
- Sinai stays advice only (each government quoted as on its page); Aqaba is linked only with France's advice.
- Fees: decree 204/2019 amounts confirmed on the scan, and item 12 confirmed: visits continuing after sunset (camping,
  sea and land safaris) pay double the visit fee for all categories. Decree 360/2025 postponement: Egypt Telegraph
  report of 11 June 2026, to about mid-December 2026 — **recheck before publishing** (same as hurghada). The 2020
  50% cut is not used.
- Business pages attributed in the text: Diving Around Hurghada (prices, inclusions, course length, Dolphin House
  inflatables), Master Liveaboards (requirements, inclusions, USD 200 fees, 2027 price). Nothing from padi.com (403).
- Offers (search only): d800-108808P14 removed (no result ties the code to the title); Abu Dabbab d25556-36809P115
  kept and retitled after a reseller listing of the code; Giftun is the reviewed hurghada product.
- Photos: five files viewed; licences and templates read through the Commons API; no NoFoP; no reuse across the seven
  photos.json ledgers.
- Blind editor read (by the verifier, no worker): 7.5/10 before fixes, 8.5/10 checked against its list after. Open
  polish: no Marsa Alam dive-centre price or airport transfer time; Abu Dabbab only in the offer and a caption;
  Safaga's reefs not named.
- Hard-to-translate sentences rewritten: the equipment bullet ("does not say whether that is per day; charged daily
  it comes to €50") and the overnight-fee bullet. Translators keep "charged daily" as a condition.
- Checks: article_check OK; edition_lint egypt 0 errors; generate + validate pass (2162 pages, 0 indexable); unit
  tests 337 OK.

## Translation precheck of the batch-2 guides (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc1-c 859637fa): precheck (pt cs hu ro) of red-sea-diving-egypt. Booking-critical: cs faqs[5].a advisory reversed, fixed. hu photo 3 alt aranymakréla (mahi-mahi) -> tüskésmakréla. Two hu fitness sentences, one cs grammar, one ro wording. 30 sample rows/lang: 0 errors.
- de fr it es sv (precheck, x-pc1-a ddc5fe41): precheck de/fr/it/es/sv of red-sea-diving-egypt: 2 fixes (sv English gloss removed, de photo 3 fish name). South Sinai advisory strengths match. Fish names low-confidence. Samples (seed 7312, 50/lang) 0 errors.
- nl da no fi pl (precheck, x-pc1-b 20444a28): precheck of red-sea-diving-egypt in nl da no fi pl. 19 strings fixed (fi 16, pl 2, nl 1): fi "sukellusvene" (submarine) for dive boat in 9 strings, now "sukellusalus"; fi species names pyörijädelfiini, valkoevähai; fi sources[27] label aligned with Jordan. Seeds 7401–7405, pool 9150.

## Area and region maps (Codex, 2026-11-29)

### City area maps (2026-11-29)

`validate.py` refuses area maps for unpublished guides. While `egypt` is hidden these files wait here.
At publication (skill `menavela-publish`), move `docs/research/egypt-staged/areamaps/*.json` into `content/egypt/areamaps/`.

- [`cairo`](../research/area-maps/cairo.json), with OSM background `site/geo/cities/cairo.json`. Downtown, Zamalek, Garden City, Islamic Cairo and Coptic Cairo. Giza is outside this map. The Zamalek marker uses the OSM Safaa Hegazy station rather than the opera house on southern Gezira.
- [`luxor`](../research/area-maps/luxor.json), with OSM background `site/geo/cities/luxor.json`. East bank and West bank. The terminal markers are the two OSM endpoints of the mapped public-ferry route. The area-map check accepts two areas because this guide distinguishes two banks.

Re-check `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py egypt <slug> en de fi --mobile --out /absolute/path/to/preview`.

### Region maps (2026-11-29)

- `first-trip-egypt`: built and staged in `docs/research/egypt-staged/areamaps/`; spec `docs/research/area-maps/regions-egypt.json`.
- `best-time-egypt`: built and staged in `docs/research/egypt-staged/areamaps/`; spec `docs/research/area-maps/regions-egypt.json`.
- `where-to-stay-egypt`: built and staged in `docs/research/egypt-staged/areamaps/`; spec `docs/research/area-maps/regions-egypt.json`.

## Translation review of the batch-2 guides (Claude, 2026-11-29)

- Scope: the overlays that were still `translated` — `day-trips-from-cairo`, `egypt-14-days`, `red-sea-diving-egypt` in
  de fr it es sv nl da no fi pl pt cs hu ro (42 overlays). Reviewer: a Claude thread that neither translated nor
  prechecked them; skill `menavela-review-translation`, step 0b. Branch `x-rv-egypt`. Reviewed overlays of other guides
  were not touched.
- Mechanical: `translation_check.py egypt` 0 ERROR before and after; `translation_numbers.py` 0 changes; `translation_qa.py`
  lang/register candidates in scope all false positives; generate + validate pass (2251 pages, 0 indexable).
- Residual sample: 150 of the 158 long strings of the three guides per language
  (`translation_sample.py egypt LANG 150 SEED --skip <all other slugs>`), seeds 91129301-91129314 (de..ro in site
  order), read by fresh workers that had not fixed the language; the reviewer also read the first 49 rows
  (`day-trips-from-cairo`) in all 14 languages side by side.

| Lang | Seed | Errors / booking-critical | Result |
|---|---|---|---|
| de | 91129301 | 1 / 0 | PASS |
| fr | 91129302 | 2 / 0 | PASS |
| it | 91129303 | 5 / 0 | PASS |
| es | 91129304 | 4 / 0 | PASS |
| sv | 91129305 | 3 / 0 | PASS |
| nl | 91129306 | 2 / 1 | PASS |
| da | 91129307 | 3 / 0 | PASS |
| no | 91129308 | 2 / 0 | PASS |
| fi | 91129309 | 5 / 0 | PASS |
| pl | 91129310 | 5 / 0 | PASS |
| pt | 91129311 | 5 / 0 | PASS |
| cs | 91129312 | 4 / 0 | PASS |
| hu | 91129313 | 7 / 1 | **FAIL** |
| ro | 91129314 | 2 / 0 | PASS |

- Booking-critical: nl `day-trips-from-cairo` faqs[0].a "voor de middag" (reads as before noon) -> "voor 's middags"
  (afternoon museum slot); hu `red-sea-diving-egypt` s5p1 liveaboard price "helyenként" -> "személyenként" (a place).
  Both sentences checked in the other 13 languages: correct.
- Patterns fixed across all languages in scope: Saqqara/Dahshur "back by late afternoon" lost "by" (table row and
  s2p6; 12 languages); governments' advisory "lines" rendered as borders (day-trips s7p2, red-sea s9p1; it sv da no
  fi pl cs hu nl); Bent Pyramid "part of the way up" as "halfway" (es nl pt, text and caption); Hurghada airport
  "flights from 160 cities" read as departures/destinations (pl hu fi). Single fixes: es sailing days on the wrong
  verb, "paseo marítimo" -> "litoral" (text and source); sv "flyttas framåt" -> "skjuts upp"; it red-sea "ne" and
  warmest/coolest wording; fi Giftun as part of the Northern Islands; fr "Expérience requise"; hu France exception
  wording, grammar ("tevegelést és a lovaglást"); pt/cs "mixed beach week"; no "langs veien" for "by road".
- Marked `reviewed`: all three overlays in de fr it es sv nl da no fi pl pt cs ro (39). **hu stays `translated`**: its
  sample failed (7/150, 1 booking-critical) after the fixes were applied; it needs a full independent fidelity read of
  the three guides and a new sample with a new seed before marking.
- Open (reviewed overlays, outside this scope, not changed): the same "back by late afternoon" loss in `giza-pyramids`
  s6p1 (de fr it es sv da no fi pl pt cs ro); "halfway" for the Bent Pyramid in `giza-pyramids` (es nl pt fi, text and
  caption; cs "v části výšky" acceptable); advisory "lines" as borders in `health-and-safety-egypt` answer (sv nl); pl
  `egypt-10-days` "Z lotniska odlatuje … ze 160 miast"; no "langs veien" in aswan, best-time-egypt, egypt-10-days,
  egypt-7-days, transport-egypt; fi "ylänkö" vs "tasanko" for the Giza plateau. Lists ready in
  `.work/rv-egypt/extra-outofscope.json` (13 strings, worker-proposed, not applied).
- hu second pass (Claude, 2026-11-29, branch `x-eg-hu` from `x-batch3`): full fidelity read of every string of the three
  hu overlays against the English (615 strings: day-trips 175, egypt-14-days 285, red-sea 155) by a reader that had not
  fixed hu. 9 real errors fixed, 0 booking-critical: day-trips description ("trips that need a night" read as needing
  night-time), s1 title (unidiomatic), s5p0 "elintézi … embereket" (deals with the sellers), source name spellings
  (Miszr -> Misr, Port Szaíd -> Port Szaid); 14-days sources: Edfu carriage ride "in" -> "to" Edfu, Abu Simbel gods
  placed in the hall instead of the sanctuary; red-sea title "hajók" -> "szafarihajók" (liveaboards). Not changed:
  "hivatalosan ellenjavallt/ellenzi" for France's "formally advised against" (literal rendering of the English, used
  the same way in reviewed hu guides of every country; a native editor may prefer "határozottan"). New residual sample
  drawn (`translation_sample.py egypt hu 150 91129399 --skip <other slugs>`, 150 of 158 rows,
  `.work/qa/egypt/sample-hu-91129399.json`) but **not yet read**: no independent sampling worker was available in this
  session. hu stays `translated` until a fresh worker reads that sample and it passes (≤5 / ≤1).
  Checks: `translation_check.py egypt hu` 0 ERROR, `translation_numbers.py` 0 changes, generate + validate pass
  (2251 pages, 0 indexable).
  Residual sample seed 91129399 read by a fresh worker (Claude, 2026-11-29): 4/150 real errors, 0 booking-critical,
  **PASS** (cumin "kömény" -> "római kömény", "Giftun Szugajjir" -> "Giftun Sughayer" as in the English, "best weekday"
  read as "hétköznap", red-sea description "díjak" -> "parkdíjak"; the cumin and Sughayer fixes repeated in 6 hu files,
  13 strings); the three hu overlays are now marked `reviewed`.


## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 100 strings (cs 1, da 2, de 1, es 3, fi 14, fr 1, hu 2, it 54, nl 4, no 12, pl 2, pt 1, ro 1, sv 2): giza-pyramids s6p1 "by late afternoon" (the "by" was lost) in da es fi no sv de fr it nl pl pt cs ro; Bent Pyramid "part of the way up" (was "halfway") in es nl fi hu, body and photo caption; health-and-safety-egypt `answer` in sv nl: the UK Foreign Office's "lines" are the areas it advises against, not borders; pl egypt-10-days s0p2 airport sentence ("Lotnisko obsługuje", as in egypt-14-days); no "langs veien" -> "med bil" / "biltur" / "biltransferen" where the English says by road (aswan, best-time-egypt, egypt-10-days, egypt-14-days, egypt-7-days, transport-egypt); fi Giza plateau "ylänkö" -> "tasanko" as in giza-pyramids and the other reviewed guides (egypt-10-days, egypt-14-days, first-trip-egypt, transport-egypt); da best-time-egypt "sætter pris på" -> "prissætter"; it: KAYAK "rates with fees" rendered as "tasse (e commissioni) incluse" -> fees only ("commissioni incluse", "supplementi inclusi") in the trip-cost, where-to-stay and itinerary guides; no "turkist" -> "turkis". hu day-trips-from-cairo, egypt-14-days and red-sea-diving-egypt untouched (another reviewer). translation_check 0 ERROR; generate + validate pass, 0 indexable.

## 2026-11-29 Codex audit fixes (PR #43)

- English fixed from Codex's report-only audit (branch codex/audit @ 7ee540fb): see PR #43 for the list (Türkiye 2027 ticket tariff, Nile cruise and Wadi Rum offers, Egypt visa/digital visa/passport validity, Menkaure rotation, Giza 07:00 or 08:00, Jordan Pass 2 vs 3 nights, residence report, Western Desert exceptions, moved sources). English independently prechecked.
- Overlays: only the changed strings refreshed in 14 languages (translation_batch extract --since 3393b67f), applied on top of PR #40, independently prechecked by agents that did not translate (every changed string read; booking-critical fix: "the pass site" read as passport site in de da sv no fi pl cs pt). translation_check 0 errors; overlays that were reviewed on main marked reviewed again.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex independent re-audit fixes

English only (content/egypt/en/); the 14 overlays of the changed strings are now stale and need a translation refresh. No array lengths changed.

- EG-01 drone import (fixed): entry-egypt now says Ministry of Defence approval is required (Customs circular 2/2026, 10 Jan 2026, applies to individuals); the civil aviation flight permit follows that approval (civilaviation.gov.eg FAQ).
- EG-02 Nefertari QV66 (fixed): closed since March 2024 (egymonuments.gov.eg), no reopening found. luxor: ticket, splurge choice and pass value removed; table row shows closed; two-day plan with Sety I is EGP 4,920; keyword updated.
- EG-03 hotels (fixed): where-to-stay Luxor upper choice Sofitel Winter Palace (closed until July 2027) replaced by Hilton Luxor Resort & Spa (New Karnak, no rate, as before); Aswan entry renamed Old Cataract Hotel with the Nile Wing renovation until July 2027 (Mandarin Oriental release, 11 Feb 2026).
- EG-04 flying after diving (fixed): red-sea-diving gives DAN's 12 / 18 / 24 hour intervals and says a two-dive day means 18 hours.
- EG-05 NMEC (fixed): cairo says the 18:00-21:00 session is Friday only; daytime last tickets 16:00 (nmec.gov.eg/opening-hours).
- EG-06 last entry (fixed): luxor (Karnak 16:00; Valley of the Kings 16:00 in winter), aswan (Philae and Unfinished Obelisk 15:00), Abu Simbel 16:00 in abu-simbel, aswan, festivals and best-time (egymonuments.com details pages).
- EG-07 Abu Simbel prices (fixed by channel): ministry list 750/375 (1,200/600) and egymonuments.com 822/445.50 (1,272/670.50) both given, budget for the higher, in abu-simbel, aswan, festivals, best-time, first-trip, 7/10/14-day itineraries and trip-cost.
- EG-08 polio (qualified): entry-egypt and health-and-safety attribute the four-country list to Germany, cite EgyptAir's different 2024 list, and tell readers with time in a polio country to check with their airline.
- Kept as before: the hedged Egypt visa fee 2027 and Giza 07:00 vs 08:00 sentences.

### Re-audit translation (2026-11-29)

- Changed strings translated into all 14 languages from the re-audit English (`translation_batch.py --since`), then a
  full independent review per language (every changed record read against the English) and cross-language sweeps for
  31 patterns (`.work/translations/BRIEF-rv.md`): Oman "they must arrive" = visitors, the 35 km belongs to Ras al Jinz,
  "asks" ≠ "requires", "lists no" ≠ "does not require", the third night covers all three Turkish coast items, the beach
  signs "on the day" = the day of your visit, sentence order of inserted warnings.
- Late English edits (Istanbul age 9, JETT, Palace in Motion, first-trip-oman OMR 420/839, Wadi Rum Nomads 09:30)
  in a second round, read by a second agent.
- Source notes: German "Stand dd.mm.yyyy" in English notes is now "as of <date>"; the internal "Re-audit 2026-11-29:"
  label was removed from notes in all 15 languages.
- translation_check passes with no errors; overlays marked reviewed, then published.
