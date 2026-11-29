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
  TourRadar regular prices, not sale prices; Ramadan 2027 on or around 7 February (Canada; replaced on 2026-11-29 by 8 February, see Corrections); budgets owned by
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

## Cross-country and theme guides (English reviewed) (2026-11-28)

Independent verification of the three guides above by a checker that did not write them (skills
`menavela-precheck-english` and `menavela-review-english`, applied to these guides only). All three are now
`review.status: "published"` with `factCheckedOn`, `photosApprovedOn` and `offersCheckedOn` 2026-11-28 and registry
status `published`. The country stays **hidden**; nothing is translated or public.

| Slug | Verdict | Editor score | Claims (ok / general) | Main fixes |
|---|---|---|---|---|
| `morocco-14-days` | pass | 8.5 | 122 (63 / 59) | TourRadar price for the Volubilis day removed; Les Matins Bleus replaced by Riad Baladin (own site: address, ten rooms, doubles from EUR 78); budget recalculated to about MAD 30,000 for two; coach "slower than a car" dropped; advisory paragraph rewritten from today's pages; route-map coordinates from OpenStreetMap |
| `day-trips-from-marrakech` | pass | 8.5 | 58 (47 / 11) | Ouzoud "up to three hours" removed (two official figures and a reader step instead); Merzouga "565 km" dropped, nine hours attributed to the camp that states it; eleven unsourced statements removed; three Viator offers removed; Lalla Takerkoust described from Visit Marrakech; paragraph of published prices added |
| `riad-stays-morocco` | pass | 8.5 | 58 (31 / 27) | riad/dar difference attributed to Le Jardin Secret in its own wording; tourist tax stated as what three riads publish, with a reader step; licensing reduced to what the ministry announced ("800 criteria" dropped: the May 2026 dispatch says 235 to 387); six unsourced details removed; seven "ask" sentences reworded |

- Claims: 238 in the ledger for the three guides (`docs/precheck/morocco/english-claims.json`), ok 141, general 97,
  unverifiable 0. 46 of them are sentences identical to ones verified the same day in the reviewed guides and carry
  that evidence; the rest were read against the cited page on 2026-11-28 and each quote was matched by script against
  the saved page text. Changes to the writer's text, counted by sentence: about 9 wrong or unsupported facts fixed, about 16
  softened to what the page states, about 20 removed.
- Editor score: given by the checker against `briefs/editor.md` after a must-cover list. No fresh worker was
  available, so it is not a blind score by a third reader.
- Advisories read 2026-11-28: UK (advises against parts of Western Sahara only), Canada (all travel within 20 km of
  the Algerian border; Western Sahara), Germany (Western Sahara and the immediate Algerian border region), France
  (extra vigilance on the southern Algerian border and in Western Sahara). No route or offer enters these areas.
- Route map `morocco-14-days`: rendered and viewed (English; other languages have no page yet). Night 8 is drawn at
  the Dades gorges, as in the ten-day map, while the text says "the stop the operator sets".
- Photos: 15, each opened; no reuse inside the country. Commons pages of 10 were re-checked for warning templates
  (none); the API rate limit stopped the other 5 (`morocco-14-days-6`, `riad-stays-morocco-1` to `-4`), which rest
  on the writer's check.
- Gate: `article_check.py` OK for the three; `edition_lint.py morocco` 0 errors, 0 warnings; `claims.py check` 0
  problems; generate + validate pass (1984 pages, 0 indexable); unit tests 320 OK.

Open items for a reader or Yuki:

- `morocco-14-days`: the budget leaves out four costs and says so (the car or tour for the Volubilis day, meals in
  Essaouira, the airport train, the Chefchaouen–Fes leg). The desert tour's USD 274 is TourRadar's regular listed
  price, the figure the reviewed ten-day, trip-cost and Merzouga guides use; the page showed USD 243 as a sale price
  on 2026-11-28. Riad Baladin's rate page does not say whether tax and breakfast are included.
- `day-trips-from-marrakech`: Setti Fatma is not covered and Ouzoud is thinly described (no official page). No
  official Marrakech–Ouzoud road time exists. Viator products for Ourika (167736P9), Agafay (447139P1) and Ouzoud
  (18829P9) need a human to open viator.com before they can come back.
