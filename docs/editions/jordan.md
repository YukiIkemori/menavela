# Jordan edition log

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
