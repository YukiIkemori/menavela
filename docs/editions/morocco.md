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
