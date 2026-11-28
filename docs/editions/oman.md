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

## Translation precheck (Claude, 2026-11-28)

- Stage: **translated + prechecked** in all 14 languages (de fr it es sv nl da no fi pl pt cs hu ro), 21 guides and
  `country.json`. Overlay statuses stay `translated`; the reviewer (`menavela-review-translation`) marks them
  `reviewed`. Oman stays **hidden** (not published). Translated from `main` at 3d64ec6 (English review merged).
- Process (skill `menavela-precheck-translation`): translation by stable IDs (no machine translation);
  `translation_numbers.py` + `patch_strings.py` for local number formats; `translation_check.py` at 0 errors and
  `translation_qa.py short/lang/dup/register` for every language; a full fidelity review of every string in four
  groups (G1 first-trip, entry, transport, money, health-and-safety, country; G2 best-time, festivals, food,
  solo-female, where-to-stay, trip-cost; G3 muscat, nizwa, jebel-akhdar, jebel-shams, wahiba-sands; G4 sur, salalah,
  musandam, 7-days, 10-days) by workers who did not translate; a per-language name sweep; two cross-language passes
  on the hard sentences; then a residual sample of 150 long strings (PASS = at most 5 real errors, at most 1
  booking-critical).

| Lang | Fidelity fixes G1/G2/G3/G4 (booking-critical) | Sample seed | Result |
|---|---|---|---|
| sv | 12(1) / 7(1) / 25(3) / 10(2) | 4127 | 1/150, PASS |
| fr | 11 / 8 / 15(1) / 39 | 6311 | 2/150, PASS |
| es | 73 labels / 14(1) / 61(2) / 6(2) | 7703 | 1/150, PASS |
| it | 29(1) / 32(1) / 31(1) / 3 | 2291 | 2/150, PASS |
| de | 75(4) / 80(1) / 65 / 58 | 8846 | 1/150, PASS |
| da | 39(2) / 40(2) / 88(2) / 59(1) | 3378 | 3/150, PASS |
| nl | 50(2) / 55(3) / 66(1) / 60; second full review 10(1) / 20 / 4 / 16 | 5519 FAIL (6), then 7260 | 0/150, PASS |
| no | 72(1) / 101(2) / 32(1) / 47 | 9182 | 4/150 (1 booking), PASS |
| pt | 49(2) / 54(1) / 36(2) / 58 | 4471 | 2/150, PASS |
| pl | 42 / 35(1) / 30 / 49(2) | 6093 | 3/150, PASS |
| cs | 36 / 49(3) / 36(5) / 30(2) | 2817 | 2/150, PASS |
| fi | 79(1) / 164(5) / 94(2) / 155(18), incl. names and labels | 5047 | 5/150, PASS |
| ro | 31(2) / 29 / 58(2) / 63(1) | 6604 | 4/150, PASS |
| hu | 87(3) / 124(3) / 64(2) / 96(5), incl. names and labels | 3911 | 5/150, PASS |

The reviewer must draw new seeds (not the ones above).

- Patterns found across languages (now in the fidelity brief): relative clauses attached to the wrong place
  ("Ras al Hadd, which Experience Oman puts about 35 km from Sur"; "Ras al Jinz, ... 194 km from the sands";
  "Wadi Shab, about 170 km from the airport, where a short boat ride..."); fee-tier "residents" = foreign residents
  of Oman, not locals; "self-drive plan" is not self-driving; the exact advisory clause "except for an imperative
  reason" (one form per language); "camp only 200 m back" is a minimum; "has withdrawn a list of banknotes" (the
  notes are withdrawn); "Go off-road with a tour operator"; "budget for dinner in camp"; "head of guiding" = tour
  guides; source labels left in English in one guide while siblings translated theirs.
- Checker quirks: in "OMR 3 over 12" the checker reads 12 as an amount, so a bare "12" must follow the price;
  `{places}` in stayText is a nominative list (case languages use a colon form, e.g. pl "Porównaj noclegi: {places}.").
