# Morocco edition log

Note (2026-11-28): this file was empty on `main` at 2a59309b; the merge 30553f1 ("edition logs kept from both
sides") left every country's edition log empty. The full Morocco log is in git at 96d1382d
(`git show 96d1382d:docs/editions/morocco.md`). Restoring it is for the coordinator; this branch only adds the
section below.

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
