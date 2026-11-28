## turkish-coast-10-days (English drafted) (2026-11-28)

Note: on `main` at 2a59309 this log was empty (the merge 30553f13 emptied the edition logs). The earlier stages are
in `git show 30553f13^1:docs/editions/turkey.md` and `git show 30553f13^2:docs/editions/turkey.md`; restore them
above this section when the log is repaired.

- Branch `x-turkey-coast`. One new English guide, `review.status: drafted`, registry `drafted`, no `factCheckedOn`,
  not translated; Turkey stays hidden.
- `turkish-coast-10-days` (itineraries): the coast-only alternative to turkey-10-days/14-days. 9 nights: Selçuk 2,
  Pamukkale 1, Fethiye 2, Kaş 2, Antalya 2; fly into Izmir (ADB), home from Antalya (AYT). Every leg reuses the reviewed
  wording and sources of turkey-14-days, ephesus-and-selcuk, pamukkale and antalya (İZBAN via Tepeköy, TCDD
  Selçuk–Denizli, Pamukkale Turizm Denizli–Fethiye and Fethiye–Kaş, Batı Antalya Tur, Vigo boat days and the Perge and
  Aspendos day). Budget TRY 160,800 for two (ledger in review.notes); London open-jaw TRY 10,000–12,300 per person.
- Route map `routemaps/turkish-coast-10-days.json` (Perge and Aspendos added from OSM), rendered in en and de and checked.
  Photos: 4, each converted file opened, checked against all seven photo ledgers; no NoFoP template.
- `related`: the new slug was added to the English of turkey-10-days, turkey-14-days, ephesus-and-selcuk, pamukkale,
  fethiye, kas and antalya. Overlays carry no `related`, so no translation change; the cards appear only once the guide is
  published. No dates moved (rule 12).
- Gate: `article_check` reports only "published without review.factCheckedOn" (a draft has none); `edition_lint turkey`
  0 errors, no warning for this guide; generate + validate pass (2161 pages, 0 indexable); unit tests 337 OK.
- Open items for the verifier:
  - No independent blind editor score (no subagent tool in this run); the writer's own read only. Score it blind first.
  - Not re-read by the writer: the reused sources (ticket and hours pages, timetables, coach and boat pages, KAYAK, hotels,
    Turkcell, TCMB). Re-read today: obilet London–Izmir and Antalya–London, and the UK, Germany, France and Canada
    advisories (same scope as the edition canon).
  - Food line is new: TRY 2,500 per person a day from restoranim.net price ranges for Selçuk, Denizli, Fethiye, Kaş and
    Muratpaşa (third-party listing; the page does not say "per person"). The edition's TRY 3,100 figure was not used because
    it rests on Sultanahmet and Göreme menus, which are not on this route.
  - Kaş→Antalya bus is the Antalya→Kaş direction's fact (as turkey-14-days); room rates are low-season; the Turkcell SIM
    price is a campaign to 31 December 2026; the Viator Perge product also visits Side and Manavgat and is not the Vigo day
    priced in the budget; 61 sources (above the guideline of about 40).
- Scratch (not committed): `.work/coast/`, `.work/photos/turkey/turkish-coast-10-days/`.
