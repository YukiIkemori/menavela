# Oman edition log

- Stage: english-drafted (2026-11-28), 21 guides; precheck in progress
- Branch: claude/project-thread-y58e0l
- Plan: docs/oman-plan.md (21 guides, model AsiaVela Uzbekistan); worker brief docs/oman-writing-brief.md
- Country state: hidden. Site: noindex.
- Next stage: precheck by the Claude thread "Verify English articles for 4 countries" (skill menavela-precheck-english).
- Blocked or unreadable: mwasalat.om, nfc.om, omanairports.co, cbo.gov.om (TLS), evisa.rop.gov.om (script only),
  travel.state.gov and om.usembassy.gov (403), whc.unesco.org (403/bot check), booking.com (bot wall), viator.com.
- Open items common to many guides: no official ticket prices for the forts; food prices have no menu source;
  hotel rates are KAYAK "from" prices; distances from OpenStreetMap routing; no blind editor score was run.

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk`, precheck commit on top of the writer head
  b27228a of `claude/project-thread-y58e0l`. Next: the independent review, then merge.
- Guides checked: all 21. Ledger `docs/precheck/oman/english-claims.json`: 1,191 live claims (ok 873, general 303,
  unverifiable 15) plus 476 resolved. `claims.py check oman`: 0 problems. edition_lint 0 errors, 3 warnings
  (where-to-stay-oman general share 19/51; Mutrah and Old Muscat names two hotels, no upper one found that could be
  checked; one more stay-guide warning).
- Two rounds per guide (claims against official pages with quotes; reader-voice rewrite and a second verdict pass),
  then a consistency sweep over all 21. Each guide's review.notes has a "Prechecked by Claude" line with its open items.
- Sweep decisions: Jebel Akhdar checkpoint sentence word for word in every guide ("only four-wheel-drive vehicles …
  in October 2026 Visit Oman said electric cars are now allowed too"), spelling Birkat Al Mouz; reserve permit =
  Environment Authority foreigner rates OMR 5 a day / OMR 10 overnight / child OMR 1, "residents pay less" (gov.om
  OMR 3); 9999 = "ambulance, fire and police" (UK getting-help page); Grand Mosque opens 08:30 (the mosque's own
  site); Al Bustan Palace closed for renovation from 1 Jul 2026, cut everywhere; no OpenStreetMap distances, official
  drive times only; camp pickup phrased as advice ("Ask your camp before you book …"); KAYAK rates "include
  estimated taxes & fees"; Bahla/Jabrin OMR 3 from the 2023 decision (Times of Oman), Nizwa Fort from the 2017 list;
  budgets owned by oman-trip-cost (first-trip uses its OMR 285 per person); Salalah, Musandam and Duqm written but
  not routed (France advises against except for imperative reasons, 29 Oct 2026).
- Sample: seed 8857, 40 `ok` claims rechecked by a fresh worker: 40 agree, 0 miss, 0 blocked.
- Open for the reviewer / Yuki: Crowne Plaza Muscat location not confirmed (district dropped); Mutrah has no upper
  hotel; 10-days and 7-days car rates are intermediate SUVs that may not be 4WD while the Jebel Akhdar checkpoint
  admits only 4WD/EV (no 4WD rate quoted); food per day is a labelled estimate; fuel price from Khaleej Times;
  Germany clause (auswaertiges-amt.de bot wall on some pages); US advisory unread (403); Muscat Eat 3-12 Dec 2026 to
  drop once past; 2027 Eid dates are Diyanet calculations ("about"); Viator offers not opened; area maps not built.

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 21 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). Oman stays **hidden** (noindex, not in
  the sitemap); publishing is a separate step (`menavela-publish`). Translations start from the commit that merges
  this review into `main`.
- Process (skill `menavela-review-english`): independent audit and sample; offer check; two photo checks; five blind
  editors writing a numbered contract per guide; fix packets; a consistency sync; photo fixes (17 items); fresh
  checklist checkers; a second and last fix round for every NOT FIXED item. `claims.py check oman`: 0 problems.
- Key alignments: one camp-access line in all desert guides ("book the camp's transfer from the highway when you
  book the night"); route fuel priced from Experience Oman's self-drive distances x 10 L/100 km x OMR 0.229 (about
  OMR 24 a car for the 7-day loop), so itinerary and trip-cost totals are shown with fuel and with the London flight
  (trip-cost OMR 502 / 567 / 767 per person); Daymaniyat "landing prohibited from May to October; boats still run";
  Jebel Shams distances from the resorts' own pages; Ras al Jinz child ticket quoted as the reserve's list (6 to 12);
  airport taxi OMR 1.5 + 250 baisa a km (Ministry of Transport fares via Oman Observer).
- OPEN-OK (no official page; the text gives the reader a step): Mwasalat bus fares and timetables (mwasalat.om resets
  the connection), NFC Musandam ferry days and fares (nfc.om 502), Al Hoota cave tickets, Salalah site fees and
  hours, Wadi Shab boat fare ("carry cash"), 4x4 hire rate (no 4x4 class rate readable), arrival card (none required).
- Open polish items: 10-days terrace-walk length and Diana's Point; jebel-akhdar walk description, rim viewpoint and
  cooked dish; jebel-shams summit endpoint and dishes; salalah sights detail and named places for dishes; sur boat
  hours and a second named restaurant; Khasab fare; wahiba-sands Wadi Bani Khalid fee, dune heights and Bidiyah
  race dates; muscat souq hours; nizwa Nizwa-Bahla distance, Tanuf and a second savoury dish; musandam Kumzar;
  entry Dubai-Muscat coach; festivals Opera House tickets (rohmuscat.org.om fails TLS).
- For Yuki: Viator offers were confirmed by search snippets only (viator.com blocks scripts); one weak offer
  (Jebel Akhdar day tour, URL slug only) was removed. Hotel, camp and car rates are dated KAYAK snapshots. Travel
  advice: Salalah, Dhofar and Musandam guides open with the French/Canadian advice and stay out of the itineraries.
- Scratch (not committed): `.work/review/oman/`.
