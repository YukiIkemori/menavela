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