- Cross-language pass 2 (12 languages): one advisory-clause form per language in de, es, nl, no (45 strings); "200 m" as a minimum; 194 km / 35 km clauses; fee-tier residents; self-drive labels.
- Open (style only, for the reviewer): ro "Royal Opera House" vs "Opera Regală"; quoted English article titles in
  source labels are kept on purpose; the es keyword "itinerario ..." duplicate is intentional.
- Scratch (not committed): `.work/translations/oman/`, `.work/qa/oman/`.


## Translation review (Claude, 2026-11-28)

- Stage: **translation-reviewed** (skill `menavela-review-translation`, step 0b). Reviewer: a separate Claude thread that
  neither translated nor prechecked. All overlays marked `reviewed`; the country stays **hidden**, site noindex.
- Mechanical: `translation_check.py oman` 0 errors in every language (before and after the fixes); generate + validate pass
  (1981 pages, 0 indexable); unit tests 320 OK.
- Residual sample: 150 long strings per language with new seeds (31128201-31128214, de..ro in site order), by fresh
  workers. Acceptance: at most 5 real errors and at most 1 booking-critical. Every error found was fixed and grepped.
- Danish failed the first sample (2 booking-critical rows: "a return from London" read as the flight back). Two fresh workers re-read every Danish string (36 fixes, 15 booking-critical: return fares, governments' "lines" as borders, the Wadi Shab fare that includes the trip back), then a new sample passed.
- Cross-language sweeps (all six countries, every language, by fresh workers) of the sentences misread somewhere in the
  samples: governments' / advisories' "lines" and "draw the line(s)" rendered as national borders (the most common
  error, in nearly every language); "return" fares read as the way back (da, pl, de, fi); a named pass written as the
  word for passport (de da no sv nl fi cs); "plan visits around the prayer times" turned into "outside/avoid" (Turkey,
  most languages); "per seat"; "for two sharing" per-person costs read as a total for two (oman-trip-cost, several
  languages); "book X first around [holiday]" read as "not until"; Giza "tickets are for one date".
- Strings changed in this review (sample fixes + sweeps + full re-reviews), per language: see the last column.

| Lang | Sample seed | Errors / booking-critical | Result | Strings changed |
|---|---|---|---|---|
| de | 31128201 | 1 / 0 | PASS | 9 |
| fr | 31128202 | 1 / 0 | PASS | 6 |
| it | 31128203 | 1 / 0 | PASS | 6 |
| es | 31128204 | 0 / 0 | PASS | 6 |
| sv | 31128205 | 0 / 0 | PASS | 5 |
| nl | 31128206 | 0 / 0 | PASS | 4 |
| da | 31128207 | 2 / 2 | FAIL; full re-review of every string, then 31129207: 1/150, 0 -> PASS | 57 |
| no | 31128208 | 0 / 0 | PASS | 5 |
| fi | 31128209 | 2 / 0 | PASS | 6 |
| pl | 31128210 | 1 / 0 | PASS | 6 |
| pt | 31128211 | 1 / 0 | PASS | 7 |
| cs | 31128212 | 0 / 0 | PASS | 5 |
| hu | 31128213 | 3 / 1 | PASS | 10 |
| ro | 31128214 | 0 / 0 | PASS | 3 |


## Cross-country and theme guides (English drafted) (Claude, 2026-11-28)

- Stage for these two guides only: **english-drafted** (`review.status: "drafted"`, no `factCheckedOn`, registry status
  `drafted`, not translated, not built into pages). The rest of the edition is unchanged; the country stays **hidden**.
- Slugs (both kind `itineraries`, region empty):
  - `dubai-to-muscat-overland`: 3 days / 2 nights (Al Ain 1, Muscat 1). Mwasalat routes 202 (Al Ain) and 203 (Sharjah),
    the Al Khanjry coach, border posts, hire-car and Orange Card rules, both countries' entry rules, the UAE exit fee,
    Musandam as a separate, advised-against crossing, the flight. Hotel in the UAE carries `"country": "uae"`.
  - `oman-14-days`: 13 nights (Muscat 2, Jebel Akhdar 2, Jebel Shams 1, Nizwa 2, Wahiba Sands 1, Sur 1, Ras al Jinz 1,
    Muscat 3). Extends `oman-10-days` with what the reviewed guides verify; Salalah and Musandam are left out.
- Route maps: `content/oman/routemaps/<slug>.json`, both rendered and looked at as PNG. Photos: 4 and 5 new Commons
  photos (none used by another Oman or UAE guide, no NoFoP template on their Commons pages, each opened after approval).
- Gate: `article_check.py` reports only "published without review.factCheckedOn" for each (expected for a draft);
  `edition_lint.py oman` 0 errors, 2 warnings (both in `transport-oman`, older); generate + validate pass (1981 pages,
  0 indexable).
- Blind editor score (`briefs/editor.md`, a fresh read-only worker each round, guide and rubric only):
  overland 7.5 -> 8.0 -> 8.2 -> 8.3 -> 8.3 -> 8.3; 14 days 8.0 -> 8.2 -> 8.3 -> 8.3 -> 8.3 -> 8.3. **Neither reached 8.5.**
  Every round's fix list was worked through except the items below, which need a page that could not be read.
- Open items for the checker:
  - Route 202 (the spine of the overland plan) has no 2026 departure time from Al Ain and no operator duration: the
    text prints the 2023 launch timetable (Abu Dhabi 10:45, Muscat 20:35) and "about seven hours". Fares are Gulf News
    of 10 June 2026 (Dh80.75 from Al Ain, Dh95 from Sharjah), not operator pages. Whether route 202 still starts in
    Abu Dhabi, where it ends in Muscat (Al Mabelah per Gulf News, Azaiba per the 2023 timetable) and which border post
    the buses use are unconfirmed. Route 203's 06:30, 15:30 and 20:30 are SRTA's announcement of 9 June 2026 via Sharjah24.
  - UAE exit fee AED 35 and Orange Card about AED 106 rest on Gulf News and The National, as in `entry-oman`; how the
    fee is paid and whether Oman charges anything on exit are not on any official page read (no Omani fee is stated).
  - Hire cars: only Europcar's Dubai and Oman terms were read (both forbid crossing).
  - 14 days: the budget prices the same intermediate SUV as `oman-10-days` (USD 42 a day); no 4x4 day rate is readable
    as text on Discover Cars. Jebel Shams Resort is at KAYAK's lowest listed USD 121 (USD 163 and 192 were shown for
    recent dates). The driving total (about 1,100 km with the climb) is not reconciled with the ten-day guide's 1,060 km.
    How Oman counts the 14 visa-free days is not stated on fm.gov.om. Clock times in the day plans are planning advice.
  - Taxi distances behind the Muscat estimates in the overland budget are the writer's map estimates.
  - Facts shared with reviewed Oman and UAE guides were reused with their source entries and not all re-read.
  - Source lists are long (about 57 and 86); pruning is left to the checker.
  - No link to the two drafts was added to existing guides (`related`, inline), because a link to an unpublished
    guide fails the link check; add them when the drafts are published. `transport-oman` does not mention routes 202/203.
