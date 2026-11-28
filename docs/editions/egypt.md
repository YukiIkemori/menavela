## red-sea-diving-egypt (new theme guide, english-drafted, 2026-11-28)

- Stage: english-drafted. Branch `x-egypt-diving` from `origin/main` 2a59309b. Not translated, not published,
  not built (`review.status: drafted`, registry row `drafted`). Next: independent verification
  (`menavela-precheck-english` / `menavela-review-english`), by an agent that did not write it.
- Guide: `content/egypt/en/red-sea-diving-egypt.json`, kind planning, region "", 11 sections (which coast;
  a dive-boat day; a dive week's cost; snorkelling; try dive and Open Water; liveaboards; water temperature;
  park fees; fee changes, insurance and chambers; Sharm el-Sheikh and Dahab advice; getting there and Aqaba),
  7 FAQs, 3 Viator offers, 27 sources, 5 photos (`content/egypt/photos.json`, files in
  `site/assets/photos/egypt/`).
- Sibling changes: `red-sea-diving-egypt` added to `related` in the English hurghada and
  health-and-safety-egypt (no text change, no date moved). The overlays carry no `related` field, so they need no change.
- Checks: article_check OK apart from the expected missing `factCheckedOn`; edition_lint egypt 0 errors (no
  warning for this guide); generate + validate pass (2161 pages, 0 indexable); unit tests 337 OK.

### Open points for the verifier

1. Advisories: the Sinai paragraph quotes UK, Canada, France and Germany as read on 2026-11-28; the guide plans
   only the mainland coast and tells Sinai readers to fly in, because Germany advises against unaccompanied
   excursions and overland journeys anywhere in South Sinai. No Sinai dive sites, fees or liveaboard routes.
2. Aqaba is linked with France's advice against travel there (except for an imperative reason), not as a plan.
3. Marsa Alam is included although the edition had left it out "by decision"; no advisory names it. Confirm.
4. Fees: decree 204/2019 amounts as in hurghada; decree 360/2025 increase postponed to about mid-December 2026
   (recheck before publishing); a July 2020 news item (search only) reports a temporary 50% cut, not reflected;
   "fee doubles after sunset" is the writer's reading of decree item 12.
5. Business pages: Diving Around Hurghada (prices; "€10 a day" for equipment assumes its €10 full set is per day)
   and Master Liveaboards (30 logged dives, USD 200 park and port fees on board). padi.com returned 403.
6. No official source names Elphinstone, the Brothers or Daedalus, and no Hurghada–Marsa Alam journey time.
7. No independent blind editor score was possible in the writing session (writer's own read about 8/10).