- `riad-stays-morocco`: no official tourist-tax tariff and no public register of classified riads could be read.
- Reviewed guides, not changed here: `essaouira` still says "the coach is slower than a car" (unsourced; CTM's page
  gives 8 hours); `merzouga-and-the-sahara` quotes the camp's "565 km" from its home page, where this session could
  read only "about 9 hours" on the camp's getting-there page.
- Hard sentences for the translators: "CTM coaches cost from MAD 205 one way" (a starting price); "each way" /
  "one way" for the Imlil car (EUR 90 per car, not per person); "Establishments were given 24 months to comply";
  "a dar does not necessarily have the garden" (not "has no garden"); the tax table's "per guest, per night".

## Cross-country and theme guides (translation prechecked) — de nl sv da no fi pl

Guides: morocco-14-days, day-trips-from-marrakech, riad-stays-morocco. Checker did not translate them. Date 2026-11-28.
- Mechanical: translation_check 0 errors (14 languages); translation_numbers 0 changes; translation_qa short/register/dup nothing for these slugs in the 7 languages.
- Full fidelity read of every new string against the English in 7 languages; reused strings checked for fit only.
- Fixes: 12 strings in 6 files (no 5, sv 2, pl 2, nl 1, de 2, da 0, fi 0).
- Error patterns: (1) floor numbering: Norwegian "første etasje" used for ground floor in a section title, Swedish "första våningen" ambiguous, now "bakkeplan" / "en trappa upp"; (2) a quoted English term left untranslated in Norwegian ("mystery visits", 4 strings); (3) Polish region names in `province` exonymised differently from the reviewed overlays (Fez-Meknes, Rabat-Salé-Kénitra); (4) German "Kaiserstadt" and "Königsstadt" mixed inside one guide; (5) one Dutch typo.
- Hard sentences correct in all 7: MAD 205 one way / MAD 410 day return; EUR 90 per car one way, EUR 180 return; "given 24 months to comply"; "a dar does not necessarily have the garden"; tourist tax per guest per night; London return fares per person; advisory strengths; 14 days = 13 nights.
- Residual sample seeds (new, restricted to the 3 slugs, 138 long strings each = all of them): de 51128501, nl 51128502, sv 51128503, da 51128504, no 51128505, fi 51128506, pl 51128507. Second read of the first 15 rows per language after fixes: 105 rows, 0 errors, 0 booking-critical. Not independent: same checker as the full read.
- English: riad-stays-morocco sections[0].paragraphs[2] "thirteen" -> "thirteen rooms" (same day, overlays stay current); claims ledger verdict carried over for the reworded claim.
- For the reviewer: route map stop "Dades gorges" has no localised names and is not named in the text; pl map name "Meknes" vs text "Mekines", "Volubilis" vs "Wolubilis"; German Kaiserstadt (reviewed fes.json) vs Königsstädte edition-wide.
- Gate: generate + validate OK; 14-day route map viewed in de and pl (night labels correct).

### Cross-country and theme guides (translation prechecked) — fr it es pt ro cs hu

- Guides: `morocco-14-days`, `day-trips-from-marrakech`, `riad-stays-morocco`. Checker did not translate. Status stays `translated`.
- Mechanical: `translation_check.py morocco <lang>` 0 errors in fr it es pt ro cs hu; remaining warnings (negation cues,
  pt "de 5 em 5") checked as false positives. `translation_numbers.py`: 0 changes. `translation_qa.py` short / dup: nothing
  in the new guides. Descriptions <= 170 characters with night counts kept.
- Full fidelity read of every new string against the English in the seven languages. Hard sentences correct in all seven:
  "from MAD 205 one way", EUR 90 per car one way / EUR 180 return, "given 24 months to comply", "a dar does not
  necessarily have the garden", "per guest, per night".
- Strings changed: fr 0, pt 0, it 2, es 1, cs 1, hu 4, ro 30 (38 in all). No booking-critical error.
- Error patterns: ro "tur" used for multi-day and desert tours where the reviewed overlays say "circuit" (28 strings;
  day and city tours stay "tur" / "excursie"); ro "Skala Orașului" for Skala de la Ville (2); hu tourism promotion tax
  written as "turizmusfejlesztési adó" (development), now "turisztikai promóciós adó" (4); it "dal 7 all'9" (2);
  cs Todra "a day trip 2 hours long" instead of "2 hours from" (1); es "El Hedim" vs the source's "El Hedime" (1).