- Blocked or unreadable pages (not got around): mwasalat.om (empty response), srta.gov.ae (client error), RTA Wojhati
  (empty), emirates.com, omanair.com, flydubai.com, sixt, viator.com (403), travel.state.gov (403), kayak.ae for Danat.
- Scratch (not committed): `.work/build/`, `.work/photos/oman/`, `.work/maps/`, `.work/score/`.

## Cross-country and theme guides (English reviewed) (Claude, 2026-11-28)

- Stage for `dubai-to-muscat-overland` and `oman-14-days`: **english-reviewed** (`review.status: "published"`,
  `factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` 2026-11-28, registry `published`). Checked by an agent that did
  not write them, precheck and review in one pass. Not translated. The country stays **hidden**.
- Claims ledger (`docs/precheck/oman/english-claims.json`, now 1661 claims, `claims.py check` 0 problems):
  - overland: 141 claims (ok 105, general 35, unverifiable 1); earlier sentences resolved: fixed 2, softened 23, removed 4.
  - 14 days: 202 claims (ok 97, general 104, unverifiable 1); resolved: fixed 4, softened 1, removed 2. The general
    share is over 25% (warning, as for `oman-10-days` and `oman-7-days`): day-plan advice with nothing to check.
- Main fixes, overland:
  - Bus times and fares are no longer printed as current operator facts. mwasalat.om and srta.gov.ae could not be read,
    so fares are attributed ("In June 2026 Gulf News listed ... AED 80.75 from Al Ain and AED 95 from Sharjah") and
    route 203's three departures are attributed to SRTA's June 2026 timetable, each with the step to check Mwasalat's
    site for the travel date. The 2023 launch timetable of route 202 is quoted once, dated, with "times may have changed".
    Derived arrival times, the OMR 12 taxi and the taxi distances from the writer's map were removed. The wording agrees
    with `uae/uae-and-oman-10-days` (same times, same AED 95, "by way of Al Buraimi").
  - Border posts corrected: Khatmat Milaha is at Kalba on the Fujairah coast road; Al Ain has Khatm Al Shikla and
    Mezyad. Which post the buses use is not stated anywhere readable, and the guide does not say.
  - Hire cars: only what the read terms support (a firm that allows crossing charges for insurance that covers the
    other country); the no-objection letter and its lead time had no source and were removed.
  - Not found on the pages today and removed: 24-hour car-rental desks at Muscat airport; KAYAK return-fare ranges.
  - Advisories read 28 November 2026 (UK, Germany, France, Canada, for both countries). Canada's "avoid non-essential
    travel" zone around Al Minhad Air Base is now named: the E66 Dubai-Al Ain road is its north-eastern edge.
  - Exit fee AED 35 and Orange Card keep the decision and wording of the reviewed `entry-oman`.
