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
## Corrections 2026-11-29

English fixes from the region-data checks (plan `.work/region/guide-fixes-plan.md`), applied by Claude on the branch `local-guide-fixes`. Guides changed (6): `best-time-oman`, `festivals-and-events-oman`, `oman-10-days`, `oman-food`, `oman-trip-cost`, `sur-and-ras-al-jinz`. Each has `modifiedAt` 2026-11-29 and a `review.notes` line; the claims ledger was re-extracted and `claims.py check oman` passes.

- **Ramadan 2027.** Every guide now says "expected to begin on or around 8 February 2027" (coordinator's decision, 2026-11-29), in step with the site calendar (Diyanet calculation, 1 Ramadan 1448 = 8 February 2027). This replaces the edition decision of 2026-11-28 for 7 February; Canada's page still says "on or around February 7", and the source notes that quote it are unchanged. Guides: `best-time-oman`, `festivals-and-events-oman`, `oman-food`.
- The Diyanet source entry of the festivals guide was copied into `best-time-oman`, `oman-food`, which had Canada as their only source for the date.
- `oman-10-days`: the day 3 checkpoint sentence now says only four-wheel-drive and electric cars, as the rest of the guide.
- `best-time-oman`: the rose FAQ links the Jebel Akhdar guide for the harvest weeks. `sur-and-ras-al-jinz`: the drive back from the 21:00 walk is named as a drive in the dark.
- `oman-trip-cost`: `costSummary` added (7 days, OMR 275 mid-range, `eurRate` 0.4214). The rate is derived (ECB EUR 1 = USD 1.0957 divided by Experience Oman's OMR 1 = about USD 2.60) and accepted as "about" by the coordinator. No text changed.
- **Translations (2026-11-29).** The changed strings were carried into the 14 overlays of these guides (de fr it es sv nl da no fi pl pt cs hu ro) by one agent per language and checked against the English by a different agent per language, which then marked them `reviewed`; `translation_check.py oman` shows 0 ERROR and every overlay of the country is `reviewed`. Strings the checkers fixed: fi "klo" before clock times (`sur-and-ras-al-jinz`).
- Tool problem found in this round: `translation_batch.py apply` rebuilt each overlay without its top-level `experience` block (Yuki's travel note), so the translated note was lost in six overlays per language; they were restored from HEAD. Fixed in `tools/content_paths.py` (`scalar_entries` and `translated_skeleton` now carry `experience.text` and `experience.alt`; test `tools/test_experience_translation.py`); `claims.py` skips the note. `apply` still leaves out `review` on purpose, so run `--stamp` and, after the independent check, `--mark reviewed`.


## 2026-11-28 English verification: dubai-to-muscat-overland, oman-14-days (branch x-oman-verify)

Independent check (precheck and review skills) by an agent that did not write the guides. Both guides pass
and are `review.status: reviewed` (factCheckedOn, photosApprovedOn, offersCheckedOn 2026-11-28); the
registry stays `drafted` until translation and publishing.

- Ledger `docs/precheck/oman/english-claims.json`: overland 130 claims (94 ok, 36 general; 5 fixed,
  11 softened), oman-14-days 198 claims (92 ok, 106 general; 5 fixed, 3 softened). `claims.py check oman`:
  0 problems. Every ok quote was found again on its page today.
- Booking-critical: route 202 now gives six and a half hours from Mwasalat's 2023 timetable (no 2026 time on
  a readable page); route 203, Al Khanjry (The National, Nov 2025: 07:00/15:00/21:00, AED 100, in person),
  UAE exit fee AED 35, Orange Card, visa-free stay of at most 14 days (cannot be extended), and the
  overstay fine (up to OMR 10 a day, GOV.UK) are checked. Mezyad now serves central Oman, not southern Oman.
- Advisories: Canada's UAE advice on the Al Minhad Air Base area (E66 Dubai-Al Ain) was added to the overland guide.
- Photos: removed dubai-to-muscat-overland-3 (Madha/Mahdha sign, location doubtful) and oman-14-days-1
  (the same Commons file as uae/uae-and-oman-10-days-1); added dubai-to-muscat-overland-5 (Qasr al Muwaiji,
  CC BY-SA 4.0). Fixed captions for overland-1 and -4.
- Unreadable from here: mwasalat.om (connection reset), srta.gov.ae, whc.unesco.org. Bus facts rest on
  Gulf News, The National, Oman Observer and Sharjah24. Wojhati was read with WebFetch (text in `.work`).

Open items:
- Route 202's 2026 Al Ain departure time is not stated anywhere readable. The guide sends readers to the booking page.
- The 14-day car line prices a Peugeot 3008-class SUV because Discover Cars shows no 4x4 day rate as text.
- Viator 45715P1 and 116646P1 were confirmed by search results only. The blind editor score was not run
  because no fresh worker was available.
- Sibling guides (oman-7-days, oman-10-days, ras-al-jinz) may still say Ras al Jinz is about 35 km beyond Sur.
  35 km is Experience Oman's figure for Sur to Ras al Hadd. Check this at their review.
- The review skill's last step sets `published`. The status was set to `reviewed` as instructed, matching uae-and-oman-10-days.

Hard sentences for translators: "six and a half hours on Mwasalat's 2023 timetable" (keep the year and
attribution); "can be fined up to OMR 10 a day" (a maximum, not a flat charge); "at most 14 days and cannot
be extended"; the Al Minhad sentence (keep the highway numbers).

## Translation precheck of the batch-2 guides (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc1-c 859637fa): independent translation precheck (pt cs hu ro) of dubai-to-muscat-overland and oman-14-days. Booking-critical: cs dubai sections[0].paragraphs[3] advisory reversed ("does not advise against" read as "does not recommend"), fixed. ro two advisory sentences weakened "advises against" to "nu recomandă", now "recomandă evitarea". Also hu Day 9 order and two idioms, four cs grammar/consistency fixes (Hadžar), two ro grammar fixes. cs "USD 60–61" workaround undone; oman-14-days sources[24]/[34] workarounds remain (checker still rejects "Ultimax 98 OMR 0,399" and "OMR 3 over 12" natural forms). Sample 150 rows/lang (oman 64): 0 errors (seeds 4101-4104).
- de fr it es sv (precheck, x-pc1-a ddc5fe41): precheck de/fr/it/es/sv of dubai-to-muscat-overland and oman-14-days: full fidelity read, 15 strings fixed. Booking-critical: de Al Ain bus stations given the right gender (8 strings); it cut-off times "al più tardi verso le" (4). Fuel-price workaround in oman-14-days sources[24] stays (checker reads "Ultimax 98" as a price). Advisories match the English. Samples (seed 7311, 107 long strings per language) 0 errors.
- nl da no fi pl (precheck, x-pc1-b 20444a28): precheck of dubai-to-muscat-overland and oman-14-days in nl da no fi pl. 29 strings fixed (nl 5, da 1, no 6, fi 4, pl 14). Booking-critical: fi sources[14] stated the single-entry visa rule the wrong way round. no "alle" and pl "wszelkie" removed from Canada's non-essential advice (same pl wording remains in other reviewed Oman pl files: sweep needed). Also "Al-Ajn" to Al Ain, Zayed/sheik spelling, nl Omanieten, pl case errors. Sample seeds 7301–7305, pool seed 9150.

## Area and region maps (Codex, 2026-11-29)

### City area maps (2026-11-29)

`validate.py` refuses area maps for unpublished guides. While `oman` is hidden these files wait here.
At publication (skill `menavela-publish`), move `docs/research/oman-staged/areamaps/*.json` into `content/oman/areamaps/`.

- [`muscat`](../research/area-maps/muscat.json), with OSM background `site/geo/cities/muscat.json`. Mutrah, Old Muscat, Qurum and the Grand Mosque. Muscat International Airport is a separate arrival marker.

Re-check `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py oman <slug> en de fi --mobile --out /absolute/path/to/preview`.

### Region maps (2026-11-29)

- `first-trip-oman`: built and staged in `docs/research/oman-staged/areamaps/`; spec `docs/research/area-maps/regions-oman.json`.
- `best-time-oman`: built and staged in `docs/research/oman-staged/areamaps/`; spec `docs/research/area-maps/regions-oman.json`.
- `where-to-stay-oman`: built and staged in `docs/research/oman-staged/areamaps/`; spec `docs/research/area-maps/regions-oman.json`.

## Translation review: dubai-to-muscat-overland and oman-14-days (Claude, 2026-11-29)

- Stage **translation-reviewed** for the two overlays that were still `translated` (`dubai-to-muscat-overland`,
  `oman-14-days`) in all 14 languages; the 21 reviewed overlays were not touched. Branch `x-rv-jo-om`. Reviewer did not
  translate or precheck these strings (skill `menavela-review-translation`, step 0b).
- Residual sample: every long string of the two guides (107 rows per language), seeds 52911601-52911614 (de..ro in
  site order; the precheck used 4101-4104, 7301-7305, 7311, 9150), each language read by a fresh worker. Acceptance
  scaled to the pool: at most 3 real errors and 1 booking-critical. Results: de 0, fr 1, it 1, es 1 (1
  booking-critical), sv 0, nl 2, da 0, no 0, fi 1, pl 0, pt 1, cs 1, hu 2, ro 3 (the pt/cs/ro figures include the
  "short notice" item below); **all PASS**.
- Booking-critical: es `sections[4].paragraphs[0]` had "de madrugada" (small hours) for the 15:30 Sharjah bus that
  arrives "late at night"; now "a última hora de la noche". Checked in all 14 languages: the others are right.
- Other errors: pt, cs, ro "regional tensions can close airspace at short notice" as "without (prior) notice"
  (3 strings each, incl. `sources[20]`), now "com pouca antecedência" / "v krátké lhůtě" / "din scurt"; ro listed
  France among the areas in `sections[0].paragraphs[3]`; hu dropped the Sur night in `faqs[2].a` and wrote "hármat
  kereket"; fi "uima-altaille" (built pools); fr passport-stamp grammar, it notary wording, nl two grammar slips, ro
  description wording.
- Advisory sweep: Canada's non-essential advice, France's "imperative reason" (pl "ważnego, nieodzownego powodu"),
  and "all travel" read in all 14 languages; no strengthened or weakened advice left.
- `translation_check.py oman` 0 errors; `translation_numbers.py` proposes nothing in these two guides (its 3 proposals
  are the English headline "250,000 passengers" quoted in da/fi/hu `transport-oman` `sources[18].label`, reviewed,
  left as quoted); generate + validate pass with 0 indexable pages.
- Open (reviewed overlay, outside this task): hu `sur-and-ras-al-jinz` `sections[2].paragraphs[2]` has the same
  "hármat kereket" (should be "három"); a ready patch list is `.work/qa/oman/sample-hu-52911613.extra-list.json`
  (scratch, not committed).

## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 69 strings (hu 1, it 37, no 11, pl 20): hu sur-and-ras-al-jinz s2p2 "három kereket"; pl: Canada "advises against non-essential travel" was "odradza wszelkie podróże ..., które nie są niezbędne" -> "wszelkie" removed (20 strings); no: the same in "fraråder alle reiser som ikke er nødvendige" -> "alle" removed (9 strings); sentences where the English says "all travel" keep it; it: KAYAK "with fees" no longer says taxes; no "turkist" -> "turkis". translation_check 0 ERROR; generate + validate pass, 0 indexable.


## Batch 3: day-trips-from-muscat (English drafted, 2026-11-28)

- Stage for this guide only: **english-drafted** (`review.status: "drafted"`, no `factCheckedOn`, registry row `planned`,
  not translated, not built). Branch `x-batch3-write` (from `origin/main` 427710e5). Writer: Claude; the verifier must be
  another agent.
- `day-trips-from-muscat` (kind planning, region ""), modelled on `jordan/day-trips-from-amman` and
  `egypt/day-trips-from-cairo`: four trips from a Muscat hotel (Nizwa with the Friday market; the Bimmah Sinkhole and
  Wadi Shab; SeaOman's Daymaniyat snorkelling boat; Nakhal Fort and Ain Al Thowarah), a comparison table, a cost table
  for two, and the trips that need a night (Wahiba Sands, Ras al Jinz, Jebel Akhdar, Jebel Shams) or are left out under
  the advice (Musandam, Salalah). No hotel or food box; three Viator offers in `tripNeeds`. Five new photos.
- Research leads from Codex (`origin/codex/research-batch2:docs/research/day-trips-from-muscat.md`) were used as leads
  only; every page cited was opened by the writer or is reused from a reviewed Oman guide with its check date (list in
  the guide's `review.notes`).

### Open points for the verifier

- **Buses not covered**: mwasalat.om (and www.) returned an empty response today, as for Codex (503); the guide says
  it does not cover Mwasalat's intercity buses.
- **Nakhal distance**: "about 120 km" rests on Oman Observer (2024); its 2018 and 2017 articles say 100 km and 150 km.
  Drop the number if no official page gives one. Nakhal Fort and Ain Al Thowarah publish no fee.
- **Nizwa Fort OMR 5** is the 2017 Oman Observer fee (edition decision); Friday hours as printed by Experience Oman.
- **Daymaniyat wording**: EA's service page says "Entering or camping is prohibited from May to October"; the EA news,
  SeaOman and the reviewed muscat guide say landing is prohibited and boats still snorkel. The guide follows muscat.
- **Sea advisory**: UK (maritime attack risk in the Gulf of Oman; life jackets) and Canada (caution at sea in the Gulf
  of Oman, including recreational trips) are stated at the boat section; no government advises against the trip.
- **Swimwear sentence** (Wadi Shab) rests on an operator package on Experience Oman's booking site that cites a
  ministry guideline; soften if needed.
- Cost table: car USD 41.65/2.6, fuel 10 l/100 km, lunch OMR 8 for two (edition estimates); Wadi Shab boat, Nakhal ticket
  and the Al Mouj taxi are named as extra.
- Viator: d4389-446550P1 (Wadi Shab and Bimmah) found by web search as a Viator partner URL; the other two are the
  reviewed nizwa/muscat products. viator.com not opened.
- No blind editor score (no tool to start a fresh worker). No claims ledger entries. `related` links from muscat and
  nizwa not added (reviewed guides untouched; add at publishing).
- `edition_lint` warns that `sources[16].supports` has "SeaOman" (a company name; keep).

### Verification of day-trips-from-muscat (2026-11-29)

- Stage for this guide: **english-reviewed** (`review.status: "published"`, `factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-29, registry row `published`, as `jordan/day-trips-from-amman`). Oman stays **hidden**.
  Branch `x-batch3-verify` from the writer's head 0fb2191c. Verifier: Claude, a session that did not write the guide
  (skills `menavela-precheck-english` and `menavela-review-english`). Not translated; `related` links from `muscat` and
  `nizwa` still to add at publishing.
- All 37 sources re-read on 2026-11-29 (`checkedOn` moved). Ledger: 77 live claims (ok 65, general 12, unverifiable 0),
  17 resolved (fixed 7, softened 10); every `ok` quote found again on its page. `claims.py check oman`: 0 problems.
- Open points settled: Nizwa Fort OMR 5 dropped (2017 press only; Yuki's rule: no weak press figures), tickets "at the
  desk, no published price"; Nakhal "about 120 km" and its petrol dropped (no official distance); swimwear sentence
  softened to "dress modestly"; Daymaniyat wording kept as in `muscat`; "neither advises against a boat day" removed
  (Canada's country-wide line); buses still not covered (mwasalat.om not reached, nothing guessed).
- Other fixes: Nizwa market "already busy by about 06:30"; Bimmah "fenced off" removed; Wahiba 180 km attributed to Sand
  Delight Camp; Jebel Akhdar "best at the ends of the day" removed, drive time from Experience Oman weather; Ain Al
  Thowarah "Friday afternoons" removed. Viator: d4389-446550P1 (no search result ties it to its title) replaced by
  d4389-129578P12 (AAA TripCanvas listing with Viator destination 4389); 13787P6 and 116646P1 kept (search evidence).
- Photos: 5 viewed, Commons licences/SHA-1 match, no FoP or other warning template, unique site-wide.
- Editor read (verifier; no separate worker could be started): 7.5/10 before, 8.5/10 after, closed by checklist.
- For the next review of `nizwa` and `oman-trip-cost`: they still quote Nizwa Fort OMR 5 from the 2017 article; this
  guide no longer does.


## Translation precheck of the batch-3 guides (2026-11-29)

Eight precheck agents, none of them a translator of these overlays, each took one or two languages of `oman/day-trips-from-muscat` and `middle-east/travel-with-kids-middle-east` (translations: x-b3-tr-a de-da, x-b3-tr-b no-ro). All 14 languages pass. Statuses stay `translated`; the independent translation review (menavela-review-translation, by a different agent, seeds other than 29120101-29120114) is still to do. Cross-language patterns found: "by 07:00" / "back by 13:00" read as "at"; the heading "Where governments draw the lines" read as national borders; the Mujib 18+ "without them" read as without the children; Norwegian "livvakt" (bodyguard) for lifeguard.

- Translation precheck, de fr, day-trips-from-muscat (oman) and travel-with-kids-middle-east (middle-east), 2026-11-29, branch x-b3-pc-1 (from x-b3-tr-a), commit 0f3953b6. Full independent fidelity review of every string (91 + 81 per language, sources excluded). de: 6 real errors fixed (1 booking-critical: Nizwa market "by 07:00" had lost "by"). fr: 4 real errors fixed (1 booking-critical: the same "by 07:00"). Other fixes: "back by 13:00", the middle-east heading "Where governments draw the lines" rendered as borders or limits (de, fr) and "Linien" for the governments' positions (de), plus 2 grammar fixes. Residual samples are the whole population, 83 long strings per language (pass bar scaled to at most 2 real errors and at most 1 booking-critical). de seed 29120101: 2 real errors, 0 booking-critical, PASS. fr seed 29120102: 1 real error, 0 booking-critical, PASS. All sample errors fixed. Advisory strength, child ages and age limits, per-person and per-child prices and consent-letter and passport rules verified in both languages. translation_check 0 ERROR, translation_numbers clean, build and validate pass with 0 indexable. Statuses stay translated. Open: fr keywords[5] "autorisation de sortie du territoire" names a France-specific form; left for the reviewer.

- Translation precheck, batch 3 (day-trips-from-muscat, travel-with-kids-middle-east), it and es, 2026-11-29: independent full fidelity review of every string by a prechecker who did not translate (Oman 163 strings, Middle East 189 strings per language). it: 9 real errors fixed (2 booking-critical: "by 07:00" and "back by 13:00" rendered as "at"); es: 7 real errors fixed (2 booking-critical, same two sentences). Other fixes: the ambiguous "without them" in the Mujib 18+ sentence, the Mutrah "on foot" calque, the SeaOman meeting point (es), "working seat belts" (es), the related-minors wording (it). Advisory strengths, age limits, per-person/per-child prices and the consent-letter rules were checked and correct. Residual samples (all 83 long strings of the two guides per language, other slugs skipped): it seed 29120103, 0/83 real, 0 booking-critical, PASS; es seed 29120104, 0/83 real, 0 booking-critical, PASS. translation_check 0 errors, translation_numbers 0 changes, validate pass (0 indexable). Statuses stay translated. Commit 5282effc on x-b3-pc-2.

- Translation precheck, sv and nl, batch 3 (day-trips-from-muscat, travel-with-kids-middle-east), 2026-11-29, on x-b3-pc-3 (6196d354). Full independent fidelity review of every string (163 + 189 per language): sv 10 fixes (1 booking-critical: "be there by 07:00" had lost "by"; plus generic "sinkholet" → "slukhålet", "ribbströmmar" → "ripströmmar", "related children" misread, the section title "where governments draw the lines" rendered as borders, one ungrammatical table cell); nl 11 fixes (1 booking-critical: the same "by 07:00"; plus Canada "avoid approaching the Yemeni border" made stronger, "French readers should check" weakened to "kunnen", the lines/borders title, "tourist child" mistranslated, "vermijd … te rijden" grammar twice, English "Turtle Viewing" label twice, a dropped "from a hotel" in the description). Residual samples restricted to the two guides (all 83 long strings per language): sv seed 29120105, 2 real errors, 0 booking-critical, PASS; nl seed 29120106, 2 real errors, 0 booking-critical, PASS; all fixed. translation_check 0 errors, translation_numbers nothing to change, build and validate pass (0 indexable). Statuses stay translated. Open: English "Turtle Viewing" source labels remain in seven reviewed nl Oman guides.

- Translation precheck, da, new guides day-trips-from-muscat (oman) and travel-with-kids-middle-east (middle-east), 2026-11-29, branch x-b3-pc-4 (commit 1949e7d): independent full fidelity review of every string against the English. Fixes: day-trips-from-muscat 10 string patches (1 booking-critical: "by 07:00" lost "senest"; 1 English source title; the bare loanword "sinkhole" replaced by "synkehullet" in 5 strings); travel-with-kids-middle-east 4 (1 booking-critical: Canada's Libya zone "50 km fra" made "inden for 50 km af"; section title "trækker grænserne" (lines read as national borders) made "Hvilke områder regeringerne fraråder"; "hedeslag" for heat exhaustion made "varmeudmattelse" twice). Residual sample seed 29120107 (all long strings: 43 + 40): 0 real / 0 booking-critical, PASS. translation_check 0 errors; build and validate pass, 0 indexable. Statuses stay `translated`.

- Batch 3 translation precheck, no and fi (2026-11-29, branch x-b3-pc-5, commit b3c612c6). Independent full fidelity review of every string of `day-trips-from-muscat` and `travel-with-kids-middle-east` against the English, by an agent that did not translate them. no: 24 strings fixed (0 booking-critical). Pattern: "livvakt" (bodyguard) used for lifeguard, now "livredder"; also heatstroke vs heat exhaustion, vaccination wording, the cost-table "car line", name consistency in source labels. fi: 23 strings fixed (4 booking-critical): SeaOman's "should be booked 15 hours ahead" had become "worth booking"; the child boat price plus permit is now clearly per child; "children with a Jordanian passport" had become "travelling on a Jordanian passport" (2 strings plus the source). Also the advisory table rewritten from "X vastaan" to "kehottaa (virallisesti/painokkaasti) välttämään", and grammar in the answer and FAQs. Residual sample seeds 29120108 and 29120109: all 83 long strings per language. no 0/83, fi 0/83 real errors, 0 booking-critical: PASS. `translation_check.py` 0 errors; build and validate pass (0 indexable). Statuses stay `translated`.

- Translation precheck, batch 3, pl and pt (2026-11-29, branch x-b3-pc-6, commit 04e667e). Guides: oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east. Full independent fidelity review of every string, sources included (91 + 81 strings per language). pl: 5 real errors fixed, 1 booking-critical: Mujib 18+ sentence "bez nich" was ambiguous, now "bez tych szlaków". The other fixes: Wadi Shab "170 km dalej" now "170 km od lotniska"; "otwarte stanowiska" now "miejsca pod gołym niebem" (2 strings); one grammar fix. pt: 4 real errors fixed, 0 booking-critical: description had dropped "snorkelling boat"; "uma noite" now "um fim de tarde" for the Dubai desert evening (2 strings); source "normalmente os pais" now "o pai". Residual samples restricted to these two guides (all 83 long strings per language): pl seed 29120110, 0/83 after fixes, PASS; pt seed 29120111, 1 minor grammar fixed/83, 0 booking-critical, PASS. translation_check 0 errors; translation_numbers 0; build and validate pass, 0 indexable. Statuses stay translated.

- Translation precheck, batch 3 (cs, hu), 2026-11-29: `oman/day-trips-from-muscat` and `middle-east/travel-with-kids-middle-east`. Every string was read against the English (163 + 189 per language, sources included). cs: 12 fixes (1 booking-critical: Mujib 18+ "bez nich" read as "without the children", now "bez těchto tras"; Grand Egyptian Museum / Giza plateau names aligned with the Egypt edition; Canada "within 50 km" of the Libyan border). hu: 19 fixes (2 booking-critical: Jordan father's letter "kéri" → "kötelező"; the same Mujib ambiguity; Daymaniyat "kikötni" → "partra szállni"; UV "felhőben" → "felhős időben"; grammar; museum and Perge names aligned). Residual samples of every long string of the two guides: cs seed 29120112, 83 strings, 0 errors, PASS; hu seed 29120113, 83 strings, 0 errors, PASS. The full review and the sample were read by the same precheck agent, not a separate worker. Statuses stay `translated`. Commit f740b2ab on x-b3-pc-7.

- Translation precheck, ro, day-trips-from-muscat (oman) and travel-with-kids-middle-east (middle-east), 2026-11-29, branch x-b3-pc-8 (a6a0edb7): an independent full fidelity review of all 352 strings (163 + 189). Fixes: day-trips 7 (including 1 booking-critical timing pair: 'by about 07:00' had become 'around 07:00' in `answer` and `faqs[0].a`; marina rendered as 'port'; plural 'walilor'; 'petrol not priced'; German 'Stand' left in); kids guide 21 (2 meaning: France's Aqaba 'line' as a table row, a calque on 'left out'; 19 consistency: 'formal nerecomandat' for France's 'formally', UK FCDO label names, 'Stand' to 'Situația la'). Advisory strength, age limits, per-child prices and consent rules were all correct. Residual sample seed 29120114 (oman 43/43 and middle-east 40/40 long strings): 0 real, 0 booking-critical after fixes, PASS. translation_check 0 errors, build and validate pass (0 indexable). Statuses stay `translated`.


## Translation review of the batch-3 guides (2026-11-29)

Seven reviewers (menavela-review-translation), none of whom translated or prechecked these overlays, each proofread two languages of `oman/day-trips-from-muscat` and `middle-east/travel-with-kids-middle-east` string by string, seeds 29120201-29120214. All 14 languages pass, and all 28 overlays are now `reviewed`. Cross-language findings, now fixed everywhere: Canada's Egypt zone "within 50 km of the Libyan border" read as "50 km from" (it es sv nl no pt ro); the Mujib 18+ "without them" still ambiguous after the precheck (de fr sv da no ro); SeaOman's "should be booked 15 hours ahead" weakened to "worth booking" (es hu); German "Stand" left in source notes (no es hu); fi had merged France's two Jordan advice levels. Statuses: every oman and middle-east overlay in all 14 languages is `reviewed`.

- Translation review, de and it, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-1 (1cb7d2fc), by a reviewer who neither translated nor prechecked these overlays; every string read against the English. de: 6 fixes, 2 booking-critical (the Dead Sea "ohne sie" ambiguity, now "ohne diese Wanderwege"; Canada's Egypt cell, now "ein Streifen von 50 km entlang der libyschen Grenze"); others: an intro subject clash, "sich im Toten Meer treiben lassen", two English source labels. it: 7 fixes, 1 booking-critical (Canada's Egypt cell, now "entro 50 km dal confine libico"); others: the description's dropped "boat" (149 → 158 characters), the Daymaniyat "stranieri" scope, the section title now "Cosa sconsigliano i governi", a comparative, two English source labels. Residual samples (all 83 long strings per language): de seed 29120201, 2 real, 1 booking-critical, PASS; it seed 29120202, 1 real, 1 booking-critical, PASS; all fixed. translation_check 0 ERROR, build and validate pass (0 indexable). All four overlays marked reviewed.

- Translation review, fr and es, batch 3 (day-trips-from-muscat, travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-2 (e63e9257). An independent reviewer, who neither translated nor prechecked these overlays, read every string against the English. fr: 6 fixes (1 booking-critical: the Mujib 18+ "sans eux" was ambiguous, now "sans ces sentiers"; also the description's dropped "boat", "doivent" for "should", the France-specific keyword "autorisation de sortie du territoire", and two English source labels). es: 14 fixes (2 booking-critical: SeaOman's "should be booked 15 hours ahead" had become "conviene", now "debe reservarse"; Canada's Egypt cell "50 km de la frontera libia" now "a menos de 50 km"; also the "límites" heading, the German "Stand" in 6 source notes, the descriptions' dropped "boat" and "de viaje", "deben" → "deberían", two English source labels). Residual samples of all 83 long strings per language: fr seed 29120203 0/83, es seed 29120204 1/83 (fixed), 0 booking-critical, both PASS. translation_check 0 errors, build and validate pass (0 indexable). Statuses set to reviewed for fr and es on both guides.

- Translation review, sv and da, batch 3 (`oman/day-trips-from-muscat`, `middle-east/travel-with-kids-middle-east`), 2026-11-29, branch x-b3-rv-3 (c9d62d72), by an agent that neither translated nor prechecked these overlays. Full native-speaker proofread of every string against the English (163 + 189 per language). sv: 7 fixes, 2 booking-critical: the Mujib 18+ "utan dem" was ambiguous, now "utan de lederna", and Canada's Egypt zone "50 km från" now "inom 50 km från gränsen mot Libyen"; others: "back by 13:00", "Sinkhole" as a common noun twice, a grammar fix, flash floods. da: 9 fixes, 1 booking-critical: the same Mujib "uden dem", now "uden disse ruter"; others: "fredag morgen" restored, "a day that fits both" warnings, "back by 13:00" twice, the description lengthened from 143 to 157 characters, "turistbarn", "bør bookes", "to stop ved revene … hver". Residual samples (all 83 long strings per language): sv seed 29120205, 1 real error, 0 booking-critical, PASS; da seed 29120206, 2 real errors, 0 booking-critical, PASS; all fixed. translation_check 0 ERROR; build and validate pass, 0 indexable. Statuses: sv and da set to `reviewed` for both guides.

- Translation review, nl and no, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-4, commit bdc97ba1. An independent reviewer, who neither translated nor prechecked these overlays, proofread every string against the English. nl: 6 strings fixed (1 booking-critical: Canada's Egypt zone "50 km van" made "binnen 50 km van" the Libyan border; also "back by 13:00" read as "at" twice, the "autoregel" calque, "Niet op je gemak" for "not comfortably", and the Jordan travel-hold "from leaving"). no: 8 strings fixed (2 booking-critical: the Mujib 18+ "uten dem" made "uten disse stiene", and the same Canada 50 km zone; also German "Stand" made "Per" in 6 source notes and one label made consistent). Residual samples restricted to the two guides, covering all 83 long strings per language: nl seed 29120207 0/83 PASS; no seed 29120208 0/83 PASS. translation_check 0 errors, translation_numbers 0 changes, build and validate pass (0 indexable). Both overlays marked `reviewed` in nl and no.

- Translation review, fi and pl, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-5 (commit 0da5594e), by a reviewer who neither translated nor prechecked them: every string was read against the English (163 + 189 per language). fi: 3 fixes, 1 booking-critical: France's Jordan cell in the government-advice table had merged "formally against the Syrian and Iraqi borders" with the "except for an imperative reason" areas (Aqaba included); it is split again, and the other 12 languages were checked and already correct. Also the car column in the cost note and the "Overnight trip" source label. pl: 6 fixes, 0 booking-critical: "a couple of hours" twice, the car column, the per-child boat price wording, and the English "Foreign Office" in two source labels. Residual samples (all 83 long strings per language): fi seed 29120209, 2 real, 1 booking-critical, PASS; pl seed 29120210, 2 real, 0 booking-critical, PASS. translation_check 0 errors, build and validate pass (0 indexable). fi and pl overlays of both guides marked reviewed.

- Translation review, pt and cs, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-6 (commit 95be92ba), by a reviewer who neither translated nor prechecked these overlays; a full read of every string against the English (sources, photos and keywords included). pt: 8 strings fixed, 1 booking-critical: Canada's Egypt cell "50 km da fronteira com a Líbia" ("at 50 km") now "num raio de 50 km"; others: "Grande Museu Egípcio" aligned with the pt Egypt edition (3 strings), the kids description gained "nos monumentos", "avisa para" → "alerta para" (2), "paga" → "pague". cs: 4 strings fixed, 0 booking-critical: both descriptions had dropped a clause and were under 150 characters (now 157 and 159); "a couple of hours" as "několik hodin" now "zhruba dvě hodiny" (2). Residual samples (all 83 long strings per language): pt seed 29120211, 0/83, PASS; cs seed 29120212, 0/83, PASS. translation_check 0 errors, build and validate pass (0 indexable). All four overlays marked reviewed.

- Translation review, hu and ro, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-7 (b89e4f21), by a reviewer who neither translated nor prechecked these overlays. Every string was proofread against the English. hu: 11 fixes (1 booking-critical: SeaOman "should be booked at least 15 hours ahead" had become "érdemes", now "le kell foglalni"; German "Stand" translated in 6 sources; the insurance sentence in sections[8].paragraphs[0] clarified; 3 source labels aligned). ro: 6 fixes (2 booking-critical: Canada's Egypt cell "50 km de la" now "o rază de 50 km de granița cu Libia"; the Mujib 18+ "fără ele" now "fără aceste trasee"; "at short notice" calque "cu puțin timp înainte" now "fără preaviz" / "cu preaviz scurt" in 4 strings). Residual samples, all 83 long strings per language: hu seed 29120213 0/83, ro seed 29120214 0/83, 0 booking-critical, PASS. Statuses set to `reviewed` for hu and ro (4 files). translation_check 0 ERROR; build and validate pass, 0 indexable.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex independent re-audit fixes

Claude checked each Oman finding of Codex's re-audit (pinned 5bdb8c9e) against the primary pages on 2026-11-29 and fixed the English only (`content/oman/en/`). Overlays were not edited; every changed string needs a translation update.
- E-visa (high, real): `entry-oman` sections[2] now sends unlisted passports to the ROP eligibility wizard first (a sponsored visa may be the only option). It also says the multiple-entry visa allows only a month per stay, and that a stay of more than 30 days needs an extension in Oman (gov.om: 10 days OMR 5, 30 days OMR 20). FAQ 6 of `oman-7-days` and `oman-10-days` was aligned.
- Canada X-marker (high, real): `entry-oman` sections[1] p2 adds Canada's X-in-sex-field refusal warning and its Israeli-stamp refusals.
- Cash threshold (high, real): "OMR 6,000 or more" in `entry-oman` (answer, sections[3], FAQ 5) and `money-oman` sections[5]. The customs form and the gov.om service both include the threshold itself.
- Night drive after the Ras al Jinz walk (high, real): `oman-7-days` night 6 and `oman-10-days` night 7 now sleep at the reserve. The hotelBases entry was replaced in place and the budgets recomputed (7 days OMR 535 for two; 10 days OMR 839 for two). Sur is now the fallback, with Germany's advice against driving outside Muscat in darkness, in `sur-and-ras-al-jinz`, `first-trip-oman`, `oman-trip-cost` (totals unchanged, caveat added) and `where-to-stay-oman`.
- Salalah stay box (high, partly in English): `festivals-and-events-oman` now has France's Salalah advice and Canada's countrywide advice in its answer and base, ahead of the box, and in sections[3] and FAQ 6. Removing the box needs `site/stay-boxes.json` (proposal in `.work/reaudit/oman-shared.md`).
- Viator 307325P5 on day 4 (medium, real): the offer starts and ends in Muscat. It moved to section 2 of `oman-7-days` with an honest fit.
- Jebel Shams by ordinary car (medium, real): `first-trip-oman`, `transport-oman` and `oman-7-days` FAQ 2 now say Jebel Shams Resort recommends a 4x4 or high-clearance car for the steep last pass. No legal 4x4 rule is claimed.
- Hub copy names only the 7- and 10-day routes (low, real): `content/oman/country.json` is outside `en/`, so this is a proposal in `oman-shared.md`.
- Open point, National Museum Friday hours: the museum's FAQ gives 14:00-18:00 on Fridays, so `muscat` now warns against a Friday morning visit.
- Left open: the Mwasalat route 202 timetable and fare (mwasalat.om unreachable); the overlap in the Ras al Jinz age bands at 12 (the operator's own wording, kept).
- Open: `first-trip-oman` section 6 still quotes `oman-trip-cost`'s mid-range of OMR 275 a head, which prices a Sur hotel. The seven-day route is now about OMR 268.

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
