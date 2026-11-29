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

## Cross-country and theme guides (English reviewed) (2026-11-28)

- Stage for this guide only: **english-reviewed** (`review.status: published`, registry `published`,
  `factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` 2026-11-28). Not translated. Jordan stays `hidden`.
  Branch `x32-jordan`. Checked by an agent that did not write it (precheck + review skills, this guide only);
  no worker could be started, so the reviewer did every step itself.
- Slug: `jordan-and-egypt-14-days`. Verdict: **pass, 8.5/10** on the reviewer's own read against
  `briefs/editor.md` (not a second blind worker).
- Claims ledger (`docs/precheck/jordan/english-claims.json`): 210 sentences: ok 121 (each with a quote from the
  page read that day), general 84 (day headers, "sleep in" lines, at-a-glance bullets, cross-references),
  unverifiable 5; before that 11 sentences were fixed (10) or softened (1); none removed. `claims.py check` passes
  (the general share is above 25%, as in the other two Jordan itineraries, because of the day lines).
- Fixes that change a booking or a number:
  - The budget counted three Cairo airport rides; the route makes four (days 1, 3, 7, 8). Egypt part
    EGP 89,900 (was 89,600); whole trip about USD 3,700 for two (was 3,690), still about USD 1,850 each.
  - The text said the 10% buffer pays for taxis and boats in Luxor and Aswan. EGP 2,900 for two cannot, and
    egypt-7-days puts them on top. They are now stated as extra in the answer, the budget and the FAQ.
  - Germany's Jordan advice made exact: strongly against the Syrian border area, the north-east and the Iraqi
    border region, against non-essential travel to the rest of Jordan. One government per sentence.
  - "Luxor and Aswan" 41°C became "Luxor" (the source is Luxor's WMO file). KAYAK's London-Cairo figure is
    "recent deals", not a typical range. FAQ: "the direct road from Nuweiba to Cairo".
  - Added from the reviewed guides: day 5 train about three hours; day 14 about 65 km to the airport; a source
    for "Mount Nebo is not in the Jordan Pass" (Jordan Pass, Biblical Trail page).
- The writer's open items, settled:
  1. **Ferry**: AB Maritime's passenger page states, in the price and timetable tabs it embeds as JSON, Aqaba to
     Nuweiba daily at 11:30 pm, due 02:30 am, USD 85 one way (read 2026-11-28; `readpage.py` strips that JSON, so
     `claims.py verify` reports "quote not found" for this claim; the note says how it was read). The text stays
     "nightly 23:30 / USD 85", as in `aqaba`. The operator's FAQ says "a regular weekly schedule", which
     `entry-jordan` and `egypt/entry-egypt` repeat; that is a timetable set by the week, not one sailing a week.
     Those two guides were not changed (reviewed and translated); wording them "every night at 23:30" at their
     next edit would remove the doubt.
  2. **Visa at Nuweiba**: GOV.UK USD 30, AB Maritime USD 25 (single entry). Both official, both read that day,
     both stated with who says which.
  3. **Cairo-Amman flight**: KAYAK's route page re-read (1 h 20 to 1 h 35 nonstop; Royal Jordanian 28 and
     EgyptAir 24 flights a week; one-way deals USD 130 and USD 145). rj.com and egyptair.com are not readable
     from scripts and were not worked around. The text names KAYAK and gives no departure time.
  4. **Buffer rule**: 10% of everything except rooms, flights and visas, one rule for both countries, stated in
     the text. egypt-7-days uses 10% of everything; the two guides do not quote each other's totals.
  5. **Sources**: 78 (76 + 2 added). Every one backs a sentence (two countries' itineraries and eight advisory
     pages), so none was cut. Above the guideline of about 40; Yuki may prefer a shorter public list.
  6. **Links to the guide**: the generator already lists it on the Jordan hub and on `amman`, `petra`,
     `wadi-rum`, `dead-sea`, `first-trip-jordan` and `jordan-trip-cost` (English build). `related` in
     jordan-7-days / jordan-10-days and any link from the Egypt edition were left for the translation stage,
     because those guides are translated and the new one is not.