- Main fixes, 14 days:
  - Driving total reconciled with `oman-10-days`: Experience Oman's distances for the driving days add up to about
    1,030 km plus the Jebel Akhdar climb; fuel is OMR 24 (was 25) by the ten-day method. The text explains why the
    ten-day route counts a few kilometres more.
  - Jebel Shams Resort: "from USD 121 (KAYAK showed rates from USD 121 to USD 192)". Car paragraph uses the ten-day
    wording: the budget prices an SUV that need not be four-wheel drive, so the car line and totals are minimums.
  - Removed: an unsupported "2,000 metres" and a Salalah flight time. Four sources dropped, one added, one URL fixed.
- Photos: 9 Commons files re-opened (CC BY / CC BY-SA, no NoFoP template, description matches the place); not used by
  another Oman or UAE guide. Two captions corrected (Sohar Fort, Mezyad Fort watchtower). Route maps rendered and
  looked at; nights add up to 2 and 13. Viator offers are the two already verified in `oman-10-days` (search evidence
  only; viator.com returns 403).
- Gate: `article_check.py` OK for both; `edition_lint.py oman` 0 errors, 2 old warnings (`transport-oman`);
  generate + validate pass (1983 pages, 0 indexable); unit tests pass (320).
- Blind editor score by the checker (`briefs/editor.md`): overland 8.5, 14 days 8.6.
- Open items:
  - No operator page for routes 202/203 was readable. Before publishing, re-read mwasalat.om and srta.gov.ae for times,
    fares, stops and the border post, and replace the attributed figures.
  - The reviewed `entry-oman` and `transport-oman` still say Muscat airport has 24-hour car-rental offices; the airport
    page read today did not show it. `uae/uae-and-oman-10-days` still has the no-objection-letter sentence.
  - Germany advises against non-essential travel to the UAE and Canada asks travellers to avoid non-essential travel
    to Oman; both are stated in the guides. Re-read all eight advisory pages before translation.
  - No 4x4 day rate is readable on Discover Cars; the 14-day budget is a minimum. Bahla and Nizwa fort fees rest on
    the sources of the reviewed guides.
  - Source lists are 59 and 83 (guideline about 40; reviewed Oman itineraries have 48 to 59). Each entry supports a
    sentence in the ledger, so they were pruned only where a source was unused.
  - Links from existing guides (`related`, inline) to the two new guides are still to be added.
- Blocked (not got around): mwasalat.om, srta.gov.ae, viator.com (403), emirates.com, omanair.com, flydubai.com.
- Scratch (not committed): `.work/verify/` (page texts, verdict specs, contact sheet, map PNGs).