- es register: tú throughout, as in the reviewed es overlays; no usted forms found.
- Residual sample: the three guides have 138 long strings per language, so `translation_sample.py ... 150 SEED --skip
  <all other guides>` returns the whole population. Seeds 61128801 (fr), 61128802 (it), 61128803 (es), 61128804 (pt),
  61128805 (ro), 61128806 (cs), 61128807 (hu). First 40 rows of each packet re-read after the fixes (280 rows):
  0 real errors, 0 booking-critical in every language. Same reader as the full read, so the reviewer should draw with
  other seeds.
- Left for the reviewer: "licensing" is fr "classement / classés" but licence / authorisation in the other six;
  "mystery visits" renderings (cs keeps the English; es and ro are literal); pt name of the national tourist office.
- English notes (not edited): Todra "a day trip of about 2 hours from Errachidia-Merzouga" is ambiguous (distance or
  duration); the source list in day-trips sections[0].p1 reads as four sources; El Hedim / El Hedime / El-Hdim,
  el-Fna / el-Fnaa and zellij / zellige vary between body and sources.
- Not run by this checker: generate + validate and the route-map check (done by the checker of de nl sv da no fi pl).
## Founder travel notes (2026-11-28)

7 guides carry a first-hand note by Yuki Ikemori (`experience`), taken from Yuki's own trip diary (WordPress
export supplied by Yuki) and Yuki's own photos (`<slug>-note.webp`). Nothing in a note is invented; where the diary
was thin the note is short. Old prices are left out unless the price is the point of the story. Notes are dated by
`visited` and describe that visit, not today's rules.
Translated into the 14 languages by one set of workers and checked sentence by sentence by workers that did not
translate them (fixes applied; `translation_check.py` shows no error for `experience`). Overlay statuses and
`sourceModifiedAt` were not changed.

## Corrections 2026-11-29

English fixes from the region-data checks (plan `.work/region/guide-fixes-plan.md`), applied by Claude on the branch `local-guide-fixes`. Guides changed (6): `best-time-morocco`, `entry-morocco`, `essaouira`, `festivals-and-events-morocco`, `first-trip-morocco`, `morocco-trip-cost`. Each has `modifiedAt` 2026-11-29 and a `review.notes` line; the claims ledger was re-extracted and `claims.py check morocco` passes.

