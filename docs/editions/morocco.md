# Morocco edition log

## english-drafted (2026-11-28)

- Branch `claude/project-thread-rmlhfc`; 21 English guides, all `review.status: drafted`, 112 photos (4-6 per guide).
- Plan `docs/morocco-plan.md` (modelled on AsiaVela Uzbekistan), brief `docs/morocco-writing-brief.md`.
- Finish gate: article_check — only "published without review.factCheckedOn" (reviewer sets it); edition_lint 0 errors,
  1 warning (rabat "InDrive" is the app's real name); generate + validate pass; unit tests pass.
- Precheck (menavela-precheck-english) runs in the project thread "Verify English articles for 4 countries" on branch
  `claude/project-thread-gcvzqk` (docs/precheck/morocco/); fixes come back as patch_strings files.
- `docs/morocco-routes.draft.json`: "where to go next" routes; move to `content/morocco/routes.json` at publish
  (validate rejects routes for unpublished guides).

### Open items (details in each guide's review.notes)
- Blocked/unreachable: oncf.ma, oncf-voyages.ma, supratours.ma ("upstream request failed"); onda.ma, whc.unesco.org,
  travel.state.gov (403/Cloudflare); consulat.ma 404; acces-maroc.ma blocked; douane.gov.ma unreachable. No ONCF train
  times or fares anywhere; CTM route pages contradict themselves (Marrakech–Essaouira).
- Unsourced descriptive claims flagged in morocco-10-days, marrakech, fes, chefchaouen, merzouga, ouarzazate, first-trip.
- merzouga-and-the-sahara-4 and -6 are near-duplicates (Rissani gate): swap one.
- Monument fees partly rest on press (Le Matin, Le360); Ministry of Culture e-ticket prices read for Bahia, El Badi,
  Volubilis, Chefchaouen Kasbah.
- morocco-trip-cost leaves named extras outside the total (CMN–Rabat train, Chefchaouen–Fes coach, taxis, some meals,
  Majorelle, SIM, flights); first-trip and morocco-7-days carry no budget figures.
- Viator product IDs from search only; Marrakech destination d5408 unconfirmed.
- No region area map (no area-map spec for Morocco yet). Gnaoua 2027 could go into site/calendar.json.
- Blind editor score not run for any guide.

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk`, precheck commit on top of the writer head
  cab2df1 of `claude/project-thread-rmlhfc`. Next: the independent review, then merge.
- Guides checked: all 21. Ledger `docs/precheck/morocco/english-claims.json`: 1,075 live claims (ok 852, general 215,
  unverifiable 8) plus 471 resolved (fixed 338, softened 63, removed 70). `claims.py check morocco`: 0 problems.
  edition_lint 0/0/0.
- Two rounds per guide (claims against official pages with quotes; reader-voice rewrite and a second verdict pass),
  then a consistency sweep over all 21. Each guide's review.notes has a "Prechecked by Claude" line with its open items.
- Sweep decisions: CTM route pages give "from" fares only, never their journey times (CTM's Marrakech–Essaouira page
  says about 8 hours, so the guides give Visit Morocco's 2.5 h as the car time and say the coach takes longer);
  Ministry of Culture fees per its e-ticket pages (foreign adult / foreign child 7-13 / resident); MAD 2,000 dirham
  banknotes in and out (Office des Changes); foreign currency of MAD 100,000 or more declared on arrival if any of it
  leaves again, the form shown at departure (customs Q&A); mosque visits only where offered (Hassan II paid tours);
  TourRadar regular prices, not sale prices; Ramadan 2027 on or around 7 February (Canada); budgets owned by
  morocco-trip-cost; GOV.UK conditionals kept conditional.
- Sample: seed 6229 failed (37/40: currency declaration "on arrival and departure", two season lines whose evidence
  sat on another page, a single-month heat claim from a June–August average); each pattern fixed across the edition.
  New sample seed 6230: 39 agree, 1 miss (Essaouira coach time vs road time), fixed in essaouira.
- Open for the reviewer / Yuki: oncf.ma, oncf-voyages.ma and supratours.ma unreachable, so no train times or fares;
  Refuge Les Mouflons named in imlil; refuge 15 vs 10 km; CTM 286 vs 324 km on one route; trip-cost leaves named
  extras outside the total; Viator offers from search only; no region area map; merzouga-and-the-sahara-4/-6
  near-duplicate photos.

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 21 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). Morocco stays **hidden** (noindex, not in
  the sitemap); routes stay in `docs/morocco-routes.draft.json` until publish. Translations start from the commit
  that merges this review into `main`.
- Process (skill `menavela-review-english`): independent audit and sample; offer check; two photo checks; five blind
  editors writing a numbered contract per guide; fix packets (decisions D1-D10); a consistency sync; photo fixes (13
  replaced); fresh checklist checkers; a second and last fix round. `claims.py check morocco`: 0 problems.
- Key figures: trip-cost MAD 9,600 / 11,200 / 18,400 per person (19,200 / 22,400 / 36,800 for two) with meals on
  every day, road lunches, a SIM and a 10% buffer; the reader adds only the Casablanca airport-Rabat train
  (oncf-voyages.ma) and the Chefchaouen-Fes coach (ctm.ma) or car; 10 days MAD 22,400 for two; 7 days MAD 20,900 for
  two (TourRadar Marrakech-to-Fes listing USD 312); first-trip follows these. Marrakech airport taxi MAD 70 by day /
  100 at night, bus 19 MAD 30; Tangier-Chefchaouen coach about 2 h 30; DFDS ended Tarifa-Tanger Ville on 4 May 2025.
- ONCF: the booking site is written oncf-voyages.ma everywhere. ONCF's Al Atlas guide (p.9) resets the connection
  from this environment; the name rests on Dots' reading of that PDF and Le Matin's report of the ONCF communique.
  No train fare or timetable could be read (oncf.ma, oncf-voyages.ma, supratours.ma unreachable), so trains are a
  "check on oncf-voyages.ma" step (OPEN-OK). The Al Boraq extension to Marrakech is under construction.
- OPEN-OK: CTM routes without a route page (Fes-Chefchaouen, Marrakech-Ouarzazate, Merzouga: search ctm.ma),
  Supratours timetables, airport pickups (ask the riad), Volubilis and madrasa tickets (carry dirhams), Akchour and
  Volubilis taxis (agree the price including waiting), guide and mule rates in Imlil, Ait Ben Haddou and Ouarzazate
  fees and hours.
- Open polish items: best-time peak weeks; chefchaouen climb time, kasbah hours, a fifth dish, Akchour walk times;
  entry Tarifa fares, Melilla and Schengen-exit lines, arrival form; essaouira Skala fee, Mellah and Bayt Dakira,
  fish-grill prices, wind months; fes Casablanca/Marrakech train times, Volubilis hours, day-tour price, ground-cost
  model, synagogue and hammam, Qarawiyyin history, bissara/rfissa places; festivals Imilchil and Sefrou distances,
  expected 2027 dates; health shop commissions and guide badge; imlil quake effects, summit months, a trek offer;
  marrakech food day; merzouga dune size and Rissani market days; 10-days Ait Ben Haddou age (UNESCO 403); food
  pastilla, medfouna, tanjia places; ouarzazate ksar history, Tichka height, Telouet, southern dishes; rabat kasbah
  hours; solo hammam and calmer towns; trip-cost cheaper budget rooms; where-to-stay drop points and Essaouira/Ait
  Ben Haddou hotels. ctm.ma shows two Essaouira fares (MAD 225 header, "from 205" text) and two Tangier-Chefchaouen
  fares (55 / 50).
- For Yuki: Viator offers were confirmed by search snippets only; hotel rates are dated KAYAK snapshots.
- Scratch (not committed): `.work/review/morocco/`.

## Translation (Claude, 2026-11-28)

- Stage: **translated** in all 14 languages (de fr it es nl pt pl sv da no cs fi hu ro). 21 overlays per language
  plus country.json, stamped `translated` (translator "Claude") with `translation_check.py --stamp`. Started from
  the English on `main` 3dbc362 (the merge of the English review). No translation service was used.
- Bulk by stable IDs: `translation_batch.py` split each language into 3 chunks (A: chefchaouen, entry, festivals,
  health-and-safety, merzouga, money, trip-cost, 849 strings; B: country.json, fes, first-trip, imlil, marrakech,
  ouarzazate, transport, where-to-stay, 950; C: best-time, essaouira, 10-days, 7-days, morocco-food, rabat,
  solo-female, 977), one translator per chunk; then `translation_numbers.py` and `translation_check.py` per language.
- Morocco stays **hidden**; nothing was published and no status is above `translated`.

## Translation precheck (Claude, 2026-11-28)

- Stage: **translation-prechecked** (13 languages passed two residual samples; Romanian failed seed 303, got a second full review and passed seed 404). Skill
  `menavela-precheck-translation`: mechanical checks; local number formats; a full fidelity review of every string by
  3 fresh workers per language (groups A/B/C), none of whom translated it; cross-language checks of every pattern
  found (`.work/fid-patterns.md`, not committed), one sweep worker per language; residual samples of 150 long strings
  by workers that did not fix that language.
- Seeds used: **101** (after the full review) and **202** (after the sweeps). The reviewer draws with another seed.
- `translation_check.py morocco <lang>`: 0 errors in every language. Warnings left are known false positives
  ("IVA"/"VIH" read as Roman numerals; negation cues the checker does not know in cs, fi, hu, nl, da; years added
  for clarity).

| lang | full review fixes (real / booking) | sweep fixes (real / booking) | sample 101 | sample 202 |
|---|---|---|---|---|
| de | 26 / 0 | 18 / 5 | 1/150, 0 | 0/150, 0 |
| fr | 35 / 4 | 44 / 17 | 0/150, 0 | 2/150, 0 |
| it | 40 / 4 | 38 / 16 | 5/150, 1 | 2/150, 0 |
| es | 51 / 6 | 16 / 5 | 1/150, 0 | 1/150, 0 |
| nl | 63 / 4 | 41 / 13 | 2/150, 0 | 2/150, 0 |
| pt | 49 / 6 | 51 / 10 | 2/150, 0 | 1/150, 0 |
| pl | 45 / 6 | 17 / 5 | 3/150, 0 | 3/150, 0 |
| sv | 60 / 2 | 89 / 13 | 4/150, 0 | 4/150, 0 |
| da | 60 / 5 | 20 / 13 | 3/150, 0 | 2/150, 0 |
| no | 108 / 14 | 17 / 3 | 2/150, 0 | 5/150, 0 |
| cs | 84 / 16 | 20 / 6 | 4/150, 0 | 0/150, 0 |
| fi | 115 / 19 | 7 / 3 | 3/150, 0 | 1/150, 0 |
| hu | 191 / 11 (92 English source labels) | 55 / 6 | 1/150, 0 | 2/150, 0 |
| ro | 126 / 24 | 3 / 1 | 3/150, 0 | 202: 3/150 (10 counting the bare "medina" case slips, fixed in 62 strings); 303: 9/150, 0 bc, FAIL (grammar) -> second full review (3 fresh workers); 404: 5/150, 0 bc, PASS (at the limit; 3 borderline rows fixed but not counted). Second full review: 76 fixes (0 bc) |

- Patterns found in many languages (check these first in review): "leave" = leave Morocco (passport validity,
  MAD 100,000 declaration, VAT refund); UK Western Sahara advice "and south and east of it" = the whole territory;
  Germany "recommends trekking ... only in a group" is a condition; "medical evacuation" is not repatriation;
  "changeable up to 12 hours before departure" is a deadline; "starts at about X to Y" are starting prices; answers
  that begin "No, not for..." keep both negations; "its Errachidia-Midelt-Merzouga region" is Visit Morocco's;
  "X replace Y" word order (Supratours/trains, porters/mules); ride-hailing is not carpooling; "by road" is not
  "on the way"; "the stop the operator sets" is a night stop, not a bus stop; open-jaw, twin, sit-down meals and
  agency names left in English; "off <street>" is a side lane; prunes are dried; tfaya is one topping.
- House forms decided per language (airport names, Fès/Fez, kasba, souk, tajine) are applied across all 21 guides.
  Style points left for the reviewer: cs "tajine"/"tažín", sv and no "suk"/"souk", sv "myntate"/"mynta-te",
  pl "z lat 1960–1969" for "1960s".
- English issues found while translating, for the English owner: money-morocco sections[7].p0 "original, two
  copies" (the source may say three); solo-female-travel-morocco sections[0].p0 "interested and insistent" reads as
  "curious" in English (meant: self-interested, from the French "intéressée"); all translations use the
  self-interested sense.

### After the precheck (Claude, 2026-11-28)
- English fix b2a2cc3 (verification thread) cherry-picked: money-morocco sections[7].p0 ("original slip and two copies
  of it") and solo-female-travel-morocco sections[0].p0 ("insistent, sometimes with an eye on your money") updated in
  all 14 overlays. The France Diplomatie source summary already meant the same in every language and was left.
- Cross-language check of patterns from the Romanian second review: "most of the day is spent driving" on a day trip
  (ouarzazate answer, faqs[0].a) said the reader drives in es sv nl da no fi pt hu; 14 strings fixed. "Driving
  yourself", "self-driver" and the hammam participles were correct in every language.
- Final: translation_check 0 errors in all 14 languages; edition_lint 0/0/0; build and validate pass (0 indexable).


## Translation review (Claude, 2026-11-28)

- Stage: **translation-reviewed** (skill `menavela-review-translation`, step 0b). Reviewer: a separate Claude thread that
  neither translated nor prechecked. All overlays marked `reviewed`; the country stays **hidden**, site noindex.
- Mechanical: `translation_check.py morocco` 0 errors in every language (before and after the fixes); generate + validate pass
  (1981 pages, 0 indexable); unit tests 320 OK.
- Residual sample: 150 long strings per language with new seeds (31128401-31128414, de..ro in site order), by fresh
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
| de | 31128401 | 0 / 0 | PASS | 15 |
| fr | 31128402 | 1 / 0 | PASS | 9 |
| it | 31128403 | 0 / 0 | PASS | 26 |
| es | 31128404 | 1 / 0 | PASS | 7 |
| sv | 31128405 | 0 / 0 | PASS | 8 |
| nl | 31128406 | 1 / 1 | PASS | 6 |
| da | 31128407 | 2 / 0 | PASS | 20 |
| no | 31128408 | 0 / 0 | PASS | 10 |
| fi | 31128409 | 0 / 0 | PASS | 12 |
| pl | 31128410 | 1 / 0 | PASS | 7 |
| pt | 31128411 | 4 / 0 | PASS | 26 |
| cs | 31128412 | 0 / 0 | PASS | 7 |
| hu | 31128413 | 0 / 0 | PASS | 8 |
| ro | 31128414 | 1 / 1 | PASS | 7 |

## Cross-country and theme guides (English drafted) (2026-11-28)

Three new English guides, `review.status: "drafted"`, registry rows `drafted`, not translated, not published.
They need the English precheck and the independent review before translation.

| Slug | Kind | What it is |
|---|---|---|
| `morocco-14-days` | itineraries | 13 nights: Rabat 1, Chefchaouen 2, Fes 3 (Volubilis and Meknes day), desert tour 2, Marrakech 2, Essaouira 2, Marrakech 1. Extends `morocco-10-days`; route map `routemaps/morocco-14-days.json`. |
| `day-trips-from-marrakech` | planning | Imlil, Ourika and Oukaïmeden, Agafay and Lalla Takerkoust, Essaouira, Ouzoud; Ait Ben Haddou as an overnight; Merzouga is not a day trip. |
| `riad-stays-morocco` | planning (stay type) | Riad, dar and hotel; access, stairs, heating; tourist tax and licensing; by city; booking order. |

Gate (2026-11-28): `article_check.py` for each slug reports only "published without review.factCheckedOn"
(expected for a draft); `edition_lint.py morocco`: 24 articles, 0 errors, 0 warnings, 0 info; generate + validate
pass (1981 pages, 0 indexable; drafts are skipped by the build). Photos: 6 + 5 + 4 approved from Wikimedia Commons,
each Commons page checked for NoFoP templates (none), every converted file opened.

**Not done: the blind editorial score.** The writer's session had no tool to start a fresh worker, so no guide has
been scored against `menavela-review-english/briefs/editor.md`. The writer reread each guide against that rubric and
trimmed repeated "ask" advice in the riad guide; that is not a substitute. Score before the review accepts them.

Open items for the checker (details in each guide's `review.notes`):

- `morocco-14-days`: days 1–5, the desert crossing, the Marrakech day and the departure day reuse the ten-day guide's
  reviewed text with day numbers moved; new text is day 6, days 11–13, the swaps and the budget. Budget about
  MAD 30,400 for two leaves out Essaouira meals (no dated Essaouira menu read), the airport train and the
  Chefchaouen–Fes leg, and says so. TourRadar t/284661 "From $53 per person" was read while a Black Friday banner
  showed: check it is the regular price. Les Matins Bleus (Essaouira) has no own site found; its facts are KAYAK only.
  56 sources. Route-map coordinates for Essaouira, Volubilis and Meknes are approximate.
- `day-trips-from-marrakech`: "up to three hours each way" to Ouzoud is the writer's sum of two official figures
  (Marrakech–Azilal, Azilal–Ouzoud), probably too long; no direct official figure was found. No coach journey time for
  Essaouira (CTM's page still says 8 hours). Setti Fatma left out (no official page read). The Ourika, Agafay and
  Ouzoud Viator products come from search results only. A few general statements are unsourced and listed in the notes.
- `riad-stays-morocco`: no official tourist-tax tariff could be read; the guide gives what three riads publish
  (Riad Laaroussa MAD 30; Riad O 11 + 15; Riad EspritBleu 10 + 15). Riad O's page also gives EUR 3.60, which does not
  match its dirham figures. Riad/dar definitions rest on Le Jardin Secret's article. Licensing rests on three MAP
  dispatches on maroc.ma; no public classification register was found. No offers.

Blocked or unreachable pages, none worked around: alsa.ma (Incapsula), supratours.ma and oncf-voyages.ma (no
connection), adala.justice.gov.ma (connection reset; laws 47-06 and 80-14), visitmarrakech.com listings (empty on
retry, rate limit; Oukaïmeden listing has garbled numbers), riadkniza.com home page (no text). viator.com was not opened.