- Advisories (read 2026-11-28: GOV.UK, Auswärtiges Amt, France Diplomatie, travel.gc.ca, for Egypt and Jordan):
  the route does not enter Sinai, the Western Desert, Aqaba or any border zone. Germany advises against
  non-essential travel to all of Jordan outside the areas it warns against strongly, and France's "Aqaba and its
  surroundings" and "border zone with the Palestinian territories" are undefined for Wadi Rum and the Dead Sea.
  The text says so once each, as the Jordan edition decided for jordan-7-days.
- Photos: six Commons files opened; licence and SHA-1 confirmed through the Commons API (CC BY 4.0, CC BY-SA 4.0,
  CC0); not used elsewhere in the Jordan or Egypt editions; no freedom-of-panorama flag. Offers: the five Viator
  products were tied to their product codes by search results with viator.com titles (viator.com itself is 403).
  Route map rendered in English and looked at (flights Cairo-Luxor, Aswan-Cairo, Cairo-Amman; train Luxor-Aswan;
  car in Jordan; nothing across Sinai).
- Not readable in the review, never worked around: uber.com ("Not Acceptable": EGP 293 and 35 minutes rest on
  the Egypt ledger's quote of the same day), ihg.com ("Access Denied": the Holiday Inn private beach rests on the
  Jordan ledger), viator.com, rj.com, egyptair.com.
- Gate: `article_check` OK; `edition_lint jordan` 0 errors (3 old "WhatsApp" warnings); generate + validate pass
  (1982 pages, 126 published articles); 320 unit tests pass.
- Sentences rewritten for translation: the four-government Jordan sentence (now four sentences), the Nuweiba
  visa sentence (three sentences), "The UK government words the condition as at least three nights. This route
  spends six nights in Jordan." Kept and worth a cross-language check: "so a delay in Upper Egypt costs you an
  afternoon in Cairo and not the flight to Jordan"; "stays inside the UK's coastal exception but not inside
  Germany's advice".
- Open for Yuki or the next stage: the open-jaw flight from home is a modelled GBP 500, not a quoted fare; food
  is the editions' estimate (EGP 800 and JOD 25 a day each); no Egyptian SIM price is in the total; the editor
  score is the reviewer's own.

## Cross-country and theme guides (translation prechecked) (2026-11-28)

`jordan-and-egypt-14-days` in 14 languages, checked by an agent that did not translate it. Status stays `translated`.

- Scope: 315 strings per language; 153-160 per language are reused verbatim from reviewed Jordan and Egypt
  overlays (glanced for fit: day and night numbers, links), the rest (about 160 per language) were read in full
  against the English, by path across all 14 languages.
