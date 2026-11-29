# UAE edition log

- Stage: english-drafted (2026-11-28)
- Branch: claude/project-thread-2cf5sj (draft PR #6)
- Articles: 21 (docs/uae-plan.md), all `review.status: drafted`, no factCheckedOn.
- Country state: hidden. Site: noindex.
- Gate: edition_lint 0 errors, 2 warnings (official names BurJuman, UnionPay); article_check only
  "published without review.factCheckedOn"; generate + validate pass; unit tests pass.
- Next stage: precheck by a separate Claude thread ("Verify English articles for 4 countries"), skill
  menavela-precheck-english; fixes come back as docs/precheck/uae/fix-<slug>.json.
- Blocked domains: u.ae (proxy drop; some pages read via WebFetch), visitdubai.com, burjkhalifa.ae,
  louvreabudhabi.ae, travel.state.gov, gdrfad.gov.ae, mohap.gov.ae (script), etihadrail.ae (script).

## Open items
- No blind editor score (skill section 3) on any guide yet.
- Area maps not built: dubai (city), first-trip-uae / best-time-uae / where-to-stay-uae (regions-uae spec).
- content/uae/routes.json not written. first-trip-uae route map not rendered.
- Budgets without room prices: liwa, fujairah-and-east-coast, abu-dhabi, al-ain, uae-7-days, uae-10-days,
  first-trip-uae; dubai is mid-range only. Dated booking-site rates for named hotels are allowed (rules).
- Etihad Rail wording differs between guides (fares AED 39/109 vs 55/120; Al Dhafra dates). Align.
- Advisory claims to confirm: Germany against non-essential travel, Australia "reconsider" (entry, health).
- Closures from news only: Museum of the Future galleries, Burj Al Arab (dubai).
- festivals-and-events-uae needs re-tensing after January 2027.

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk`, precheck commit on top of the writer head
  96b4571 of `claude/project-thread-2cf5sj`. Next: the independent review, then merge.
- Guides checked: all 21. Ledger `docs/precheck/uae/english-claims.json`: 1,478 live claims (ok 1,225, general 241,
  unverifiable 12) plus 387 resolved (fixed 314, softened 58, removed 15; 44 of them reconstructed by the sweep
  without quotes, marked so in their notes). `claims.py check uae`: 0 problems. edition_lint 0/0/0.
- Two rounds per guide (claims against official pages with quotes; reader-voice rewrite with one idea per sentence
  and a second verdict pass), then a consistency sweep over all 21. Each guide's review.notes has a "Prechecked by
  Claude (Opus) on 2026-11-28" line with its own open items.
- Sweep decisions: one advisory paragraph (owner health-and-safety-uae; Australia's WebFetch-only "reconsider" cut);
  Etihad Rail Abu Dhabi–Fujairah from 30 Jun 2026, Dubai from 30 Sep 2026, "from AED 39 Comfort / AED 109 Premium
  across the network"; no Louvre adult price anywhere (official site 403); Grand Mosque AED 10 for visitors from
  outside the UAE, open to 20:30 with last entry 20:00 (FAQ and opening-hours pages; the visiting-hours page says
  21:00 / 20:30 — reviewer to decide); cash rule AED 60,000 per traveller aged 18+; RAKTA RAK–Abu Dhabi AED 50;
  budgets owned by uae-trip-cost (AED 1,830 / 2,890 / 6,020 per person; 260 / 410 / 860 a day); destination guides
  carry areas only (named hotels removed from sharjah, liwa, hatta, ras-al-khaimah, fujairah).
- Sample: seed 4127, 40 `ok` claims rechecked by a fresh worker: 39 agree, 1 miss (Sandy Beach day pass holiday price
  existed only in page code; cut). One caveat (Dubai abra AED 1 is the Bur Dubai station route) fixed.
- Open for the reviewer / Yuki: Sandy Beach Hotel still named in fujairah as the only Snoopy Island day-pass venue
  (scope call); Sharjah food box has four items at Arabian Tea House (max two per business); RAK bus "hourly"
  (tourism board) vs "19 trips a day" (RAKTA news); abaya loan rests on The National; KAYAK rates are snapshots for
  default dates; 10 hotel street addresses area-level only (marriott.com, rixos.com no text); area maps and the
  first-trip route map not built; Viator offers not opened.

## Maps and routes (2026-11-28, writer)
- Region map (first-trip, best-time, where-to-stay) and Dubai area map built from OSM; routes.json written.
  Staged in docs/research/uae-staged/ until publication because validate.py rejects them for hidden guides
  (see its README). Dubai background site/geo/cities/dubai.json; specs in docs/research/area-maps/.

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 21 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). The UAE stays **hidden** (noindex, not in
  the sitemap); publishing is a separate step (`menavela-publish`). Translations start from the commit that merges
  this review into `main`.
- Process (skill `menavela-review-english`): independent audit and sample; offer check (8 offers removed, 5
  reworded, new ones only with a search snippet tying code to title); two photo checks; five blind editors writing a
  numbered contract per guide; fix packets; a consistency sync (62 strings; trip-cost "from about" AED 3,610 / 5,750
  / 12,040 for two); photo fixes (17 items, 7 replaced); fresh checklist checkers; a second and last fix round.
  `claims.py check uae`: 0 problems.
- Key fixes: Dubai-Abu Dhabi buses E101 AED 25 each way, E100 AED 30 from Dubai and AED 25 back; Dubai-RAK about
  2-2.5 h, RAK buses hourly from 07:30; Al Ain Main Bus Station naming; Qasr Al Hosn AED 31.5; desert evening from
  AED 795 per adult (Platinum Heritage) priced into the Dubai and first-trip totals; RAK tourism fee AED 15 (u.ae);
  7-day plan leads with its own total (about AED 6,940 for two); trip-cost day 6 is the Louvre and Qasr Al Watan.
- OPEN-OK (no readable official page; the text gives the reader a step): Louvre and Zayed National Museum prices
  (403), Qasr Al Watan hours (JavaScript), bus frequencies and last buses (S'hail app), Etihad Rail fares to Liwa,
  visa-on-arrival nationality list (u.ae unreadable), Grand Prix ticket prices, Fujairah taxi fares.
- Open polish items: Yas parks, Abrahamic Family House and mangroves; chebab, souk hours and size, Al Ain shuttle and
  food places; sea temperatures; Oman exit fee from the UAE side; Abu Dhabi New Year fireworks and Al Dhafra visitor
  details; Dibba/Masafi and an all-year east-coast dish; Hatta lodge rate, food places and honey centre fee; drinking
  water and pharmacies; Liwa road distance; tip amounts; Salik price (Cloudflare); AUH airport bus and DXB-Downtown
  time; a named hammour place; Al Mrzab menu, where residents eat, Friday brunch; trip-cost dinner bases and the data
  pack; where-to-stay rate bands that differ.
- Dated items to refresh before translation is published: Liwa stations opening 30 November, Grand Prix 4-6
  December, the 2-3 December holiday, the New Year plans and the Dubai World Cup early-bird tickets until 31 December
  are written as future events and become past tense after those dates. Eid al-Fitr 2027 (about 8-11 March) is an
  expectation; the UAE has not announced it.
- For Yuki: Viator offers were confirmed by search snippets only; hotel rates are dated KAYAK snapshots; Rove's own
  page prints "AED 10 Tourism Dirham" for all four hotels, including Al Marjan in RAK, while u.ae gives RAK AED 15
  (the guides use AED 15); dubai-3 and uae-trip-cost-4 are public-domain photos that Commons tags {{NoFoP-UAE}} (no
  freedom of panorama for buildings in the UAE): keep or replace is your call.
- Scratch (not committed): `.work/review/uae/`.
- Follow-up (2026-11-28, after the review commit): (1) Photos whose Commons page carries {{NoFoP-UAE}} are replaced
  (decision: safe side): dubai-3 -> dubai-9 (Deira dhow wharf, CC BY-SA 4.0, Iwona Rege), uae-trip-cost-4 ->
  uae-trip-cost-5 (Abu Dhabi taxi, CC BY-SA 4.0, Aravind Sivaraj), where-to-stay-uae-3 -> where-to-stay-uae-7 (sea off
  JBR beach, CC BY 2.0, Guilhem Vellut). A scan of all 634 photos of the six countries found no other NoFoP tag.
  (2) PR #6 review: uae-10-days no longer sends readers to the Al Ain Palace Museum (closed for renovation since
  1 July 2024; Qasr Al Muwaiji instead), and Qasr Al Hosn (AED 31.5 per adult) is now in the sights subtotals.
  New totals: trip-cost from about AED 3,680 / 5,820 / 12,110 for two; 10 days about AED 9,950 for two; 7 days about
  AED 7,010 for two; first-trip per day 260 / 420 / 870.

## Translation (Claude, 2026-11-28)

- Stage: **translated** (14 languages: de fr it es sv nl da no fi pl pt cs hu ro). Source: English as merged in PR #6
  (from 2e5d008; strings changed in f362da3 re-extracted with `translation_batch.py extract uae <lang> --since 2e5d008`).
  Written in bulk by stable IDs with `tools/translation_batch.py`, by Claude workers. No machine-translation service.
- 22 overlays per language (21 guides + country.json), all `status: translated`. Nothing is marked reviewed or published.

## Translation precheck (Claude, 2026-11-28)

- Stage: **translation-prechecked**. Skill menavela-precheck-translation. Branch `claude/project-thread-2cf5sj`, PR #11.
- Mechanical checks: `translation_check.py uae <lang>` 0 errors in all 14 languages. `translation_numbers.py` for all
  14 languages finds 0 strings left to convert. `translation_qa.py lang` flags 124 strings, all checked by sample and
  false positives (name- and address-heavy source notes); `dup` flags 14 identical strings (place lists, a caption).
  generate + validate pass (462 pages, 0 indexable); unit tests pass (320).
- Full fidelity review: every string in every language (about 3,100 per language), read against the English by fresh
  workers in 4 groups (G1 itineraries/cost/festivals/solo; G2 dubai/first-trip/sharjah/entry/best-time/money;
  G3 al-ain/hatta/liwa/transport/where-to-stay; G4 abu-dhabi/ras-al-khaimah/fujairah/health/food/country), then one
  term-unification pass per language and four cross-language sweeps of the hard sentences.
- Residual sample: 150 long strings per language (`translation_sample.py uae <lang> 150 <seed>`); pass = at most 5 real
  errors and at most 1 booking-critical. Every error found was fixed, together with the same phrase elsewhere.

| Lang | Full-read fixes (strings) | Booking-critical | Sample seed | Sample errors / booking | Result |
|---|---|---|---|---|---|
| de | 125 | 9 | 4711 | 1 / 0 | PASS |
| fr | 63 | 9 | 4713 | 0 / 0 | PASS |
| it | 91 | 5 | 4712 | 0 / 0 | PASS |
| es | 248 | 5 | 4714 | 3 / 0 | PASS |
| sv | 255 (incl. full re-review) | 16 | 4716, then 4725 | 9 / 0, then 4 / 0 | FAIL, then PASS |
| nl | 58 | 5 | 4715 | 3 / 0 | PASS |
| da | 113 | 10 | 4717 | 4 / 0 | PASS |
| no | 110 | 13 | 4718 | 4 / 0 | PASS |
| fi | 111 | 10 | 4721 | 5 / 0 | PASS |
| pl | 101 | 9 | 4719 | 3 / 0 | PASS |
| pt | 87 | 10 | 4720 | 5 / 0 | PASS |
| cs | 114 | 16 | 4722 | 4 / 0 | PASS |
| hu | 133 | 18 | 4724 | 2 / 0 | PASS |
| ro | 140 | 7 | 4723 | 3 / 1 | PASS |

Fix counts include name unifications found in the same read; unify passes and sweeps are on top.

- Misreadings found in many languages (now checked in all 14): "by" deadlines read as plain times; "Sunday race night"
  as an evening; "two in Abu Dhabi" (nights) as days; "before" a list of fees (= excluding); At the Top hours hung on
  level 148; "drink" in public without alcohol; "the Gulf" given Persian/Arabian; "plus the distance" (per-km fare);
  "stay for sunset" as until sunset; heatstroke as sunstroke; "walk up the creek" as upstream; "at short notice" as
  soon; seafood as shellfish only; women's taxis and metro cabins; "Its heritage abra" (RTA); "the place to book first".
  The full list is in `.work/qa/uae/HARD-SENTENCES.md` (not committed).
- Decisions taken (reviewer to confirm): fi keeps "Persianlahti" and sv "Persiska viken" for "the Gulf" (no neutral
  short form); the other languages use a neutral form (Golf/Golfe/Zatoka/Záliv/Öböl/Gulfen). Place names follow the
  English spelling with local endings in hu; cs declines Al Ajn as "do Al Ajnu"; Fujairah's own Sheikh Zayed Mosque is
  kept apart from the Abu Dhabi Grand Mosque in every language.
- For the reviewer: sv failed its first sample and passed the second narrowly (7 if unnatural wording is counted);
  cs passed with 4, but 5 more rows had valid spelling variants (now unified), so a second cs sample would be prudent;
  fi and pt passed at exactly 5.
- For the English owner (not changed in the translations' source):
  - ras-al-khaimah sources[1].supports gives Jais Flight minimum height 130 cm; the body, FAQ and sources[4] say 122 cm.
  - "Jebel Hafit" and "Jebel Hafeet" are mixed in the English (the translations use Hafeet except in official names).
  - German "Stand 28 November 2026:" sits in English source notes (fujairah-and-east-coast sources[18],
    health-and-safety-uae sources[2], ras-al-khaimah sources[25], first-trip-uae sources[30]); should be "As of".
- Tooling note: re-running `translation_batch.py apply` wipes keywords added directly to the uae-7-days / uae-10-days
  overlays; re-add them after any re-apply.
- Next stage: menavela-review-translation by an agent that did not translate or precheck. uae stays hidden.


## Translation review (Claude, 2026-11-28)

- Stage: **translation-reviewed** (skill `menavela-review-translation`, step 0b). Reviewer: a separate Claude thread that
  neither translated nor prechecked. All overlays marked `reviewed`; the country stays **hidden**, site noindex.
- Mechanical: `translation_check.py uae` 0 errors in every language (before and after the fixes); generate + validate pass
  (1981 pages, 0 indexable); unit tests 320 OK.
- Residual sample: 150 long strings per language with new seeds (31128301-31128314, de..ro in site order), by fresh
  workers. Acceptance: at most 5 real errors and at most 1 booking-critical. Every error found was fixed and grepped.
- Danish failed the first sample (2 booking-critical rows: "a return" read as the journey back). Two fresh workers re-read every Danish string (19 fixes, 4 booking-critical: the Fujairah day passes written as bare "pas" = passport, "book first around National Day" read as "not until"), then a new sample passed.
- Cross-language sweeps (all six countries, every language, by fresh workers) of the sentences misread somewhere in the
  samples: governments' / advisories' "lines" and "draw the line(s)" rendered as national borders (the most common
  error, in nearly every language); "return" fares read as the way back (da, pl, de, fi); a named pass written as the
  word for passport (de da no sv nl fi cs); "plan visits around the prayer times" turned into "outside/avoid" (Turkey,
  most languages); "per seat"; "for two sharing" per-person costs read as a total for two (oman-trip-cost, several
  languages); "book X first around [holiday]" read as "not until"; Giza "tickets are for one date".
- Strings changed in this review (sample fixes + sweeps + full re-reviews), per language: see the last column.

| Lang | Sample seed | Errors / booking-critical | Result | Strings changed |
|---|---|---|---|---|
| de | 31128301 | 0 / 0 | PASS | 8 |
| fr | 31128302 | 0 / 0 | PASS | 0 |
| it | 31128303 | 1 / 0 | PASS | 4 |
| es | 31128304 | 0 / 0 | PASS | 4 |
| sv | 31128305 | 0 / 0 | PASS | 7 |
| nl | 31128306 | 0 / 0 | PASS | 7 |
| da | 31128307 | 3 / 2 | FAIL; full re-review of every string, then 31129307: 1/150, 0 -> PASS | 26 |
| no | 31128308 | 1 / 0 | PASS | 6 |
| fi | 31128309 | 0 / 0 | PASS | 24 |
| pl | 31128310 | 0 / 0 | PASS | 7 |
| pt | 31128311 | 0 / 0 | PASS | 3 |
| cs | 31128312 | 0 / 0 | PASS | 2 |
| hu | 31128313 | 3 / 0 | PASS | 6 |
| ro | 31128314 | 0 / 0 | PASS | 3 |


## Cross-country and theme guides (English drafted) (2026-11-28)

- Stage: **drafted** (skill `menavela-write-english`, brief `.work/cross-brief.md`). Three new English guides, registry
  status `drafted`, `review.status: "drafted"`, no `factCheckedOn`; not translated, not published; uae stays hidden.
- Slugs:
  - `uae-and-oman-10-days` (itineraries): Dubai 3, Abu Dhabi 2, fly AUH–MCT on day 6, Muscat 2, Nizwa 2 with Jebel Shams,
    home from MCT. Route map `content/uae/routemaps/uae-and-oman-10-days.json` (checked as PNG in en, pl, de).
    Hotels: XVA Art Hotel, Al Ain Palace Hotel, Crowne Plaza Muscat and Golden Tulip Nizwa (the last two with
    `"country": "oman"`). Budget: about AED 7,290 + OMR 365 + two one-way flights = about USD 3,210 for two.
  - `dubai-stopover` (planning): by length of stop (under about 6 hours airside, 6–10 hours one area, 1 night, 2 nights),
    visa on arrival and transit visas, metro and taxi by terminal, left-luggage fees, costs for two.
  - `day-trips-from-dubai` (planning): Abu Dhabi, Sharjah, Hatta, the desert, Al Ain, the east coast, Ras Al Khaimah;
    Liwa, Musandam and Muscat explained as not day trips. No new research: all facts from the reviewed destination guides.
- Gate: `article_check.py` for each slug reports only "published without review.factCheckedOn" (expected for a draft);
  `edition_lint.py uae` 0 errors (1 old warning, abu-dhabi "SeaWorld"); generate + validate pass (1981 pages, 0 indexable).
- **Blind editor score not run**: the writer session could not start a fresh worker. The next stage must score the three
  guides with `briefs/editor.md` and fix to 8.5.
- Open items for the precheck:
  - `dubai-stopover`: the transit-visa figures (48 hours free, 96 hours AED 50, UAE airlines only) come from the UAE
    government portal page, which `tools/readpage.py` could not connect to (no HTTP status); it was read once through the
    session's web-fetch tool. Confirm on the page or cut the paragraph.
  - `dubai-stopover`: no operator journey time from DXB to Downtown or the creek (RTA journey planner reset the connection),
    so no minutes are given; the "about six hours" threshold is the writer's arithmetic from Dubai Airports' three-hour rule.
    Emirates' Dubai Connect is left out (emirates.com did not answer scripted reads). Airport taxi flag fall follows the
    RTA (AED 20 / AED 25 van); Dubai Airports' page says AED 25 (same open item as transport-uae).
  - `uae-and-oman-10-days`: cross-border bus facts rest on Sharjah24 (9 June 2026: route 203 times) and Gulf News
    (10 June 2026: AED 95 fare, AED 35 exit fee); mwasalat.om was not readable. The oman writer's `dubai-to-muscat-overland`
    prints no bus fare; align the two guides at review. Fares are KAYAK snapshots. 81 sources (both countries' canon).
    Crowne Plaza Muscat's district unconfirmed, as in oman-7-days.
  - `day-trips-from-dubai`: no return timetable for E201 or for H02 from Hatta (S'hail app, as in the destination guides);
    the Muscat paragraph links to `oman/entry-oman` only, and can point at `oman/dubai-to-muscat-overland` once that guide
    is merged. No Abu Dhabi or Sharjah photo (buildings; no freedom of panorama).
  - The two planning guides list each other in `related` while both are drafts.
- Blocked or unreadable, never got around: wojhati.rta.ae (connection reset), mwasalat.om, u.ae / beta.government.ae
  (connection dropped in readpage), visitdubai.com (403), emirates.com, flydubai.com, etihad.com, gdrfad.gov.ae (no
  response to scripted reads), sixt.com.
- Photos: 13 approved (5 + 4 + 4), all from Wikimedia Commons, none used by another guide, no NoFoP warning on the file
  pages; subjects are boats, a metro train, market goods and landscapes.
- Offers: reused products already verified in this edition (Viator by search only): Red Dune safari, old-town tour,
  Hatta dam tour, Fujairah snorkelling, and the Half Day Muscat City Tour verified for oman-7-days. No new product.

## Cross-country and theme guides (English reviewed) (2026-11-28)

- Stage: **English reviewed** (skills `menavela-precheck-english` and `menavela-review-english`, brief
  `.work/verify-brief.md`), by an agent that did not write the guides. All three pass and are marked
  `review.status: "published"` with `factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` 2026-11-28 and registry
  status `published`. The UAE stays **hidden**. Not translated, not published.
- Blind editor scores (`briefs/editor.md`): `uae-and-oman-10-days` 8.8, `day-trips-from-dubai` 8.7,
  `dubai-stopover` 8.5.
  - Must cover, itinerary: nights per base and N days = N-1 nights (10 days, 9 nights: 3 + 2 + 2 + 2); the border
    leg with every option, price and who it suits; both entry rules; closing days against the weekday you land;
    a dated budget for two that follows the plan; advisories once, with no leg in a named area. All present.
  - Must cover, stopover: who may leave the airport; hours you really have; left luggage with fees by terminal;
    metro hours and taxi fare; a plan and a cost for each length of stop. Present, except minutes from DXB to the city
    (no operator figure could be read; the reader is sent to the S'hail app).
  - Must cover, day trips: a ranked table with operator, station, time and fare; opening days; which trips need a
    night; return fares added up. All present.
- Claims ledger `docs/precheck/uae/english-claims.json` (extended): 353 claims for the three guides, 249 `ok` with a
  quote from the page, 104 `general` (headings, night arithmetic, budget sums, advice); `claims.py check uae` 0 problems.
  Changed during the check: **8 fixed, 11 softened, 1 removed**. `claims.py verify uae 40 2811`: 32 of 40 quotes found
  by the script; the 8 others are joined quotes from two pages or PDFs (each part was matched on its page when the
  verdict was built).
- Important fixes:
  - Itinerary: cross-border bus now attributed (SRTA's June 2026 timetable as carried by Sharjah24; AED 95 "as Gulf
    News listed it in June 2026"), no journey time, mwasalat.om as the reader step; "none starts in Dubai". Return-fare
    range per route (Abu Dhabi USD 154-275, Dubai USD 184-273). London fares as the pages give them. No-objection
    letter sentence without "days ahead, charged extra". Balcony Walk without the "abandoned stone village". Car hire:
    four 24-hour periods, with a sentence on the fifth day (about OMR 16) if the car comes back later than the pickup
    hour. Per-person table figures AED 3,645 and OMR 183.
  - Stopover: terminals and gates as Dubai Airports' transfers page gives them; Terminal 1 left-luggage location;
    advisory sentence (Germany advises against non-essential travel, the UK does not); section 1 reordered so the list
    follows its lead-in. Transit visas kept: the UAE government portal page was read again (48 hours free, 96 hours
    AED 50, UAE-based airlines only, passport 3 / 6 months, onward ticket, not extendable).
  - Day trips: Hatta season in the answer; Muscat paragraph (flight about 1 h 10 min, no road time); long sentences
    split. Every bus fare and time re-read on RTA's journey planner at midday.
  - All three: one idea per sentence in the passages that carried two or three; offer title of the Red Dune safari
    as the product is named.
- Advisories read today: UK (UAE, Oman: 18 Nov 2026), Germany (UAE, Oman: 28 Nov 2026), France (UAE, Oman: 29 Oct
  2026), Canada (UAE 14 Oct 2026; Oman 6 Aug 2026, avoid non-essential travel). Whole-country advice (Germany on the
  UAE, Canada on Oman) is stated once in each guide. No leg enters Musandam, Salalah, Duqm or the Yemen border.
  Canada's Al Minhad area is bounded by the E611, E66, D63 and E77; the day-trips guide says the Al Ain highway runs
  along its edge.
- Photos: all 13 opened; captions match; licences and authors match Wikimedia Commons (one API request); no NoFoP
  template; none reused in the UAE or Oman editions. Route map opened as PNG with English, German and Polish labels
  (German and Polish rendered from the English article, because no overlay exists yet).
- Offers: five Viator products confirmed by search results only (viator.com returns 403 to scripts and was not
  opened): 168050P3, 91421P55, 106816P10, 45715P1 by product code and title; 323355P1 by code on a reseller listing.
- Consistency: figures agree with the reviewed UAE guides (taxi flag fall AED 20 / AED 25 van as in `transport-uae`;
  Qasr Al Watan AED 65; E101 AED 25) and with Oman's reviewed guides (14 days visa-free, AED 35 exit fee and AED 106
  Orange Card as in `oman/entry-oman`; Grand Mosque 08:30-11:00 Saturday to Thursday, OMR 8; Nizwa 160 km). The bus
  wording does not contradict the draft `oman/dubai-to-muscat-overland` (same three departures, AED 95).
- Hard to translate (for the translator): "open-jaw ticket"; "priced as a multi-city ticket"; "the city starts at its
  fence"; "a thread of green at the bottom"; "no-objection letter"; "day pack"; "flag fall" is not used (the text
  says "the meter starts at").
- Blocked or unreadable, never got around: mwasalat.om; u.ae Tourism Dirham page (did not load today); emirates.com;
  louvreabudhabi.ae (403); viator.com (403); centralbank.ae HTML page (the bank's rates endpoint was read instead).
  beta.government.ae and alshindagha.dubaiculture.gov.ae cannot be reached by `readpage.py` (no HTTP answer) and were
  read with the session fetch tool; the ledger notes say so.
- Open items:
  - For a reader: the stopover gives no minutes from DXB to Downtown or the creek; Emirates' Dubai Connect is not
    mentioned; the Dubai airport hotel's hourly rate is not published.
  - For Yuki: the cross-border bus fare (AED 95) rests on Gulf News, the times on SRTA's announcement; replace both
    from mwasalat.om when it can be read. Airport taxi flag fall: RTA says AED 20, Dubai Airports says AED 25 (the
    edition follows RTA). The itinerary has 83 sources, above the usual 40, because it carries two countries.
    `day-trips-from-dubai` can link `oman/dubai-to-muscat-overland` once that guide is merged. The two planning
    guides list each other in `related`; both are now reviewed.

## Cross-country and theme guides (translation prechecked) (2026-11-28)

### fr, it, es
- Guides: uae-and-oman-10-days, dubai-stopover, day-trips-from-dubai. Checker did not translate them.
- Mechanical: translation_check 0 errors (fr, it, es); qa short/register/dup clean; qa lang flags 2 it source strings
  (sources[38] false positive, sources[65] reused from a reviewed overlay); translation_numbers 0 changes.
- Full read of every new string against the English (reused strings for fit only).
  fr: 5 strings fixed, 0 booking-critical. it: 0. es: 7 strings fixed, 0 booking-critical.
- Patterns: fr "at short notice" as "sans préavis" (now "à bref délai", 3 strings); fr "a short drive" as
  "quelques minutes de route"; es "open-jaw" as "billete abierto" (now "billete open jaw (multidestino)", 4 strings);
  es "take none with you" as "no lleves nada"; es day labels mixed ":" and "—" in one list.
- Residual sample (self-measured, restricted to the three guides, 20 rows each): fr seed 91128121 0/20,
  it seed 91128122 0/20, es seed 91128123 0/20; 0 booking-critical.
- Protected facts verified: transit visas (48 h free, 96 h AED 50, UAE-based airlines only), attributed bus times
  (SRTA June 2026 via Sharjah24) and fare (AED 95 per Gulf News), advisory strengths, mosque names,
  "at the latest" deadlines, 9 nights.

### pt, ro, hu
Full read of every new string (328 strings per language reused verbatim from reviewed overlays, verified by script to have identical English). Fixes: hu 6 strings (1 booking-critical: Germany's Musandam/Yemen-border advice had inherited France's "except for an imperative reason" through an ellipsis; France's wording aligned to the reviewed Oman overlays, "kivéve, ha arra halaszthatatlan ok van"), pt 4 (evening rendered "noite" where it read as an overnight stay; "para o meio dia"), ro 1 (description "bagaje de la AED 35"). `translation_numbers.py`: 0 changes. Register: hu hits are regex noise, all forms Ön. Samples restricted to the three slugs, 20 rows each: pt seed 91128131 0/20, ro seed 91128132 0/20, hu seed 91128133 0/20, 0 booking-critical. Pattern to watch in other languages: an elliptical second clause in the advisory sentence ("France advises against … except for an imperative reason, and Germany against …") passing France's exception on to Germany.

### no, fi, pl, cs
Every new string of the three guides read against the English; reused reviewed strings checked for fit. Fixes: no 3, fi 4, pl 5, cs 5 (17 strings; booking-relevant: cs/pl 'before the early hours' read as 'before morning/dawn'; pl 'Australasian' widened to Oceania; pl description had lost 'east'). Negation warnings read one by one: none real. Sample seeds 91128111 (no), 91128112 (fi), 91128113 (pl), 91128114 (cs), 20 rows each from the three slugs: 0 errors, measured by the checker who made the fixes. Patterns: an ambiguous English time phrase misread in two languages; advisory 'The UK does not' rendered elliptically (cs ungrammatical, fi ambiguous); 4-digit numbers without a space in no; 'for the minimum five days' read as 'at least five days' (no, cs).

### de, nl, sv, da
translation_check 0 errors; translation_numbers 0 strings; every new string read against the English (sources: all new ones; verbatim reuse from reviewed overlays not re-read). 28 strings fixed (de 9, nl 9, sv 5, da 5), 0 booking-critical. Patterns: bare "Pass / pas / pass" for the mosque access pass (reads as passport) -> Zugangspass / toegangspas / inträdespass / adgangskort; nl "in de nacht van vrijdag" without "op zaterdag"; de "Stopp am Tag" for a day stop; nl/da "take nothing with you" for "take none (alcohol)"; da "den gamle Dubai Creek"; doubled words (schnelle Schnellstraße, snelle snelweg). Sample seeds 91128101 (de), 91128102 (nl), 91128103 (sv), 91128104 (da), 20 rows each of 151: 0 real errors, 0 booking-critical (read by the same checker; not independent). Route map of uae-and-oman-10-days opened in de and sv. The guide exists only under content/uae/.
Open for the reviewer: sv "linbana" for zipline follows the reviewed overlays; da/no/fi/cs keep the literal "Australasian".
## Corrections 2026-11-29

English fixes from the region-data checks (plan `.work/region/guide-fixes-plan.md`), applied by Claude on the branch `local-guide-fixes`. Guides changed (3): `best-time-uae`, `festivals-and-events-uae`, `first-trip-uae`. Each has `modifiedAt` 2026-11-29 and a `review.notes` line; the claims ledger was re-extracted and `claims.py check uae` passes.

- **Ramadan 2027.** Every guide now says "expected to begin on or around 8 February 2027" (coordinator's decision, 2026-11-29), in step with the site calendar (Diyanet calculation, 1 Ramadan 1448 = 8 February 2027). This replaces the edition decision of 2026-11-28 for 7 February; Canada's page still says "on or around February 7", and the source notes that quote it are unchanged. Guides: `best-time-uae`, `festivals-and-events-uae`, `first-trip-uae`.
- `festivals-and-events-uae`: Eid al-Fitr holiday corrected to 9 to 11 March after a 29-day Ramadan (9 to 12 March if the month has 30 days; was "8 to 11 March"); Al Dhafra stage at Madinat Zayed given as 3 to 10 December; "this winter" replaced by the year in three strings.
- `best-time-uae`: Grand Prix "early December" changed to "December" (two strings).
- **Translations (2026-11-29).** The changed strings were carried into the 14 overlays of these guides (de fr it es sv nl da no fi pl pt cs hu ro) by one agent per language and checked against the English by a different agent per language, which then marked them `reviewed`; `translation_check.py uae` shows 0 ERROR and every overlay of the country is `reviewed`. Strings the checkers fixed: nl `festivals-and-events-uae` word order; cs `festivals-and-events-uae` "finálovými koly"; fi "klo" before clock times (`best-time-uae`).
- Tool problem found in this round: `translation_batch.py apply` rebuilt each overlay without its top-level `experience` block (Yuki's travel note), so the translated note was lost in six overlays per language; they were restored from HEAD. Fixed in `tools/content_paths.py` (`scalar_entries` and `translated_skeleton` now carry `experience.text` and `experience.alt`; test `tools/test_experience_translation.py`); `claims.py` skips the note. `apply` still leaves out `review` on purpose, so run `--stamp` and, after the independent check, `--mark reviewed`.
- **Photo duplicate (2026-11-28).** `uae-and-oman-10-days-4` used the same Commons file as the February month guide's photo 4 (`content/middle-east`), which keeps it. Replaced in place (same id) by "File:Muttrah-Muscat مطرح، مسقط 30.jpg" (Mostafameraji, CC BY-SA 4.0; no NoFoP template), the Mutrah Corniche with Mutrah Fort; 800 px file opened. English alt and caption in `photos.json`, and the 14 overlays' alt and caption, rewritten for the new photo; `edition_lint.py middle-east` shows no duplicate.

## Cross-country guides: fix round after the translation precheck (2026-11-28)

Branch `x-uae-fix` (from `x-batch2`, with the partial WIP commit of an earlier session cherry-picked). Guides:
`uae-and-oman-10-days`, `dubai-stopover`, `day-trips-from-dubai`. English changed by the WIP commit and checked
here; the changed strings were carried into all 14 overlays by stable IDs (no MT service).

- `dubai-stopover` faqs[2].a: "Terminals 1 and 2 and AED 35" now "at Terminal 1 and at Terminal 2, and AED 35 at
  Terminal 3", so each price reads with its terminal; hu currency check passes (`translation_check.py uae`: 0 ERROR
  in every language).
- `dubai-stopover` desert evening: "fly before the early hours" now "You are back too late to catch a flight that
  leaves the same evening or around midnight"; the meaning read in all 14 languages.
- `uae-and-oman-10-days`: Germany's Musandam advice is a full clause with its own verb (no language inherits
  France's "except for an imperative reason"; read in all 14); return fares printed as KAYAK gives them (USD
  154-275 from Abu Dhabi, USD 184-273 from Dubai) and the cost table's flight for two is USD 272 = 2 x 136 (the
  USD 3,210 total already used 272), consistent in all 14; "Australasian" is "Australian and New Zealand" in the
  answer and FAQ (Oman's Foreign Ministry list names both, read again today; no literal "Australasian" is left in
  any overlay); the no-objection letter is gone (Gulf News states the NOC for borrowed cars only; the sentence now
  says what it states for rental firms, "typically charge higher fees for cross-border travel due to additional
  insurance coverage", read again today with `readpage.py`).
- `day-trips-from-dubai`: "Platinum Heritage's evening safari, one of them" is now "Platinum Heritage is one of the
  approved operators" (DDCR's approved-tours list names it). fi still had "Yksi niistä" and was rewritten.
- Mosque access pass: no/fi/cs already use besøkspass / kulkulupa / propustka in every mosque string of the three
  guides; one bare "pass" (no, `day-trips-from-dubai` sources[33].supports, the hotel's day passes) is now "dagspass".
  The same string in `no/fujairah-and-east-coast` was not touched (outside this round).
- Strings changed per language (WIP commit plus this round): de 8, fr 7, it 7, es 7, sv 8, nl 9, da 9, no 10, fi 9,
  pl 7, pt 9, cs 9, hu 8, ro 9. `translation_numbers.py`: 0 changes.
- English: `review.notes` lines added to the three guides; claims ledger re-extracted, 10 changed sentences given
  verdicts (8 ok with quotes, 2 general: the return-time inference and the cost-table arithmetic);
  `claims.py check uae` 0 problems. Overlays stay `translated` for the independent translation review.

## Translation precheck of the batch-2 guides (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc1-c 859637fa): photo 4 strings from 7ab0b377 correct in pt cs hu ro.
- nl da no fi pl (precheck, x-pc1-b 20444a28): uae-and-oman-10-days photo 4 strings correct in nl da no fi pl.

## Translation precheck of the batch-2 guides, round 2 (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc2-c 396aac84): fix-round strings (9d5550ba/a8f0ad92/b863d349) prechecked in pt cs hu ro: one fix, pt dubai-stopover sections[7].p0 "Uma noite lá" -> "Um serão lá".
- nl da no fi pl (precheck, x-pc2-b 2104fce5): fix-round strings (a8f0ad92, b863d349) correct in nl da no fi pl.
- de fr it es sv (precheck, x-pc2-a 93a9e1a3): fix-round strings correct in de fr it es sv; 3 clarity fixes (de "gegen Mitternacht", comma in the Terminal 2 / AED 35 FAQ in de and sv).

## Area and region maps (Codex, 2026-11-29)

### City area maps (2026-11-29)

- `abu-dhabi`: built and staged in `docs/research/uae-staged/areamaps/`; spec `docs/research/area-maps/abu-dhabi.json`.

## Translation review: batch-2 guides, de cs pl (Claude, 2026-11-29)

Skill menavela-review-translation, step 0b (prechecked). This reviewer did not translate or precheck these strings. Scope: the overlays still `translated` (`uae-and-oman-10-days`, `dubai-stopover`, `day-trips-from-dubai`). Residual sample with `translation_sample.py uae LANG 150 SEED --skip <all other slugs>` (150 of the 151 long strings in the three guides, so close to a full read), with seeds the prechecker did not use (prechecker: 911281xx).

| Lang | Seed | Real errors / booking-critical | Result |
|---|---|---|---|
| de | 5290101 | 1 / 0 | PASS |
| cs | 5290112 | 0 / 0 | PASS |
| pl | 5290110 | 1 / 0 | PASS |

- Fixes: de `dubai-stopover` offers[0].fit "der Stopp am Creek von oben" ("the creek stop above" read as "from above") -> "der oben beschriebene Stopp am Creek"; pl `uae-and-oman-10-days` sections[0].paragraphs[3] "Kanada odradza wszelkie podróże" -> "odradza podróże" (advisory made stronger than the English). Swept the same sentence in no: "Canada fraråder alle reiser" -> "fraråder reiser" (no overlay stays `translated` until its own sample).
- Cross-language: "the creek stop above" read in all 14 (others fine); known patterns swept in the three guides: pl "wszelkie", no "alle" (fixed as above; "fraråder alle reiser dit" for Germany's "at all" is correct), fr/es "inclus", cs "hrad/zámek" (Jabrin "hrad" = castle, correct), hu "panorámateraszszal" (not present).
- Marked `reviewed`: de, cs, pl, three overlays each. `translation_check.py uae` 0 ERROR (de cs pl no); `translation_numbers.py` 0 strings.
- Open: The same three `wszelkie`/`alle` Canada sentences are in reviewed overlays of egypt, jordan, oman and middle-east (pl, no); not touched here (outside scope). English `dubai-stopover` still says Ramadan "around 7 February 2027" (the 2026-11-29 correction set 8 February in other guides); translations match the English; English not changed by this stage.

Remaining 11 languages (same scope and sample method, one separate worker per language; seeds 5290102-5290114 as below):

| Lang | Seed | Real errors / booking-critical | Result |
|---|---|---|---|
| fr | 5290102 | 2 / 0 | PASS |
| it | 5290103 | 3 / 0 | PASS |
| es | 5290104 | 2 / 0 | PASS |
| sv | 5290105 | 3 / 0 | PASS |
| nl | 5290106 | 2 / 0 | PASS |
| da | 5290107 | 3 / 0 | PASS |
| no | 5290108 | 0 / 0 | PASS |
| fi | 5290109 | 2 / 1 | PASS |
| pt | 5290111 | 1 / 0 | PASS |
| hu | 5290113 | 2 / 0 | PASS |
| ro | 5290114 | 0 / 0 | PASS |

- Booking-critical fix: fi `day-trips-from-dubai` Sharjah days "lauantain ja torstain välisenä päivänä" ("on the day between Saturday and Thursday") -> "lauantaista torstaihin". Other sample fixes are in the overlays (fr/it description retranslations, fi grammar, no taxi wording).
- Cross-language sweep in all 14 languages, three guides: (a) `description` compressed until it lost a clause: fr, it, es fixed by the workers; then fr, pt, ro `uae-and-oman-10-days` ("both entry rules": "des deux pays" / "de ambos" / "ale ambelor țări") and pt, hu `dubai-stopover` ("by length": "consoante a duração" / "hossz szerint"); all 50-170 chars. (b) `dubai-stopover` sections[8].paragraphs[0] and [2] "the metro line" = the metro row of the cost table: fr "la ligne du métro" -> "la ligne « métro » du tableau", pt "a linha do metro" -> "a linha do metro na tabela", no "metrolinjen" -> "metroraden (i tabellen)"; the other languages already say row/item (Zeile, voce, partida, rad, rij, række, rivi, wiersz, řádek, sor, rând).
- Also fixed: morocco hu `morocco-10-days` and `morocco-14-days` hotel note "panorámateraszszal" -> "panorámaterasszal" (spelling; overlays keep their status).
- Marked `reviewed`: fr it es sv nl da no fi pt hu ro, three overlays each (33); every uae overlay in all 14 languages is now `reviewed`. `translation_check.py uae` 0 ERROR in all 14 languages; `translation_numbers.py uae` 0 strings; `translation_check.py morocco hu` 0 ERROR. Build and validate: 2251 pages, 0 indexable.

## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 5 strings (it 1, no 4): no "turkist" -> "turkis" (abu-dhabi, ras-al-khaimah, where-to-stay-uae); it fujairah-and-east-coast sources[19] KAYAK "with fees" no longer says taxes. translation_check 0 ERROR; generate + validate pass, 0 indexable.

## Ramadan date in dubai-stopover (2026-11-29)

The post-review sweep found that `dubai-stopover` sections[1].bullets[2] gave the expected start of Ramadan 2027 as "around 7 February", while the guide's own source note, `site/calendar.json` and the other guides say on or around 8 February 2027. Claude changed English to "on or around 8 February 2027" and changed only the day number (7 to 8) in the 14 overlays. Overlay statuses stay `reviewed` because the edit is a single digit. `translation_check.py uae` reports 0 ERROR.

The batch-3 Norwegian precheck found "livvakt" (bodyguard) used for lifeguard. Claude replaced it with "livredder" (16 places) in the reviewed no overlays abu-dhabi, day-trips-from-dubai, health-and-safety-uae, solo-female-travel-uae and where-to-stay-uae; statuses unchanged.

## 2026-11-29 Codex audit fixes (PR #43)

- English fixed from Codex's report-only audit (branch codex/audit @ 7ee540fb): see PR #43 for the list (Türkiye 2027 ticket tariff, Nile cruise and Wadi Rum offers, Egypt visa/digital visa/passport validity, Menkaure rotation, Giza 07:00 or 08:00, Jordan Pass 2 vs 3 nights, residence report, Western Desert exceptions, moved sources). English independently prechecked.
- Overlays: only the changed strings refreshed in 14 languages (translation_batch extract --since 3393b67f), applied on top of PR #40, independently prechecked by agents that did not translate (every changed string read; booking-critical fix: "the pass site" read as passport site in de da sv no fi pl cs pt). translation_check 0 errors; overlays that were reviewed on main marked reviewed again.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex High re-audit fix (medicines)

- Codex's High re-audit (relay ca6ed5f2) found that the guides made advance medicine approval compulsory. The
  Emirates Drug Establishment's own service page (checked 2026-11-29) makes it optional for visitors carrying up to
  three months' supply with a prescription (issued within three months) and a medical report (within a year), both
  stamped by the treating facility; free, 1 working day, UAE PASS login. GOV.UK still says approval is required, so
  the guides now name both and tell readers to apply anyway. The one-month limit and five working days (GOV.UK only)
  were dropped. Guides: entry-uae, health-and-safety-uae, first-trip-uae, uae-and-oman-10-days (EDE source added).
- Overlays: changed strings refreshed in 14 languages (extract --since the publish commit), prechecked by agents
  that did not translate, then marked reviewed and published again.

## 2026-11-29 Codex independent re-audit fixes

English only (content/uae/en); overlays still carry the old wording for the changed strings and need a refresh.
- Emergency care: hospitals' emergency departments must treat whatever the insurance (DoH Abu Dhabi 2019 notice,
  DHA emergency standards 5.13/5.14); the UK's "may be stopped without insurance" now applies to other care.
  health-and-safety-uae, solo-female-travel-uae, first-trip-uae.
- Drink-driving fine: AED 20,000-100,000 (Federal Decree-Law 14/2024 art. 35(1)); AED 30,000-200,000 is the
  drugs clause. health-and-safety-uae.
- Visas: Mexican passports get a multiple-entry visit visa of up to 180 days (dubai.ae, Emirates); Emirates lists
  Australia at 90 days. Minors: the parent-or-guardian rule attributed to Germany, with an airline/authority check.
  Transit visas: government fee vs Emirates' US$10/US$49 (Emirates passengers only, four working days), six months'
  passport validity advised (Emirates, GDRFA). entry-uae, dubai-stopover.
- Medicines (after PR #49): declare on arrival when there is no approval; ordinary prescription medicines up to
  six months (MOHAP service card). entry-uae, health-and-safety-uae, first-trip-uae.
- Louvre Abu Dhabi: galleries close 18:30 Tue-Thu and 20:30 Fri-Sun per the museum (DCT still lists 20:00/22:00),
  with a check-your-date step. Palace in Motion: no show in Ramadan or on Islamic holidays. Grand Mosque: tour
  operator price AED 8, tour 30-60 minutes. abu-dhabi, first-trip-uae, uae-7-days, uae-10-days, uae-and-oman-10-days.
- Khor Fakkan: Sharjah reopened its beaches on 12 November 2026. health-and-safety-uae, day-trips-from-dubai,
  fujairah-and-east-coast. Sharjah: Al Noor Mosque tours Mondays 10:00 (Visit Sharjah FAQ).
- Viator 91421P55: canonical URL (dubai, dubai-stopover, uae-food).
- Photos: abu-dhabi-1 (Grand Mosque), abu-dhabi-2 (Louvre interior) and dubai-6 (Museum of the Future) removed for
  architecture-rights risk; abu-dhabi-6 (mangroves) and abu-dhabi-7 (Corniche beach) added; Abu Dhabi hero is now
  abu-dhabi-4 (Qasr Al Hosn). Still open: abu-dhabi-3 (Qasr Al Watan entrance) and the Dubai skyline shots carry the
  same kind of risk at lower weight.
- Shared-file proposals: .work/reaudit/uae-shared.md (entry-americas UAE cells, entry-table, 12Go button label).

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
