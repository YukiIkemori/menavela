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
