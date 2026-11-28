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