- **Ramadan 2027.** Every guide now says "expected to begin on or around 8 February 2027" (coordinator's decision, 2026-11-29), in step with the site calendar (Diyanet calculation, 1 Ramadan 1448 = 8 February 2027). This replaces the edition decision of 2026-11-28 for 7 February; Canada's page still says "on or around February 7", and the source notes that quote it are unchanged. Guides: `best-time-morocco`, `entry-morocco`, `festivals-and-events-morocco`, `first-trip-morocco`.
- The Diyanet source entry of the festivals guide was copied into `entry-morocco`, `first-trip-morocco`, which had Canada as their only source for the date.
- `festivals-and-events-morocco`: the rose festival "fits a visit to Ouarzazate in May" (was "a desert crossing"; the desert season ends in April). `essaouira`: the unsourced "coach is slower than a car" cut.
- `morocco-trip-cost`: `costSummary` added (10 days, MAD 11,200 mid-range, Bank Al-Maghrib EUR 1 = MAD 10.9949). No text changed.
- **Translations (2026-11-29).** The changed strings were carried into the 14 overlays of these guides (de fr it es sv nl da no fi pl pt cs hu ro) by one agent per language and checked against the English by a different agent per language, which then marked them `reviewed`; `translation_check.py morocco` shows 0 ERROR and every overlay of the country is `reviewed`. Strings the checkers fixed: pl `essaouira` grammar.
- Tool problem found in this round: `translation_batch.py apply` rebuilt each overlay without its top-level `experience` block (Yuki's travel note), so the translated note was lost in six overlays per language; they were restored from HEAD. Fixed in `tools/content_paths.py` (`scalar_entries` and `translated_skeleton` now carry `experience.text` and `experience.alt`; test `tools/test_experience_translation.py`); `claims.py` skips the note. `apply` still leaves out `review` on purpose, so run `--stamp` and, after the independent check, `--mark reviewed`.
- `morocco-10-days`: the Koutoubia is an Almohad mosque, not one "built under the Almoravids" (day 9). Corrected in English and in the 14 overlays (the dynasty word only); `modifiedAt` and `sourceModifiedAt` 2026-11-29, overlays stay `reviewed`. The two Visit Morocco source notes carried the same error because the pages do ("built under Almoravid dynasty's reign", "construction began during the Almoravid reign"): the Medinas note now names the mosque without a dynasty, and the Dynastic history note now gives what that page says of the Almohads ("the redesign of the Koutoubia mosque"). These two notes were reworded in the 14 overlays by the agent that made the fix and were not checked by a second agent. Claims ledger: the sentence and its id were updated by hand (`claims.py check morocco` passes). No guide page states that the Almohads built the mosque; the date rests on general knowledge, as the review note on sight descriptions already says.
- Route maps `morocco-10-days` and `morocco-7-days`: the unnamed-in-the-text night stop was labelled "Dades gorges" in every language, while both guides say the operator sets that night's stop. It is now "Night on the road" with `names` in 14 languages taken from each overlay's `duration` wording; the marker's position is unchanged.
- pl: "Mekines" (43 places in nine overlays, all case forms) corrected to the standard Polish "Meknes"; the province field already had "Fez-Meknes". No English changed, overlays stay `reviewed`.

## Northern Morocco in 7 days (English drafted) (2026-11-28)

- Branch `x-morocco-north` from `main` 2a59309b. One new guide, `northern-morocco-7-days` (kind itineraries,
  region ""), `review.status: drafted`, registry row `drafted`. Not translated, not public, not indexable (drafts
  are not built).
- Route: Tangier 1 night, Chefchaouen 2, Fes 2, Rabat 1 (7 days / 6 nights). Day 2 CTM coach Tangier–Chefchaouen;
  day 4 Chefchaouen–Fes by coach (search ctm.ma) or car; day 6 Volubilis and Meknes between Fes and Rabat, with a
  driver for the day or train + grand taxi; day 7 Rabat morning, then RBA, the train to Casablanca or Al Boraq to
  Tangier. Hotels: Dar Rif (Tangier, new), Dar Chefchaouen, Riad Laaroussa, Riad Dar Soufa.
- Files: the guide, `routemaps/northern-morocco-7-days.json`, 5 photos (10 webp files) and their ledger rows, the
  registry row. `related` now lists the guide in `chefchaouen`, `fes` and `rabat` (English, third position so the
  card shows). Overlays carry no `related` (it is read from the English), so no overlay change is needed.
- Gate: `article_check.py` reports only "published without review.factCheckedOn" (expected for a draft);
  `edition_lint.py morocco` 25 articles, 0 errors, 0 warnings, 0 info; generate + validate pass (2161 pages,
  0 indexable); unit tests 337 OK. `claims.py check morocco` reports 98 sentences not in the ledger: the new
  guide's, for the precheck to extract.

Open points for the verifier (details in the guide's `review.notes`):

- **Blind editor score not run** (no tool to start a fresh worker); self-read about 8.
- Budget covers rooms, the Tangier coach and five tickets only (about MAD 6,100 for two); meals are left out
  because no dated Tangier, Chefchaouen or Fes menu was read. Add local meal prices if one can be found.
- No official figure for: TNG airport to the city, the Chefchaouen–Fes coach (no CTM route page), Fes–Meknes and
  Meknes–Rabat trains (oncf-voyages.ma unreachable), the Meknes–Rabat road time, a day driver or the Volubilis
  taxi, Volubilis hours, the Chellah fee. Each is a reader step in the text.
- Tangier facts are new (Visit Morocco Tangier pages, FNM Kasbah Museum: open 10:00–18:00, closed Tuesday, over-18
  MAD 30); Dar Rif rests on KAYAK only (USD 58 "Deals from" for 1–2 December). The rest reuses reviewed facts and
  sources; the notes list which were not re-read.
- Several descriptions reuse the chefchaouen and fes guides' general wording without a cited page (Spanish
  Mosque walk, goat's cheese, madrasa details, tannery terraces, tickets at the door).
- Advisories (UK, Canada, Germany, France, read 2026-11-28): none advises against the route; none has advice for
  Ceuta, Melilla or the northern borders. France's Rif caution and Germany's "not alone in the Rif" are stated once
  (section 0) and in one FAQ; Akchour is only an option with a local driver or guide, by day.
- Offers: two reused reviewed Viator offers (Fes medina walk, Rabat walk). Tangier–Chefchaouen and Fes–Rabat
  via Volubilis transfers exist on resellers but no viator.com product page was confirmed.
- Route map viewed in English only; day 6 drawn as road; Tangier point from OSM (Grand Socco).
- Hard sentences for translators: "from MAD 50" (a starting fare); "adults over 18 pay MAD 30"; "the six nights'
  rooms ... come to about MAD 6,100" (for two, a partial total); "never alone, and be back before dark".

## Northern Morocco in 7 days (English verified and reviewed) (2026-11-28)

- Verifier: Claude (Opus), not the writer. Branch `x-morocco-north` after merging `main` (this log restored from
  `main`, the writer's section appended). Precheck and review steps run for `northern-morocco-7-days` only.
- **Blind editor read** (`briefs/editor.md`, done by the verifier itself: no separate worker was available, so
  the read is not fully blind to the writer's notes): **7.5/10** before fixes. Contract: CTM facts and a
  morning-coach clash with the Cape Spartel morning; coach search in the wrong direction; unsourced descriptions;
  food box with an unsourced item; partial budget; no Fes–Rabat road time. One fix round; closed by checklist
  (every item fixed or listed below), about **8.5**.
- **Claims**: 95 claims (ok 48, unverifiable 1, general 46: day lines, headings, meal plans, advice);
  `claims.py check morocco` 0 problems. Unverifiable: Fes–Meknes / Meknes–Rabat trains (oncf.ma and
  oncf-voyages.ma unreachable, not bypassed).
- **Wrong facts fixed**: CTM Tangier–Chefchaouen from MAD 50 -> **MAD 55** (route summary box; the body text of the
  same page says 50 and gives 2 departures 12:15–15:15 against the box's 08:15–20:15 and "+4 départs", so the
  guide now quotes no count or time); "four coaches a day" cut; Dar Jamai "adults" -> "adults over 18"; coach
  search "Fes to Chefchaouen" -> "Chefchaouen to Fes". Budget still about MAD 6,100 for two (coach 2 × 55).
- **Added**: Fes–Rabat 207 km, about 2 h 16 by road (Visit Morocco Fez page, the rabat guide's figures);
  France's note that the east–west Tetouan–Chefchaouen road flows easily; Dar El Kebira (Rabat) full dinner
  MAD 300 beside the total and in the food box (replaces Dinarjat, no price).
- **Advisories** restated exactly: France, particular caution in the Rif (hashish production and trafficking),
  no secondary roads at night, no stops by day; Germany, do not travel the Rif mountains alone. Stated in section
  0 and one FAQ; Akchour only with a local driver or guide, by day.
- **Cut for lack of an official page**: Bou Inania materials, Attarine finish, tannery vats and leather-shop
  terraces, al-Qarawiyyin courtyard view, "no cars" in Fes el-Bali, Fes el-Jdid palace gates, Volubilis basilica
  and plateau, madrasa tickets "sold at the door", Rif goat's cheese (food box now 4 dishes), sea bream tagine
  for Tangier. Kept as route advice without a page (as in the reviewed chefchaouen guide): the Ras el Ma walk to
  the Spanish Mosque at sunset.
- **Budget**: meals stay out of the total. No Tangier, Chefchaouen or Fes restaurant on the route publishes menu
  prices, and the edition's daily food figure comes from Marrakech menus (not usable here under the local-price
  rule). Still no official figure for TNG to the city, Volubilis hours, the Chellah fee, a day driver.
- **Offers** (search only): 32300P2 and d26851-12179P17 confirmed by code and title; no viator.com product for
  Tangier–Chefchaouen or Fes–Rabat via Volubilis. **Photos**: 5 opened; Commons licences, SHA-1, categories
  checked, no FoP template; no reuse in any of the 7 `photos.json` ledgers.
- Marked `review.status: published` with `factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` 2026-11-28
  (the shape of the reviewed itineraries); registry row `published`. The country stays hidden.
- Open for Yuki / the translator: the guide's Fes days are now plainer than the fes guide (descriptions cut);
  hard sentences: "from MAD 55" (a starting fare); "adults over 18 pay MAD 30"; "come to about MAD 6,100" (for
  two, rooms, one coach and tickets only); "never alone, and be back before dark".

## Translation precheck of the batch-2 guides, round 2 (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc2-c 396aac84): precheck of northern-morocco-7-days, pt cs hu ro: every string read (194 paths/lang). Fixes: hu 1 (sources[0].supports apposition); 0 booking-critical. Advisory strengths (Canada 20 km "all travel", France Rif caution, Germany "alone") checked. Sample seed 1128240 (39 long strings): 0/39 each.
- nl da no fi pl (precheck, x-pc2-b 2104fce5): precheck of northern-morocco-7-days, nl da no fi pl: full read plus complete long-string sample (seed 4817, 39/lang). 6 fixes (da 2, fi 2, pl 2), none booking-critical: calques, fi "slowly" in food[3], pl RBA sentence, pl ONMT label. Hard sentences correct.
- de fr it es sv (precheck, x-pc2-a 93a9e1a3): precheck of northern-morocco-7-days, de fr it es sv: full read, samples 20 rows/lang (seeds 91128211–91128215). 2 fixes (sv grammar). it sources[3] keeps "12 a 18:" ("da 12 a 18:" breaks the currency check).

## Merzouga decision: Merzouga stays, with a clear border warning (Yuki, 2026-11-28)

Branch `x-merzouga` (from main 3d5fbd35). Merzouga and Erg Chebbi stay in the Morocco routes and guides; the
English now says plainly that Merzouga village and the Erg Chebbi camps lie inside the 20 km band along the Algerian
border where Canada advises against all travel (travel.gc.ca, last updated 26 May 2026), gives Germany's wording
(Erg Chebbi tours with a local operator, preferably in a group; do not leave the main roads towards Algeria), says
other governments differ and sends the reader to their own government's advice and their travel insurance. The
distances (village about 17 km, high dunes about 12-15 km) are our own measurement on Natural Earth 1:10m, given
as "in a straight line on a map"; the method is in the review notes of merzouga-and-the-sahara and
health-and-safety-morocco. Changed: merzouga-and-the-sahara (answer, border paragraph sections[2].paragraphs[3], FAQ
"Is it safe to go near the Algerian border?"), health-and-safety-morocco (intro, answer, sections[0].paragraphs[2],
faqs[1].a: the "far from the usual route" contradiction removed), morocco-14-days (sections[6].paragraphs[3]: the
"does not go to the Algerian border" contradiction removed), and one warning sentence in morocco-7-days,
morocco-10-days, first-trip-morocco, best-time-morocco, where-to-stay-morocco, morocco-trip-cost and
solo-female-travel-morocco. Passing mentions left as they were (transport, day-trips-from-marrakech, riad-stays, fes,
ouarzazate, festivals, marrakech). Sources: the existing Canada and German entries reused (added to the guides that
lacked them; best-time sources[15] supports now names the 20 km line). Claims ledger updated (old sentences
`fixed`, new ones `ok` with the travel.gc.ca / auswaertiges-amt.de quotes); `claims.py check morocco`: 0 problems.
Overlays refreshed in all 14 languages by stable IDs (translation_batch, written directly, wording matched to each
language's health-and-safety overlay); statuses left as they were, so the changed strings in `reviewed` overlays
have not had a translation review yet: the next translation review should read them (the IDs are the English paths
above, plus the new sources[].label/supports).

**Precheck of the Merzouga change (independent checker, branch `x-merzouga`, on edc4d58a).** English: travel.gc.ca
Morocco (last updated 26 May 2026: "Avoid all travel to the area within 20 km of the border with Algeria") and the
Auswärtiges Amt Morocco page (read 2026-11-29: "Von Reisen in die unmittelbare Grenzregion mit Algerien wird dringend
abgeraten", Erg Chebbi tours "mit einem ortskundigen Reiseveranstalter und vorzugsweise als Gruppe", "Von einem
Verlassen der Hauptstraßen in Richtung Algerien wird jedoch dringend abgeraten") opened; every changed sentence and
sources[].supports matches them, neither stronger nor weaker. The figures re-checked roughly on the
simplified `site/geo/land.json` outline (Natural Earth 1:10m): about 17.6 km from the village and 15-17 km at the
dune points tried, all inside 20 km, so "inside the band" holds. No
contradiction left (grep Merzouga, Erg Chebbi, Algeria, "far from", "advice map", "does not go"); no English change.
`claims.py check morocco`: 0 problems. Translations: every changed string read against the English in all 14
languages. Fixes: sv, nl, no, pl "other governments differ" had become "draw their borders differently" (sv "drar
sina gränser annorlunda", nl "trekken hun grenzen anders", no "trekker sine egne grenser", pl "wyznaczają własne
granice"), ambiguous next to the Algerian border: now "give other advice" (19 strings each, plus first-trip
sections[10].paragraphs[0] "each government's lines"); hu "máshol húzzák meg a határt" ("draw the border elsewhere")
-> "mást tanácsolnak" (22 strings), hu health-and-safety faqs[1].a "Kanada algériai határ menti sávja" reworded,
hu merzouga-and-the-sahara faqs[4].a and sections[2].paragraphs[3] subject "Németország" added; nl and fi the same
two strings: the pronoun after "Volgens Duitsland" / "Saksan mukaan" replaced by "Duitsland" / "Saksa". Advisory
strength matches each language's health-and-safety overlay. translation_numbers: 0 patches;
translation_check morocco: 0 ERROR in all 14 languages. **Statuses:** every overlay changed by edc4d58a that was
`reviewed` is back to `translated` (review block reduced to status, translatedAt, translator): best-time-morocco,
first-trip-morocco, health-and-safety-morocco, merzouga-and-the-sahara, morocco-7-days, morocco-10-days,
morocco-trip-cost, solo-female-travel-morocco and where-to-stay-morocco, in all 14 languages (126 overlays;
morocco-14-days was already `translated`). The translation review must re-read these strings before they are marked
reviewed again.

## Area and region maps (Codex, 2026-11-29)

### City area maps (2026-11-29)

`validate.py` refuses area maps for unpublished guides. While `morocco` is hidden these files wait here.
At publication (skill `menavela-publish`), move `docs/research/morocco-staged/areamaps/*.json` into `content/morocco/areamaps/`.

- [`marrakech`](../research/area-maps/marrakech.json), with OSM background `site/geo/cities/marrakech.json`. Jemaa el-Fnaa/Kasbah, Mouassine/Ben Youssef and Gueliz/Hivernage. The Jemaa el-Fnaa marker uses the OSM square rather than a namesake bus stop.
- [`fes`](../research/area-maps/fes.json), with OSM background `site/geo/cities/fes.json`. Fes el-Bali, Fes el-Jdid and Ville Nouvelle. The railway marker uses the Fès-Ville station in Ville Nouvelle rather than Fès-Médina.

Re-check `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py morocco <slug> en de fi --mobile --out /absolute/path/to/preview`.

### Region maps (2026-11-29)

- `first-trip-morocco`: built and staged in `docs/research/morocco-staged/areamaps/`; spec `docs/research/area-maps/regions-morocco.json`.
- `best-time-morocco`: built and staged in `docs/research/morocco-staged/areamaps/`; spec `docs/research/area-maps/regions-morocco.json`.
- `where-to-stay-morocco`: built and staged in `docs/research/morocco-staged/areamaps/`; spec `docs/research/area-maps/regions-morocco.json`.

### Translation review of the batch-2 guides (2026-11-29)

2026-11-29 translation review (x-rv-morocco-a, a4da177f), de fr it es sv nl da: residual samples of 150 rows each with seeds 61129101 (de), 61129102 (fr), 61129103 (it), 61129104 (es), 61129105 (sv), 61129106 (nl) and 61129107 (da) gave real errors of 2/0/2/2/1/1/5. Booking-critical: it 1 ("tasse comprese" for KAYAK's "with fees"); es "con tasas" counted as an error, not booking-critical ("tasas" is also the normal Spanish word for fees; the coordinator agreed). A second da look (seed 61129117, 30 rows) found 0. All pass. Fixes: advisory "lines" wording (de, nl), the "by name" calque in riad-stays (de, sv, nl, da), it "prelievo", da omissions and calques, and "taxes included" for "with fees" in it and es. The 13 translated overlays per language are now marked reviewed; the reviewed overlays were not touched. translation_check gives 0 ERROR, translation_numbers 0 changes, and validate passes with 0 indexable. Open style points: fr/es/it "draw their own lines" wording, and the sv mix of "MAD 30" and "30 MAD".

Translation review (no fi pl pt cs hu ro), Claude, 2026-11-29, branch x-rv-morocco-b (78824dc8). Scope: the 13 overlays per language still `translated` (best-time, day-trips-from-marrakech, first-trip, health-and-safety, merzouga-and-the-sahara, morocco-7/10/14-days, morocco-trip-cost, northern-morocco-7-days, riad-stays, solo-female-travel, where-to-stay); reviewed overlays untouched. Reviewer did not translate or precheck. Mechanical: translation_check 0 ERROR, translation_numbers 0 changes, qa register/lang candidates false positives. Residual samples (150 long strings from the 13 guides, workers who fixed nothing in that language): no 2911291 4/150 0 bc; fi 2911292 1/150 0; pl 2911293 0/150 0; pt 2911294 4/150 1 bc (KAYAK "with fees" as "taxes and fees", fixed in both trip-cost strings, ro 10-days "taxe și comisioane" fixed too); cs 2911295 3/150 0; hu 2911296 0/150 0; ro 2911297 4/150 0. All PASS. Every advisory/border string refreshed by the Merzouga change was re-read in the seven languages (92–99 per language). 66 strings fixed in all. Patterns: "other governments differ" as "draw their own borders/zones" in cs, pt, ro (fixed everywhere); ro extra "tot" on the UK Western Sahara sentence; no "på det sterkeste" made stronger than the source; hu "egyedül" for "on your own"; hu "panorámaterasszal". pl "wszelkie" and no "alle" all match "all/any". 91 overlays marked reviewed per file; build and validate pass, 0 indexable. Open: three ro fixes in reviewed overlays (entry-morocco s7p0 "tot"; transport-morocco s4p3 and sources[13].supports "limita de viteză"), not applied (out of scope).

## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 3 strings (ro 3): ro entry-morocco s7p0 ("în teritoriul de la sud și de la est de aceasta", without the added "tot") and transport-morocco s4p3 + sources[13] ("depășesc limita de viteză"). translation_check 0 ERROR; generate + validate pass, 0 indexable.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex independent re-audit fixes

Claude, 2026-11-29, against Codex's re-audit of 5bdb8c9e (English only; overlays of the changed strings are now stale and
need the translation round). Fixed: emergency contraception no longer under the 72-hour HIV PEP cutoff (WHO 120 hours;
solo-female s6p3); cash declaration from MAD 100,000 compulsory on arrival whatever the plans, optional below (Office des
Changes IGOC 2026 art. 37; entry answer/s2p1/faq3, money answer/s1p1/s3p0/faq3); Canada's 20 km Algerian-border warning
added to the short answer of morocco-7/10/14-days and morocco-trip-cost, so it comes before the first desert booking
button, and to transport-morocco (answer, s4p2, s7b3, faq2) with Canada and Germany as sources; Merzouga stays in the
routes (Yuki); Neltner refuge 3,207 m (imlil s1p1); Tarifa crossing names Baleària and online booking (entry s6p0;
balearia.com 403 to scripts, route page found by search); Tanger Med onward transport: taxis and ALSA buses, train as a
check-ONCF option (northern-7-days s1p0); 14-day hotelBases[3].note says night 13 needs its own booking. Not real: Madu
Premium Camp page shows "From $99.00 /night". Proposals outside en/ (hub 14-day copy, pastilla caption, a sixth 14-day
base row, pl/cs arrival wording): `.work/reaudit/morocco-shared.md`. No array lengths changed.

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
