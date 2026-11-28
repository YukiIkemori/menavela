# Jordan edition log

- Stage: translation-prechecked (2026-11-28; see "Translation precheck"). Earlier: english-drafted (2026-11-28). Next: precheck (thread "Verify English articles for 4 countries",
  branch claude/project-thread-gcvzqk, fixes in docs/precheck/jordan/), then review, then merge.
- Branch: claude/project-thread-jsa4s7 (PR #5, draft). Country stays `hidden`; site noindex.
- Articles: 20 (plan: docs/jordan-plan.md; shared decisions: docs/jordan-writing-brief.md).
- Checks at handover: edition_lint 0 errors / 0 warnings; validate passes; article_check only reports the expected
  "published without review.factCheckedOn" on every draft.
- Advisory (read 2026-11-28): Germany against non-essential travel to all of Jordan; France against Aqaba and
  surroundings, Ma'an city, the north-east and the border zone with the Palestinian territories except for an imperative
  reason, strongly against Azraq and Mafraq; UK 3 km of the Syrian border; Canada 5 km of both borders, east of
  Ruwaished, non-essential Zarqa and Mafraq. Itineraries start and end at AMM, no Aqaba base, no desert castles.
  US (travel.state.gov) not readable from scripts. German edition ships with the other languages (Yuki, 2026-11-28).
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
  Viator offers not yet opened; France's undefined border-zone width for the Dead Sea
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
  are dated KAYAK snapshots; France's undefined border-zone width for the Dead Sea and
  Baptism Site.
- Scratch (not committed): `.work/review/jordan/` (editor contracts, checklists, edit and verdict files, photo-fix.md).

## Translation precheck (Claude, 2026-11-28)

- Stage: **translation-prechecked** (all 14 languages passed the residual sample). Statuses stay `translated`;
  the country stays hidden. Translations were made from the English merged in d56f16f (PR #5) plus the
  `keywords` added to jordan-7-days and jordan-10-days on this branch.
- Process (skill `menavela-precheck-translation`): per language two fresh fidelity workers who did not translate it
  (group A: country.json and the 10 practical guides; group B: the 10 place and itinerary guides) read every
  string against the English with a 22-item pattern list, then cross-language checks, then a 150-row residual
  sample by a third fresh worker. `translation_check.py jordan LANG`: 0 errors in every language.
- Cross-language checks found two booking-critical patterns the per-language passes and the samples had missed:
  (1) the Jordan Pass written as a bare "Pass/pas/passet/passi" where that word means passport (what the pass
  waives, where to show it, "print the pass"): fixed in de 42, da 48, no 47, sv 49, nl 28, fi 36, hu 9 strings (cs: about 17 in its fidelity passes);
  (2) "a London return" (round trip) read as the flight back: pl (fixed in the sample), cs 11 and da 16 strings; fr it es pt
  de no sv nl fi ro hu were already right.

| Lang | Fidelity A real (booking) | Fidelity B real (booking) | Sample seed | Sample errors (booking) | Result |
|---|---|---|---|---|---|
| de | 70 (6) | 27 (7) +21 names | 26112801 | 3 (0) | PASS |
| fr | 28 (5) | 46 (10) | 26112802 | 0 (0) | PASS |
| it | 64 (6) | 56 (6) | 26112803 | 2 (0) | PASS |
| es | 23 (2) | 17 (6) | 26112804 | 2 (0) | PASS |
| sv | 26 (4) +36 names | 25 (7) +42 names | 26112805 | 5 (1) | PASS (at the limit) |
| nl | 22 (2) | 34 (8) | 26112806 | 1 (0) | PASS |
| da | 26 (5) | 20 (7) | 26112807 | 3 (0) | PASS |
| no | 28 (6) | 57 (16) | 26112808 | 2 (0) | PASS |
| pl | 83 (8) | 148 (5) | 26112809 / 26112813 | 6 (4) / 3 (0) | FAIL, fixed, PASS on new seed |
| fi | 95 (~14) | 96 (~28) | 26112810 | 2 (0) | PASS |
| pt | 20 (3) +25 | 31 (7) | 26112811 | 1 (0) | PASS |
| cs | 31 (12) | 41 (18) | 26112812 | 4 (0) | PASS |
| ro | 39 (7) | 79 (12) | 26112814 | 4 (1) | PASS |
| hu | 65 (5) +names | 45 (11) +132 names | 26112815 | 3 (0) | PASS |

- Seeds used by the precheck (the reviewer must draw with other seeds): 26112801-26112815.
- Recurring errors fixed in most languages: the 4,750 fils price tag (needs "fils" and "not four thousand dinars"
  in comma-decimal languages); hours:minutes durations in petra/jordan-10-days sources written as decimals;
  "arrive by early afternoon / by midday / start back by mid-afternoon" losing "at the latest"; "each government's
  lines" read as borders; Germany's "outside its border areas" read as Germany's; descriptions shortened to 170
  characters that dropped night counts; "JOD 70 a person for two" read as a total; the JETT relative clause in
  transport offers[1].fit; "Petra alone deserves" read as "only Petra".
- Checker note: in the fuel sentence "JOD 1.375 for octane 95 and JOD 0.900", `translation_check` reads "95" as a
  JOD amount, which forced stilted wording in several languages; worth fixing in the checker or the English.
- Open, not errors (left for the reviewer): Siq Trail name forms in no/fi ("Siq Trail" vs translated);
  "Jordan Tourism Board" translated vs kept in English in sv body text; FCDO label wording varies in nl;
  pl keeps "granice" for "lines" in health and solo-female (metaphor, consistent).
- Scratch (not committed): `.work/qa/jordan/` (fix files fid-LANG-GROUP.json, samples, xlang-*.json).


## Translation review (Claude, 2026-11-28)

- Stage: **translation-reviewed** (skill `menavela-review-translation`, step 0b). Reviewer: a separate Claude thread that
  neither translated nor prechecked. All overlays marked `reviewed`; the country stays **hidden**, site noindex.
- Mechanical: `translation_check.py jordan` 0 errors in every language (before and after the fixes); generate + validate pass
  (1981 pages, 0 indexable); unit tests 320 OK.
- Residual sample: 150 long strings per language with new seeds (31128101-31128114, de..ro in site order), by fresh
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
| de | 31128101 | 1 / 0 | PASS | 10 |
| fr | 31128102 | 0 / 0 | PASS | 14 |
| it | 31128103 | 1 / 0 | PASS | 4 |
| es | 31128104 | 1 / 0 | PASS | 10 |
| sv | 31128105 | 0 / 0 | PASS | 8 |
| nl | 31128106 | 0 / 0 | PASS | 2 |
| da | 31128107 | 2 / 0 | PASS | 7 |
| no | 31128108 | 2 / 0 | PASS | 4 |
| fi | 31128109 | 0 / 0 | PASS | 22 |
| pl | 31128110 | 1 / 0 | PASS | 7 |
| pt | 31128111 | 0 / 0 | PASS | 0 |
| cs | 31128112 | 0 / 0 | PASS | 2 |
| hu | 31128113 | 0 / 0 | PASS | 2 |
| ro | 31128114 | 0 / 0 | PASS | 10 |

## Cross-country and theme guides (English drafted) (2026-11-28)

- Stage for this guide only: **english-drafted** (`review.status: drafted`, registry `drafted`, no `factCheckedOn`,
  not translated, not built). Branch `x32-jordan`. The 20 reviewed guides are unchanged.
- Slug: `jordan-and-egypt-14-days` (itineraries): 14 days / 13 nights, in at CAI, out at AMM. Egypt 7 nights
  (Giza 2, Luxor 2, Aswan 2, Downtown Cairo 1) as in egypt-7-days plus a Cairo night; Jordan 6 nights (Amman 2,
  Wadi Musa 2, Wadi Rum 1, Dead Sea 1) as in jordan-7-days. Route map `routemaps/jordan-and-egypt-14-days.json`
  (checked in en, de, pl), 6 photos, 8 named hotels (the four Egyptian ones with `"country": "egypt"`), 5 Viator
  offers reused from the two reviewed 7-day guides.
- Advisory decision: the two countries are joined by the Cairo-Amman flight. The Aqaba-Nuweiba ferry and the road
  across Sinai are described and left out: France advises against Aqaba except for an imperative reason, Canada asks
  for vigilance at Aqaba port, and the Nuweiba-Cairo roads cross the Sinai interior (UK all but essential north of
  the St Catherine-Nuweiba road except the coasts; Canada north of St Catherine-Nuweiba-El Tor; Germany warns
  against the Suez-Taba road and against unaccompanied overland trips in South Sinai; France formally against Sinai
  north of Suez-Taba). All eight advisory pages were read on 2026-11-28.
- Gate: article_check reports only the expected missing `factCheckedOn`; edition_lint 0 errors (3 warnings, all
  "WhatsApp" in the older guides' sources); generate + validate pass (1981 pages; with the draft switched to
  published for a test build, 1982 pages validated, then switched back).
- Open items: (1) the blind editor score was not run (the writer's session could not start a worker);
  (2) Cairo-Amman flight facts rest on KAYAK's route page (no airline page readable); (3) AB Maritime's fare and
  nightly 23:30 sailing are carried from the aqaba guide, not re-read (the page showed no price block), and the
  entry guides call the schedule weekly; (4) GOV.UK gives USD 30 and AB Maritime USD 25 for the visa at Nuweiba
  port, both stated; (5) the open-jaw flight from home is a modelled GBP 500, not a quoted fare; (6) Egypt food
  EGP 800 a day and Jordan JOD 25 a day are the reviewed guides' estimates; no Egyptian SIM price; (7) 76 sources,
  most carried over from the two reviewed itineraries with the same check date; (8) "the roads from Nuweiba cross
  the interior of Sinai" is from the map, not an official page; (9) `content/jordan/routes.json` does not exist, so
  no "where to go next" row was added, and no existing guide links to the new one yet (it is a draft: add
  `related` links from jordan-7-days / jordan-10-days when it is reviewed).
- Blocked or unreadable, never worked around: rj.com route pages (Page Not Found), egyptair.com destinations (File
  Not Found), flightsfrom.com (bot wall), info.flightmapper.net (500/503), viator.com, travel.state.gov; cbj.gov.jo
  shows no rates to scripts (rates carried from the reviewed guides).