- Mechanical: `translation_check.py` 0 errors in all 14 languages; `translation_numbers.py` proposes nothing;
  `translation_qa.py` no `short` or `register` hit for the guide (`lang` and `dup` hits are false positives).
  Warnings read one by one: the negation cues ("only official ticket site", "not in the Jordan Pass", "except
  for an imperative reason") are all present; "extra numbers [60]" in cs and pl is "the 1960s" written as
  "60. léta 20. století" / "lata 60. XX wieku".
- Fixes: 38 strings. da 6, no 6, pl 7, sv 3, nl 3, fi 3, de 2, pt 2, hu 2, fr 1, it 1, es 1, ro 1, cs 0.
- Error patterns:
  1. **"a nightly sailing at 23:30"** read as a night-time sailing, not one every night (de, sv, nl, da, no, pl).
     Now "every night", as the English review settled it.
  2. **"by early afternoon"** without "at the latest" in the Petra Monastery sentence (sv, nl, da, no, fi, pl).
  3. **"before the flights from home"** translated as time ("before you fly") in the answer and the budget
     (da, no, pt). Now "not counting the flights from home".
  4. **12-hour times kept in the ferry source note** ("11:30 pm", "02:30 am") while the body has 23:30 and 02:30
     (de, sv, nl, da, no, fi, pl). Now 24-hour in all 14 languages.
  5. **"avoid all travel"** without "all" in two Canada source notes (hu). The same phrase stands in the
     reviewed `hu/transport-jordan` `sources` note (not in this task's scope).
  6. Single strings: pl singular "visa" for two travellers' Egyptian visas (twice) and two grammar slips; fi
     "weeknight rates" as "weekday evening"; da and no "on the ground" as literally on the soil; ro "resort" as
     "stațiune" (a resort town) for a hotel; fr, it, es photo alt "seen across the water" as "seen from the water".
- Translators' unsure points, settled:
  - "open-jaw ticket": kept as each language's reviewed overlays have it (loanword, de "Gabelflug"); every
    first use is followed by "into Cairo, out of Amman", which explains it.
  - "four Cairo airport rides" (days 1, 3, 7, 8; EGP 1,200): correct in all 14.
  - "St Catherine-Nuweiba road": the saint's name is localised as in each language's reviewed Egypt overlays
    (ro keeps "St Catherine", as its Egypt overlay does). cs and pl write Nuweiba and El Tor here, while their
    Egypt overlays have Nuvajba / At-Tur in places: left, see open items.
  - France's "except for an imperative reason": pl "z wyjątkiem ważnego powodu" is the wording of the reviewed
    pl Jordan overlays and was kept for consistency. It is weaker than "imperative" (see open items).
  - hu "Jordan Passt" and other suffixed forms, cs and pl "1960s", es "Día N:" headings: as in the reviewed
    overlays, kept. Descriptions in de, ro and hu are within 170 characters and keep "14 days" and "13 nights".
- Residual sample (self-measured): 6 long new strings per language, seeds 41128201-41128214 (de..ro in site
  order), drawn from this guide's new strings with English of 120 characters or more (pool 79 per language),
  read by language after the fixes: **84 rows, 0 errors, 0 booking-critical**. The task allowed no fresh worker,
  so the sample was read by the same checker who did the full read; the reviewer should draw with other seeds.
  Seeds used for Jordan so far: 7311, 26112801-26112815, 31128101-31128114, 41128201-41128214.
- Gate: generate + validate pass (1996 pages, 126 published articles); route map opened in de and pl (7 stops,
  local place names, legend and night labels translated).
- English, for the editor (not changed): `sources[0]` spells "Nuweibaa" where the rest has "Nuweiba";
  "a nightly sailing" can be read as night-time or every night ("a sailing every night at 23:30" is safer);
  `sources[18]` quotes 12-hour times while the body is 24-hour; `sources[48]` quotes the operator's Wadi Rum
  entrance fee as JOD 7 while day 12 says JOD 5; the Jordan Pass condition is "two nights (3 days)" on the pass
  site and "at least 3 nights" on GOV.UK (the text already says who says which).
- Open for the reviewer: pl "ważnego powodu" for France's "raison impérative" across the pl Jordan edition
  ("nadrzędnego powodu" would be closer); cs and pl Sinai place names differ between the Jordan and Egypt
  editions; hu `transport-jordan` "avoid all travel"; the "sleep in X, night N" line is worded differently in
  the Egypt days and the Jordan days in sv, nl, no and ro (each reused from its own edition); `related` links to
  the new guide from jordan-7-days / jordan-10-days and from the Egypt edition are still not set.
## Founder travel notes (2026-11-28)

9 guides carry a first-hand note by Yuki Ikemori (`experience`), taken from Yuki's own trip diary (WordPress
export supplied by Yuki) and Yuki's own photos (`<slug>-note.webp`). Nothing in a note is invented; where the diary
was thin the note is short. Old prices are left out unless the price is the point of the story. Notes are dated by
`visited` and describe that visit, not today's rules.
Translated into the 14 languages by one set of workers and checked sentence by sentence by workers that did not
translate them (fixes applied; `translation_check.py` shows no error for `experience`). Overlay statuses and
`sourceModifiedAt` were not changed.

## Corrections 2026-11-29

English fixes from the region-data checks (plan `.work/region/guide-fixes-plan.md`), applied by Claude on the branch `local-guide-fixes`. Guides changed (6): `best-time-jordan`, `entry-jordan`, `festivals-and-events-jordan`, `first-trip-jordan`, `health-and-safety-jordan`, `jordan-food`. Each has `modifiedAt` 2026-11-29 and a `review.notes` line; the claims ledger was re-extracted and `claims.py check jordan` passes.

- **Ramadan 2027.** Every guide now says "expected to begin on or around 8 February 2027" (coordinator's decision, 2026-11-29), in step with the site calendar (Diyanet calculation, 1 Ramadan 1448 = 8 February 2027). This replaces the edition decision of 2026-11-28 for 7 February; Canada's page still says "on or around February 7", and the source notes that quote it are unchanged. Guides: `best-time-jordan`, `festivals-and-events-jordan`, `first-trip-jordan`, `health-and-safety-jordan`, `jordan-food`.
- The Diyanet source entry of the festivals guide was copied into `first-trip-jordan`, `health-and-safety-jordan`, `jordan-food`, which had Canada as their only source for the date.
- `festivals-and-events-jordan`: Dead Sea Ultra Marathon given as listed by AIMS for Friday 2 April 2027 (page read 2026-11-29: "Fri 2 April 2027"), with "confirm the date with Run Jordan"; AIMS source added.
- `entry-jordan`: the Nuweiba ferry is daily and the Taba ferry weekly, with a link to the Aqaba guide; AB Maritime's home page added as a source (read 2026-11-29: regular daily passenger trips). The operator's FAQ page still says "regular weekly schedule".
- **Translations (2026-11-29).** The changed strings were carried into the 14 overlays of these guides (de fr it es sv nl da no fi pl pt cs hu ro) by one agent per language and checked against the English by a different agent per language, which then marked them `reviewed`; `translation_check.py jordan` shows 0 ERROR and every overlay of the country is `reviewed`. Strings the checkers fixed: pt `first-trip-jordan` repeated year; hu `transport-jordan` "avoid all travel"; fi "klo" before clock times (`entry-jordan`, `festivals-and-events-jordan`). `review.translator` of the six restamped overlays per language now reads "Claude" (was "Claude (Opus)"); left as stamped.
- Tool problem found in this round: `translation_batch.py apply` rebuilt each overlay without its top-level `experience` block (Yuki's travel note), so the translated note was lost in six overlays per language; they were restored from HEAD. Fixed in `tools/content_paths.py` (`scalar_entries` and `translated_skeleton` now carry `experience.text` and `experience.alt`; test `tools/test_experience_translation.py`); `claims.py` skips the note. `apply` still leaves out `review` on purpose, so run `--stamp` and, after the independent check, `--mark reviewed`.
- `entry-jordan` (English only): the AB Maritime source note read "USD 150 return over two years"; it now reads "USD 150 return for passengers over two years old", as the Aqaba guide. All 14 overlays already gave it as an age; none changed. The same note in `aqaba` (`sources`, "over two years.") is unchanged.

## New guide: day-trips-from-amman (english-drafted, 2026-11-28)

- Stage: english-drafted. Next: precheck and review by an agent that did not write it (skills
  `menavela-precheck-english`, `menavela-review-english`), then translation. Not public, not built
  (`review.status: drafted`, registry row `planned`).
- Branch `x-jordan-daytrips` from `origin/main` (2a59309b). Files: `content/jordan/en/day-trips-from-amman.json`,
  its registry row, four photos in `content/jordan/photos.json` and `site/assets/photos/jordan/`, and
  `day-trips-from-amman` added to the English `related` of `amman`, `jerash`, `madaba-and-mount-nebo` and
  `dead-sea` (overlays carry no `related`, so no overlay change).
- Shape: planning guide like `egypt/day-trips-from-cairo`: three trips (Jerash with Ajloun Castle; Madaba,
  Mount Nebo and the Dead Sea; Salt), comparison table, cost table for two, "trips we leave out" section,
  8 FAQs, tripNeeds with three Viator tours already accepted in the reviewed guides. No hotel or food box,
  no route map (not an itinerary).
- Checks at handover: `article_check` OK apart from the expected "published without review.factCheckedOn";
  `edition_lint.py jordan` 0 errors (3 old warnings in other guides); generate + validate pass (2161 pages,
  0 indexable); unit tests 337 OK.

### Open points for the verifier

1. **Blind editor score not run** (no worker tool in the writer session); run `briefs/editor.md` and fix to 8.5.
2. **Umm Qais left out** on the safe side: measure its distance from the Syrian border (UK 3 km, Canada 5 km;
   France's strip next to the red zone has no stated width). "In Irbid governorate, close to the border along
   the Yarmouk" rests on MOI's Irbid page plus general knowledge.
3. **Desert castles left out**: France's Azraq/Mafraq alert is from the PDF (not re-read this session);
   "on the road to Azraq" and "Zarqa governorate takes in Azraq" are general knowledge.
4. **Salt is new research** (JTB As-Salt page, MOI Balqa 29 km, JTB fee list, Jordan Pass hours). Which museum
   Abu Jaber House is in the fee list ("Cultural Center & Folklore Museum") or the Jordan Pass list
   ("Historical Museum") is not stated; the text keeps the names apart. No UNESCO inscription year
   (whc.unesco.org blocks scripts). No Salt bus source: car or Careem only.
5. **Not re-read today** (reused from the reviewed guides with their sources): JTB Jerash and Madaba pages,
   MOI Madaba, Vatican News, Jordan Pass Biblical trail, RSCN PDFs, QAIA, JTB Petra page, the France PDF,
   and JETT (JavaScript; no readable text).
6. **Writer's arithmetic**: "about 1,200 m" from Madaba (774 m) to the Dead Sea (427 m below sea level);
   petrol litres per day (12 / 9 / 5) are estimates at about 8 l/100 km; lunch JOD 20 for two is the
   edition's usual estimate, no local menu read.
7. **Photos**: the Ajloun Castle photo is a 1995 scan with a parked Land Cruiser; replace it if a recent
   exterior of similar quality turns up.
8. The Baptism Site is kept out of the Dead Sea day (France's border-zone advice), as in
   `madaba-and-mount-nebo`; `dead-sea` still describes it with the French caveat.

## day-trips-from-amman: English precheck and review (Claude, 2026-11-28)

- Stage: english-reviewed (independent check; the reviewer did not write the guide). Branch `x-jordan-daytrips`
  (origin/main merged in first; this log is main's file with the writer's section appended).
- `review.status` is set to `reviewed` with `factCheckedOn`, `photosApprovedOn` and `offersCheckedOn` 2026-11-28, as
  the run instructions asked. The rest of the edition marks a reviewed English guide `published` (generate.py and
  validate.py only know `published`), so this guide is not built yet and its registry row stays `planned`; switching
  both to `published` (country still hidden) was refused by this session's permission check and is left to the
  coordinator.
- Claims: 88 (ok 72, general 13, unverifiable 3: Jerash minibuses, app-ride and driver fares, St George's and beach
  gate prices). Every ok quote was re-found on its page by script except qaiairport.com ("The request is blocked";
  quote kept from the edition's precheck read; not worked around). `claims.py check jordan`: 0 problems.
- Blind editor read (briefs/editor.md, by the reviewer; no separate worker could be started): 7.5 before, 8.5 after
  the fixes, closed by checklist. Fixes: JETT and before-dark cautions said once each where they change a booking;
  Jerash summer-hours hedge cut; unsourced details replaced with JTB wording (Ajloun "green hills", Madaba map
  "Jerusalem as the navel of the earth"; "an hour's visit", the Nebo dress line, "tall columns", "runs north",
  "desks in the arrivals hall", "Uber operates in Amman" removed or reworded); Salt UNESCO sentence and Jordan Pass
  museum names as published, fee-list names kept apart.
- Advisories (safe side, decided): Umm Qais stays out (JTB: the site looks across to the Golan Heights; about 4 km
  from the Golan line on Natural Earth 1:10m, so not clearly outside Canada's 5 km or the UK's 3 km; Germany and
  France give no width). Desert castles stay out (France PDF: Azraq and Mafraq areas strongly advised against and the
  north-east except for an imperative reason; Germany: north-east strongly; Canada: Zarqa governorate non-essential;
  no page places Kharana or Amra outside them). Baptism Site stays out (France, Palestinian-territories border zone).
  General-knowledge sentences removed (Umm Qais in Irbid by the Yarmouk; Zarqa takes in Azraq; Baptism Site on the
  West Bank border); MOI Irbid dropped; JTB Umm Qais, JTB desert castles and baptismsite.com added as sources.
- Salt research verified: JTB As-Salt page (three hills, Ottoman regional capital, UNESCO wording, sixth site,
  Abu Jaber House folklore museum and trail map, Hammam Street, Great Mosque, Al-Khader, English Complex, 1923
  school, Archaeological Museum 1986), MOI Balqa 29 km, JTB fee list (JOD 2 / JOD 1), Jordan Pass list (As-Salt
  Museum, As-Salt Historical Museum, 08:00-17:15). Whether Abu Jaber House is the fee list's "Cultural Center &
  Folklore Museum" is still not stated anywhere; the names stay apart.
- Offers: the three Viator products tied to their codes by search results (viator.com never opened). Photos: the 1995
  Ajloun scan replaced by "Ajlun Castle in 2009.jpg" (CC BY 3.0 de) as `day-trips-from-amman-5`; all four checked on
  the Commons API (licence, categories, no FoP or deletion template) and against every photos.json (753, no reuse).
- Checks: article_check OK; edition_lint 0 errors; generate + validate pass (2161 pages, 0 indexable); unit tests
  337 OK.
- Open polish (not blocking): no lunch suggestions or local dishes (planning guide, no food box by rule); beach and
  St George's prices unpublished; the swimming caution is general knowledge, as in `dead-sea`.

## Translation precheck of the batch-2 guides (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc1-c 859637fa): precheck (pt cs hu ro) of day-trips-from-amman. One fix: pt "motorista por um dia inteiro". Open: cs "pouštní zámky" vs "hrady" in other cs guides. 26 rows/lang: 0 errors.
- de fr it es sv (precheck, x-pc1-a ddc5fe41): precheck de/fr/it/es/sv of day-trips-from-amman: 9 fixes. "Through April 2027" made inclusive in de/fr/it/es; St George's Church ticket cell clarified in all five (booking-critical). Samples (seed 7314, 44/lang) 0 errors. Follow-up: transport-jordan fr/es "jusqu'en avril 2027"/"hasta abril de 2027" need "inclus"/"inclusive".
- nl da no fi pl (precheck, x-pc1-b 20444a28): precheck of day-trips-from-amman in nl da no fi pl. 5 fixes (pl 4, fi 1). Seeds 7601–7605, pool 9150.

## Area and region maps (Codex, 2026-11-29)

### City area maps (2026-11-29)

`validate.py` refuses area maps for unpublished guides. While `jordan` is hidden these files wait here.
At publication (skill `menavela-publish`), move `docs/research/jordan-staged/areamaps/*.json` into `content/jordan/areamaps/`.

- [`amman`](../research/area-maps/amman.json), with OSM background `site/geo/cities/amman.json`. Downtown, Jabal Amman, Jabal al-Weibdeh, Citadel and Jabal al-Hussein/Abdali. The Abdali terminal uses the OSM JETT bus-station way, distinct from the ticket office.

Re-check `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py jordan <slug> en de fi --mobile --out /absolute/path/to/preview`.

### Region maps (2026-11-29)

- `first-trip-jordan`: built and staged in `docs/research/jordan-staged/areamaps/`; spec `docs/research/area-maps/regions-jordan.json`.
- `best-time-jordan`: built and staged in `docs/research/jordan-staged/areamaps/`; spec `docs/research/area-maps/regions-jordan.json`.
- `where-to-stay-jordan`: built and staged in `docs/research/jordan-staged/areamaps/`; spec `docs/research/area-maps/regions-jordan.json`.

## Translation review: day-trips-from-amman and jordan-and-egypt-14-days (Claude, 2026-11-29)

- Stage **translation-reviewed** for the two overlays that were still `translated` (`day-trips-from-amman`,
  `jordan-and-egypt-14-days`) in all 14 languages; the 20 reviewed overlays were not touched. Branch `x-rv-jo-om`.
  Reviewer did not translate or precheck these strings (skill `menavela-review-translation`, step 0b).
- Residual sample: every long string of the two guides (102 rows per language, English 120+ characters, not
  sources), seeds 52911501-52911514 (de..ro in site order), each language read by a fresh worker who had not fixed
  it. Acceptance scaled to the pool: at most 3 real errors and 1 booking-critical. Results: de 0, fr 0, it 0, es 0,
  sv 1, nl 0, da 1, no 1, fi 0, pl 0, pt 0, cs 1, hu 0, ro 0; **0 booking-critical; all PASS**. The reviewer also
  read 35 rows in all 14 languages side by side (seed 52911301): no further errors.
- Errors found: sv "många mils avstånd" for "many miles" (a Swedish mil is 10 km; also fixed in `sources[9]`);
  da, no `answer` read "JETT runs no coach for these days" as "on these days" (JETT does not run on those days) -
  checked in all 14, de and nl had the same reading and were fixed; cs one case ending. Uncounted wording fixes in de
  and it.
- Pattern sweeps: pl France "except for an imperative reason" was "z wyjątkiem ważnego powodu" (an important
  reason, weaker); now "ważnego, nieodzownego powodu" as in the reviewed Oman pl overlays (11 strings). pl
  "wszelkie" and no "alle" occur only where the English says "all travel" or "any road travel" (correct). fr/es
  "inclus"/"inclusive" agree. cs "pouštní zámky" (the usual Czech term) is used throughout the day-trips guide; "Hrad
  Adžlún" is the real castle. "at short notice" is right in all 14.
- Strings changed: 20 (pl 11, de 2, sv 2, nl 1, da 1, no 1, it 1, cs 1). `translation_check.py jordan`
  0 errors; `translation_numbers.py` proposes nothing; generate + validate pass with 0 indexable pages.
- Open (reviewed overlays, outside this task): the other pl Jordan overlays still use "z wyjątkiem ważnego powodu"
  / "chyba że z ważnego powodu" (about 45 places) for France's "imperative reason"; cs uses both "pouštní zámky"
  (amman, first-trip) and "pouštní hrady" (jordan-10-days, health-and-safety); hu writes "Jordan Passszal" (AkH
  would hyphenate a name: "Jordan Pass-szal").

## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 50 strings (cs 3, it 2, no 1, pl 44): pl: France's "except for an imperative reason" was "z wyjątkiem ważnego powodu" / "chyba że z ważnego powodu" -> "ważnego, nieodzownego powodu" (and "ważnych, nieodzownych powodów" for night driving), as the reviewed Oman pl overlays and day-trips-from-amman use; cs: desert castles "pouštní hrady" -> "pouštní zámky" (jordan-10-days FAQ, health-and-safety-jordan), as day-trips-from-amman; real castles (Ajloun, Kerak, Aqaba) stay "hrad"; it jordan-and-egypt-14-days KAYAK "with fees" no longer says taxes; no "turkist" -> "turkis". translation_check 0 ERROR; generate + validate pass, 0 indexable.

## 2026-11-29 Codex audit fixes (PR #43)

- English fixed from Codex's report-only audit (branch codex/audit @ 7ee540fb): see PR #43 for the list (Türkiye 2027 ticket tariff, Nile cruise and Wadi Rum offers, Egypt visa/digital visa/passport validity, Menkaure rotation, Giza 07:00 or 08:00, Jordan Pass 2 vs 3 nights, residence report, Western Desert exceptions, moved sources). English independently prechecked.
- Overlays: only the changed strings refreshed in 14 languages (translation_batch extract --since 3393b67f), applied on top of PR #40, independently prechecked by agents that did not translate (every changed string read; booking-critical fix: "the pass site" read as passport site in de da sv no fi pl cs pt). translation_check 0 errors; overlays that were reviewed on main marked reviewed again.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex High re-audit fix (Sheikh Hussein)

- Codex's High re-audit (relay ca6ed5f2): entry-jordan gave Sheikh Hussein Saturday hours. The Israel Airports
  Authority's Jordan River page (checked 2026-11-29): Sunday to Thursday 08:30-18:00, last admission 16:30; Friday
  08:30-16:00, last admission 14:30; Saturday closed. The Jordan Tourism Board's longer hours are named as outdated.
  Overlays refreshed in 14 languages, prechecked independently, marked reviewed and published again.

## 2026-11-29 Codex independent re-audit fixes

Claude verified Codex's re-audit (pinned 5bdb8c9e) against primary sources on 2026-11-29 and fixed the English only;
the 14 overlays of the changed strings still need refreshing (translate -> precheck -> review). Shared-file proposals:
`.work/reaudit/jordan-shared.md`.

- JO-1 (fixed): entry-jordan Allenby hours now the Israel Airports Authority's (Sun-Thu 08:00-18:30, Fri 08:00-15:30,
  Saturday closed, arrive 3 h before closing); Wadi Araba now IAA times (06:30-20:00, Fri-Sat 08:00-20:00, Israel
  time, arrive 30 min before closing); one line on the winter one-hour clock difference; FAQ 3 and `season` say both
  northern crossings close Saturday. No other Jordan guide repeats crossing hours.
- JO-2 (fixed): stay on arrival is three months, stamped at the border (MoI news, UK, Canada), in entry-jordan
  (answer, s0, s2, FAQ 0), money-jordan s1 and first-trip-jordan s5; the old JOD 40 two-month police extension is gone.
  Entry tables (site/entry-table.json, site/entry-americas.json) proposed, not edited.
- JO-3 (fixed): wadi-rum answer and s3 now plan from the camp's start time (Wadi Rum Nomads 09:30 check-in, 10:00
  departure, leave Wadi Musa by about 07:00, late-cancel/no-show terms).
- JO-4 (fixed): Turkish and Lebanese passports visa-free (RJ); e-visa issued on payment, JOD 40 / 60 two-entry /
  120 six-month multiple (MoI e-visa page); the Israel/West Bank return now points to the two-entry visa.
- JO-5 (fixed): "JETT runs no Wadi Rum service" -> no Petra-Wadi Rum coach (transport, first-trip, 7- and 10-day);
  transport notes JETT's listed Aqaba-Wadi Rum route; Dead Sea "through April 2027" limited to December 2026 in
  transport, dead-sea and day-trips (JETT sells about a month ahead).
- JO-6 (fixed): wadi-rum offers[1] title/fit: the camp night and dinner are an upgrade on Viator 173531P1 (audit
  evidence; viator.com not opened).
- JO-7 (fixed): airport taxi JOD 21.50 to downtown (LTRC fixed-fare table, PDF of 2018, board at the stand is the
  check) and Sariyah JOD 3.40 with Visa (operator) in amman, transport, money, first-trip; Amman budget JOD 134 for two.
- JO-8 (fixed): jordan-10-days day 9 states RSCN's minimum age of 18 for the wet trails, with the Dead Sea day as the
  alternative.
- JO-9 (fixed as a stated conflict): petra s3 gives PDTRA's JOD 10 (activity page) vs JOD 15 (fee list) for the
  Treasury viewpoints and a check at the Visitor Centre.
- Advisories (Yuki's rule): health-and-safety's four-government table re-read against UK, Germany (unchanged since
  29.10.2026) and Canada (Zarqa/Mafraq non-essential): still accurate; no change.
- Open: Wadi Rum entry fee is JOD 5 on MoTA's fee list and JOD 7 on Wadi Rum Nomads' page; jordan-7-days uses JOD 7,
  the other guides JOD 5. RJ's entry rules still show the old one-month stay for UK passports.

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
