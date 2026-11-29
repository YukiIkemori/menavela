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

## English precheck (Claude, 2026-11-28)

- Stage: **english-prechecked**. Branch `claude/project-thread-gcvzqk`, precheck commit on top of the writer head
  d9a7269 of `claude/project-thread-7c8n5d`. Next: the independent review, then merge.
- Guides checked: all 21. Ledger `docs/precheck/turkey/english-claims.json`: 1,535 live claims (ok 1,204, general 316,
  unverifiable 15) plus 592 resolved (fixed 522, softened 37, removed 33). `claims.py check turkey`: 0 problems.
  edition_lint 0/0/0.
- Two rounds per guide (claims against official pages with quotes; reader-voice rewrite and a second verdict pass),
  then a consistency sweep over all 21. Each guide's review.notes has a "Prechecked by Claude" line with its open items.
- Sweep decisions: one advisory form (short: the warned areas lie in the far south-east along the Syrian and Iraqi
  borders, away from the routes; detailed form in entry, first-trip and the itineraries); Istanbul fares from the
  council decision as reported (named outlet and date); KAYAK rates = median of "nightly with fees" offers; daily food
  levels are trip-cost's labelled estimates; ministry museum and site tickets in euros (ages 8+), Topkapı (National
  Palaces) in lira; Ephesus summer hours per EFS01; Selçuk–Ephesus about 3 km; Kayseri–Izmir: SunExpress flies it and
  Pegasus sells two a week connecting at Sabiha Gökçen (its own route page); İZBAN gaps 60–95 min by day, 120 min late
  evening; Pamukkale Antique Pool separate ticket, no swimming claim; balloon prices depend on the date.
- Sample: seed 3391 failed (37/40: Antique Pool swimming, İZBAN late gap, "tickets in euros"); patterns fixed across
  the edition. New sample seed 3392: 38 agree, 2 miss (Pegasus "non-stop" — its page says flights connect at Sabiha
  Gökçen; Hagia Sophia's own ticket had no official page), both fixed everywhere.
- Open for the reviewer / Yuki: balloon €65 still quoted as the price in first-trip-turkey and turkey-trip-cost (Skyway's
  /flights page starts at €100; date-dependent); TCDD Selçuk–Denizli times rest on a republished copy (TCDD site is
  script-only); Hagia Sophia fee, e-Visa fee and Grand Bazaar hours have no readable official page; Kayseri–Izmir
  wording in cappadocia vs transport now aligned; the writer thread's research note
  (/mnt/project-files/menavela/turkey-gap-research.md: İBB 2027 fare PDF, Istanbulkart limits) to use in the review;
  Viator offers not opened.

## English review (Claude, 2026-11-28)

- Stage: **english-reviewed**. All 21 guides marked reviewed (`review.factCheckedOn`, `photosApprovedOn`,
  `offersCheckedOn` 2026-11-28; `review.status` and registry `published`). Turkey stays **hidden** (noindex, not in
  the sitemap); the next-stops table stays in `docs/turkey-routes-draft.json` until publish. Translations start from
  the commit that merges this review into `main`.
- Process (skill `menavela-review-english`): independent audit and sample (37/40; misses sent to the packets); offer
  check (one replaced, two removed, four retitled, Şişli-only transfer removed); two photo checks; five blind editors
  writing a numbered contract per guide; fix packets (decisions D1-D12); a consistency sync; photo fixes (11
  replaced, the banknote specimen composite removed); fresh checklist checkers; a second and last fix round; a final
  consistency pass. `claims.py check turkey`: 0 problems.
- Key figures: trip-cost TRY 44,300 / 69,400 / 101,000 per person (comfort lowered when the unsourced EUR 40-50
  Selçuk taxi was dropped); 7 days TRY 138,800 for two; 10 days TRY 184,000 for two with Venus Hotel for the
  Pamukkale night; Hagia Sophia: foreign visitors pay EUR 25 for the upper gallery, 09:00-19:30 outside prayer times,
  closed Friday 12:30-14:30; Grand Bazaar 08:30-19:00, closed Sundays and religious holidays; Denizli-Fethiye
  Pamukkale Turizm about 2 h 45, TRY 550; Dalaman taxi cooperative TRY 3,000 to Fethiye; Havabus Kadıköy TRY 300,
  Taksim TRY 485; Australian passports visa-free since 17 April 2026.
- Ephesus hours: the ministry's own pages disagree (EFS01 page 08:00-18:00; brochure 08:00-19:30 summer, 08:30-17:00
  winter). Every guide now says to plan on 08:30-17:00 in winter and 08:00-18:00 otherwise and to check muze.gov.tr.
- OPEN-OK: AntRay fare (contactless card or Antalyakart), Kaş minibuses and Patara (ask at the bus station), Antique
  Pool price and closing time (ask at its desk), TCDD regional trains from İzmir airport (search TCDD), Troy minibus
  fare, House of the Virgin Mary fee, Gallipoli tour price (ask when booking), mixed-cash customs rule (declare it all).
- Open polish items: antalya meals, Düden lines and fee; canakkale flight time; cappadocia Ihlara and underground-city
  distances, Uçhisar fee; entry IST time and e-Visa fee; festivals ticket prices, Republic Day openings, marathon
  closures; fethiye meals, Lycian Way stages, Butterfly Valley; istanbul Bosphorus tour fare (sehirhatlari 403),
  Havaist time, Blue Mosque entry; kas paragliding price, shared Kekova boat, named food places; money Istanbulkart
  for two, tipping; pamukkale airport shuttle, local dishes; transport fast-train stations and fares, Havaş Dalaman;
  turkey-food fish-market ordering, kahvaltı price, an Istanbul food-tour offer.
- Out of scope by edition decision (travel advice): the south-east (US level 3 provinces such as Adana, Mersin,
  Gaziantep, Hatay) and within 10 km of the Syrian and Iraqi borders; no routes via Adana or Mersin airports.
- For Yuki: Viator offers were confirmed by search snippets only; hotel and car rates are dated KAYAK snapshots.
- Scratch (not committed): `.work/review/turkey/`.

## Translation precheck (Claude, 2026-11-28)

- Stage: **translation-prechecked**. 14 languages (de fr it es sv nl da no fi pl pt cs hu ro), 21 overlays each,
  translated from the English review merged as ef76a32 (PR #10). Statuses stay `translated`; Turkey stays hidden.
- Translation: two translators per language by stable ID (`translation_batch.py`), no translation service; numbers
  converted with `translation_numbers.py` (negative decimals in best-time-turkey fixed by hand);
  `translation_check.py turkey <lang>`: 0 errors in every language. Build and validate: 525 pages, 0 indexable.
- Full fidelity review: four fresh workers per language (G1-G4 below) read every string against the English.
  Patterns each worker found went into a shared list that later workers checked; the seven languages reviewed
  before that list was long (sv no da nl pl es de) got a separate pattern sweep. fr and it had a second full review
  (fr's first review was weak; it failed its first sample).
- Groups: G1 where-to-stay, cappadocia, first-trip, antalya, money, solo-female; G2 health-and-safety, ephesus,
  transport, festivals, pamukkale; G3 istanbul, 7-days, canakkale, trip-cost, entry; G4 10-days, fethiye, kas,
  best-time, turkey-food, country.json.
- Sample: 150 of 832 long strings per language, pass = at most 5 real errors and at most 1 booking-critical.

| Lang | Full review fixes G1 / G2 / G3 / G4 (real/booking) | Sweep | Sample (seed: errors/booking) | Result |
| --- | --- | --- | --- | --- |
| de | 30/10, 27/4, 40/4, 21/1 | 9/1 | 6919: 2/0 | PASS |
| fr | 1st 3, 3, 7, 9/1; 2nd 25/8, 14/1, 19/2, 19/3 | - | 5074: 5 (1st); 8452: 0/0 (after 2nd) | PASS |
| it | 1st 9, 7/1, 8/2, 7; 2nd 12/1, 10, 30/1, 15/1 | - | 6249: FAIL (1st); 1221: 2/1 (after 2nd) | PASS |
| es | 17/1, 14/2, 30/4, 12/2 | 30/15 | 2891: 2/0; 8830: 0/0 (after sweep) | PASS |
| sv | 7, 9, 12/1, 7 | 33/9 | 3249: 1; 6602: 4/0 (after sweep) | PASS |
| nl | 16/2, 14/3, 13/1, 21/1 | 27/11 | 4042: 3/0; 7714: 2/0 (after sweep) | PASS |
| da | 13/2, 24/3, 12/2, 26/4 | 48/1 | 3784: 3/1; 9126: 4/1 (after sweep) | PASS |
| no | 23/1, 13, 9/1, 11 | 28/4 | 1508: 3/1 | PASS |
| fi | 24/5, 27/6, 27/4, 32/5 | - | 7316: 4/1 | PASS |
| pl | 12/1, 15/2, 16/1, 34/1 | 18/1 | 1248: 1/0 | PASS |
| pt | 20/1, 26/7, 44/7, 58/7 | - | 5583: 1/0 | PASS |
| cs | 28/2, 26/4, 40/1, 47/2 | - | 2647: 2/0 | PASS |
| hu | 46/2, 27/6, 34/1, 41/4 | - | 4478: 3/0 | PASS |
| ro | 33/2, 28/8, 36/3, 32/11 | - | 3911: 3/0 | PASS |

- Hard sentences (checked in every language): the German advisory "On the Syrian side, Germany names the provinces
  of Şanlıurfa and Mardin" (the provinces are Turkish); Pegasus Kayseri-İzmir flights that "connect at Sabiha
  Gökçen" (passengers change planes); the balloon "cancellation can move" (the flight moves); M11 "full fare" (the
  maximum fare); "TRY 100 minibus to and from Ephesus" (each way); "around the prayer times" (avoid them); "the
  Kayseri shuttles" (airport shuttles); "gateway" (the airport you fly into); "from 13:00 on the eve" (the day
  before); German "Stand 28.11.2026" (local numeric date).
- For the reviewer: some sweeps found many booking-critical errors after a first sample had passed, so es, sv, nl
  and da were sampled again after their sweeps. Source titles keep official names (GoTürkiye, "Türkiye" in the
  Canadian advice title). The fi kas "hammasahven (mercan)" is kept (Sparidae); a sample worker's "meriahven"
  (redfish) was reverted.
- Scratch (not committed): `.work/translations/turkey/`, `.work/qa/turkey/` (fix lists, samples, QUEUE.txt).


## Translation review (Claude, 2026-11-28)

- Stage: **translation-reviewed** (skill `menavela-review-translation`, step 0b). Reviewer: a separate Claude thread that
  neither translated nor prechecked. All overlays marked `reviewed`; the country stays **hidden**, site noindex.
- Mechanical: `translation_check.py turkey` 0 errors in every language (before and after the fixes); generate + validate pass
  (1981 pages, 0 indexable); unit tests 320 OK.
- Residual sample: 150 long strings per language with new seeds (31128501-31128514, de..ro in site order), by fresh
  workers. Acceptance: at most 5 real errors and at most 1 booking-critical. Every error found was fixed and grepped.
- Cross-language sweeps (all six countries, every language, by fresh workers) of the sentences misread somewhere in the
  samples: governments' / advisories' "lines" and "draw the line(s)" rendered as national borders (the most common
  error, in nearly every language); "return" fares read as the way back (da, pl, de, fi); a named pass written as the
  word for passport (de da no sv nl fi cs); "plan visits around the prayer times" turned into "outside/avoid" (Turkey,
  most languages); "per seat"; "for two sharing" per-person costs read as a total for two (oman-trip-cost, several
  languages); "book X first around [holiday]" read as "not until"; Giza "tickets are for one date".
- Strings changed in this review (sample fixes + sweeps + full re-reviews), per language: see the last column.

| Lang | Sample seed | Errors / booking-critical | Result | Strings changed |
|---|---|---|---|---|
| de | 31128501 | 1 / 1 | PASS | 17 |
| fr | 31128502 | 0 / 0 | PASS | 4 |
| it | 31128503 | 0 / 0 | PASS | 3 |
| es | 31128504 | 0 / 0 | PASS | 3 |
| sv | 31128505 | 0 / 0 | PASS | 11 |
| nl | 31128506 | 0 / 0 | PASS | 3 |
| da | 31128507 | 1 / 0 | PASS | 16 |
| no | 31128508 | 2 / 0 | PASS | 19 |
| fi | 31128509 | 0 / 0 | PASS | 10 |
| pl | 31128510 | 0 / 0 | PASS | 5 |
| pt | 31128511 | 1 / 0 | PASS | 4 |
| cs | 31128512 | 1 / 0 | PASS | 3 |
| hu | 31128513 | 0 / 0 | PASS | 5 |
| ro | 31128514 | 0 / 0 | PASS | 4 |


## Cross-country and theme guides (English drafted) (2026-11-28)

- Branch `x32-turkey`. Three new English guides, `review.status: drafted`, registry `drafted`, no `factCheckedOn`,
  not translated; Turkey stays hidden. The 21 reviewed guides were not edited (no links added to them).
- `turkey-14-days` (itineraries): 13 nights = the reviewed ten-day route's first nine days word for word, then
  Fethiye 2, Kaş 2, Antalya 1, home from Antalya (AYT). All coast legs and prices come from the fethiye, kas and
  antalya guides. Budget TRY 256,000 for two (ledger in review.notes). Route map `routemaps/turkey-14-days.json`,
  checked visually. Çanakkale and Troy offered as a swap, not routed.
- `istanbul-stopover` (planning): entry rule for leaving the airport, Turkish Airlines' Touristanbul (6–24 h) and
  Stopover hotel (20 h–7 days) from the airline's own pages, left luggage at IST (prices) and SAW (no price
  published), plans for under 6 h, 8–12 h, one night, two nights, and the SAW differences.
- `day-trips-from-istanbul` (planning): Princes' Islands (TRY 151.23, 1 h 45 from Kabataş), Bosphorus shore
  (Rumeli Hisarı €6, Beylerbeyi TRY 800), Bursa (BUDO 1 h 50 from Kabataş; bus from TRY 729), Edirne (about
  3 h 15 by coach); Troy, Gallipoli, Cappadocia and Ephesus explained as too far for a day.
- Gate: `article_check` reports only "published without review.factCheckedOn" for each (a draft has none);
  `edition_lint turkey` 0 errors (1 old warning in best-time-turkey); generate + validate pass (1981 pages, 0 indexable).
  Photos: 5 + 4 + 5 approved, each converted file looked at.
- Open items:
  - No blind editor score: the writer session had no tool to start a scoring worker. Score all three blind first.
  - Turkish Airlines, Istanbul Airport service pages, yotel.com, the UNESCO pages and the İBB tariff PDF were read
    through a fetch tool that returns a summary with quotes; confirm every figure in a browser.
  - Advisory: turkey-14-days names the US "reconsider travel" provinces (Mersin, Adana, Hatay) to explain why the
    route ends at Antalya; the precheck had removed that sentence from turkey-10-days. Reviewer decides.
  - turkey-14-days: Kaş→Antalya bus facts are the Antalya→Kaş direction's; coast hotel rates are KAYAK medians, not
    May–October quotes; no Kaş or Antalya menu priced; 81 sources (most inherited from turkey-10-days).
  - istanbul-stopover: no M11 or Havaist journey time or M11 hours (no operator page states one); the 8-hour
    minimum is a rule of thumb; no rule stated about airside transit without a visa; no SAW luggage price.
  - day-trips-from-istanbul: islands timetable and Edirne duration rest on third-party copies / a booking site;
    no BUDO fare or timetable (script pages); Mudanya–Bursa time is an estimate; Grand Mosque and Ortaköy
    descriptions have no official source; no Bosphorus bus line numbers.
  - Related links from istanbul, turkey-10-days and canakkale-and-troy to the new guides are for the publish step.
- Blocked or unreadable, never got around: evisa.gov.tr (403), sehirhatlari.istanbul (403), viator.com (403),
  metro.istanbul (no answer), budo.burulas.com.tr price and timetable pages (script), istairport.com transfer guide
  (robots unreadable), tuhim.ibb.gov.tr PDF by curl (connection reset; read by fetch), TCDD (script).
- Scratch (not committed): `.work/x32/`, `.work/photos/`.

## Cross-country and theme guides (English reviewed) (2026-11-28)

- Branch `x32-turkey`. Independent verification of the three new English guides by an agent that did not write
  them (skills `menavela-precheck-english` and `menavela-review-english`, applied to these three slugs only). All
  three are marked reviewed (`review.factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` 2026-11-28;
  `review.status` and registry `published`). Turkey stays **hidden**; nothing is translated or published. The 21
  reviewed guides were not edited.
- Ledger `docs/precheck/turkey/english-claims.json` (`claims.py check turkey`: 0 problems):

| Guide | Claims | ok | general | unverifiable | fixed | softened | removed | Self-score |
|---|---|---|---|---|---|---|---|---|
| turkey-14-days | 188 | 109 | 79 | 0 | 9 | 3 | 0 | 8.5 |
| istanbul-stopover | 89 | 59 | 30 | 0 | 7 | 4 | 1 | 8.5 |
| day-trips-from-istanbul | 59 | 44 | 12 | 3 | 14 | 16 | 2 | 8.5 |

  101 sentences of turkey-14-days are word for word those of turkey-10-days and carry its verdicts. The scores are
  the verifier's own read against `briefs/editor.md`: no separate blind scorer was available in this run.
- Important fixes:
  - istanbul-stopover: Istanbul Airport left luggage to the airport's 2026 tariff (cabin bag TRY 270, large case
    TRY 550; the draft had the 2025 figures TRY 200 and 400); e-Visa sentence to the MFA list; no implied
    airside-transit rule (none is stated: no official page read gives one); the 8-hour minimum, the 4-hour return
    margin and the Sabiha Gökçen hour counts are marked in the text as the guide's own estimates; the canon taxi
    tariff added; unsourced airline share at Sabiha Gökçen and the köfte steer removed.
  - day-trips-from-istanbul: islands timetable reduced to "about 1 h 45 / 1 h 20", attributed to a republished copy
    with a step to read the operator's board (sehirhatlari.istanbul is 403); the Mudanya–Bursa hour removed and the
    Bursa totals rebuilt from sourced times; Edirne time and fare attributed to the booking site obilet with a
    reader step; bus 139's TRY 282.35 said for Üsküdar–Ağva, as the tariff has it; Çanakkale "about 4 hours";
    Rumeli Hisarı season dates in full; Beylerbeyi box office 09:00–17:00 and sea pavilions closed to visitors;
    Ortaköy and Bursa's Grand Mosque described from official pages (Go Türkiye, Kültür Portalı).
  - turkey-14-days: the US "reconsider travel" sentence and source removed (edition decision); the advisory now
    states the UK, Germany, France and Canada pages as read on 2026-11-28 and no stop is in or near a warned area;
    London fares re-read on obilet (the draft's upper Antalya fare left from Gazipaşa) and the totals with the
    flight corrected; Kaş–Antalya bus stated from the Antalya–Kaş direction, said so, with a step to ask at Kaş bus
    station; the budget says its room rates are low-season rates read in late November and that coast rooms cost
    more from June to September; budget arithmetic recomputed (TRY 255,823 for two).
- Pages read through the fetch tool with verbatim quotes (the sites refuse curl/readpage; never got around):
  turkishairlines.com Stopover and Touristanbul, whc.unesco.org (403), the İBB tariff PDF (connection reset). Quotes
  are saved in `.work/precheck/turkey/pages/` and each ledger note says so.
- Advisories read 2026-11-28: UK (all travel within 10 km of the Syrian border; a "regional tensions" notice on
  possible airspace closures), Germany (non-essential travel to the border areas with Syria and Iraq), France
  (border surroundings formally advised against; Hatay, Kilis, Gaziantep, Şanlıurfa, Mardin, Diyarbakır, Batman
  unless essential), Canada (within 10 km of both borders; Hakkari and Şırnak non-essential).
- Photos: 14, each converted file opened, licences confirmed through the Commons API, none reused in the country.
  Route map `routemaps/turkey-14-days.json` rendered and checked. Offers: five reviewed products reused; codes
  tied to titles by search snippets (viator.com 403); the Kekova product only by its title and supplier.
- Gate: `article_check` OK for the three; `edition_lint turkey` 0 errors (1 old warning in best-time-turkey);
  generate + validate pass (1984 pages, 0 indexable); unit tests 320 OK.
- Open items:
  - Pamukkale Turizm's Fethiye–Kaş page showed "about 110 km, about 2 hours" in this read; the reviewed kas and
    fethiye guides (and turkey-14-days, kept consistent) say 111 km and about 2 h 15, read earlier the same day.
  - Kamil Koç's Istanbul–Çanakkale page now reads "usually about 4 hours"; the reviewed guides say "4 hours at the
    quickest". The new guides say "about 4 hours".
  - turkey-14-days: no summer room quotes for Fethiye, Kaş and Antalya (the budget models low-season rooms and says
    so); no Kaş or Antalya menu priced; Kaş departure times unpublished; 78 sources (guideline about 40) because
    days 1–9 carry turkey-10-days' sources; turkey-10-days quotes other London fares from the same obilet page.
  - istanbul-stopover: no Havaist or M11 journey time, frequency or hours; no Sabiha Gökçen luggage price; the UK
    page's regional-tensions notice (airspace closures at short notice) is not mentioned in any Turkey guide.
  - day-trips-from-istanbul: no BUDO fare or timetable, no Bosphorus bus line numbers, no island electric-bus
    fare; Edirne rests on a booking site; the Otogar M1A stop is unverifiable (edition canon).
  - Related links from istanbul, turkey-10-days and canakkale-and-troy to the new guides remain for the publish
    step; `docs/turkey-routes-draft.json` is unchanged.
- Hard sentences for the translation precheck: "the return from Kaş follows the same road"; "the room line models
  the low season"; "these are a booking site's figures, not a coach company's"; "which is our own estimate";
  "ask your airline what the connection itself requires".
- Scratch (not committed): `.work/verify/`, `.work/precheck/turkey/pages/`.

## Cross-country and theme guides (translation prechecked) (2026-11-28)

### de nl sv da no fi pl

- Slugs turkey-14-days, istanbul-stopover, day-trips-from-istanbul. Checkers did not translate them. Statuses stay `translated`.
- English fix: turkey-14-days sections[9].paragraphs[0] "ask at Kaş bus station on day 11 for the morning buses on day 13"
  (modifiedAt unchanged, same day; overlays stay current; string updated in all languages).
- Mechanical: translation_check 0 errors in 14 languages; qa short none; translation_numbers 0 conversions.
- Fidelity read in two passes: a first checker read all new strings of turkey-14-days and istanbul-stopover and the first
  half of day-trips-from-istanbul; two further checkers read the rest of day-trips and the `sources` strings (see below).
- First pass fixes: de 4, nl 6, sv 4, da 6, no 4, fi 6, pl 7 (37 strings; 4 booking-critical: Ephesus minibus TRY 100 is each way, de nl sv da).
- Patterns: each-way fare lost in a new string although the reviewed ten-day string had it; "sea bus" literal in de nl sv da
  (kept, glossed as fast ferry at first use); "Khans Area" as the ruler's title in fi (and ambiguous in pl) -> han;
  bare "utenriksdepartementet" for the Turkish ministry in no; duplicate stopover/layover keywords in no fi pl;
  "left luggage" dropped from descriptions in da no pl (restored).
- Kept: e-Visa forms as in entry-turkey; no "Red Island / Dockyard Island" as in the reviewed fethiye overlay;
  nl/da "airside/landside" with a gloss.
- Route-map stop labels render in English until overlays are published (English fallback).

### fr it es pt ro cs hu

- Mechanical: translation_check.py 0 errors, no stale warnings; translation_qa.py short: none;
  translation_numbers.py: 0 to change; lang hits (it 1, ro 4) are false positives; hu register hits (39)
  are regex false positives, all forms are Ön.
- Full read of every new string (turkey-14-days 95, istanbul-stopover 106, day-trips-from-istanbul 104);
  strings reused verbatim from reviewed guides were glanced at only.
- Fixed 44 strings in 17 overlay files (approx. fr 2, it 5, es 4, pt 13, ro 7, cs 11, hu 4).
- Error patterns: relative day reference ("next morning") where English names day 13 for the Kaş buses
  (pt ro cs hu, booking-critical, fixed in all seven); hu intro meaning reversed; calqued airport jargon in
  pt ("lado ar / lado terra" -> "zona de trânsito / zona pública"); "Khan" kept for han in it es pt cs
  (-> caravanserai word); cs strings retranslated instead of reusing the reviewed wording (6 restored);
  French source title translated in pt ro hu (restored); pt and ro stopover descriptions had dropped
  "left luggage"; cs duplicate keywords.
- Sample: 25 of 132 long strings per language, seeds fr 41128621, it 41128622, es 41128623, pt 41128624,
  ro 41128625, cs 41128626, hu 41128627. 0 errors found. fr and it read fully side by side; es 10 rows side by side;
  for the rest of es and for pt ro cs hu only the reused rows were re-read, the new-string rows having been covered
  in the full read.
- Kept on purpose: "sea bus" as fr "bus de mer", it "autobus del mare", es "autobús marítimo", pt "barco
  rápido", ro "feribot rapid", cs "rychlá loď", hu "gyorshajó"; fr "quartier des khans", ro "Zona
  Hanurilor", hu "Hánok negyede"; hu names Szinán, I. Bajazid, II. Szelim, Justinianus.
- Open for the reviewer: it/es "sea bus" wording; currency position differs by language as in the reviewed
  overlays; it/pt one word for "sightseeing tour" and "panoramic tour"; hu "Isztambuli átszállás" for
  "stopover"; hu "megállók száma" for metro stations.
- English notes (not edited): "Orhan Ghazi" / "Orhan Gazi Park" spelled two ways in
  day-trips-from-istanbul; "Khans Area" and "sea bus" unglossed; "one bus goes there" is ambiguous.

### Second pass, no fi pl

Read the part of `day-trips-from-istanbul` the first checker had not (name, title, searchIntent, keywords, sections[3] to end, FAQs, offers, photos) and the 98 new `sources` strings of the three guides; 159 source strings reused verbatim from reviewed overlays were not re-read. 9 strings fixed (no 5, fi 0, pl 4), 0 booking-critical. Patterns: name spelling drift (no Mehmet/Mehmed), term drift between a source note and the body (no gallerinivået/gallerietasjen), masculine past forms addressed to the reader in pl (2, made neutral as in the reviewed overlays), an over-literal table cell in pl. Residual sample restricted to the three slugs, first 20 rows each: no seed 71128105 0/20, fi seed 71128106 0/20, pl seed 71128107 0/20, 0 booking-critical.
English notes (not edited): "Orhan Ghazi" / "Orhan Gazi Park"; "built between 1396 and 1400 by Orhan Gazi Park" can be misread; "outside holidays" in the cost model is ambiguous; "sorts the Princes' Islands and the Bosphorus shore" is an unclear verb.

### Second pass, de nl sv da

Remaining scope of the three new guides (day-trips-from-istanbul from name to keywords and sections[3] to the end, FAQs, offer, airport, photos; new sources strings of the three guides): 123 new rows per language read against the English by an independent checker; 7 strings fixed (de 0, nl 1, sv 4, da 1 string with 2 edits), none booking-critical. Patterns: sv Mehmet/Mehmed spelling, sv passive 'avråds' with a place as subject, da superlative for a comparative, nl 'per enkele reis' for a flight each way. Residual sample restricted to the three slugs, 20 rows each, seeds 71128101 (de), 71128102 (nl), 71128103 (sv), 71128104 (da): 0 errors, 0 booking-critical in all four.
## Founder travel notes (2026-11-28)

5 guides carry a first-hand note by Yuki Ikemori (`experience`), taken from Yuki's own trip diary (WordPress
export supplied by Yuki) and Yuki's own photos (`<slug>-note.webp`). Nothing in a note is invented; where the diary
was thin the note is short. Old prices are left out unless the price is the point of the story. Notes are dated by
`visited` and describe that visit, not today's rules.
Translated into the 14 languages by one set of workers and checked sentence by sentence by workers that did not
translate them (fixes applied; `translation_check.py` shows no error for `experience`). Overlay statuses and
`sourceModifiedAt` were not changed.

## Corrections 2026-11-29

English fixes from the region-data checks (plan `.work/region/guide-fixes-plan.md`), applied by Claude on the branch `local-guide-fixes`. Guides changed (2): `antalya`, `entry-turkey`. Each has `modifiedAt` 2026-11-29 and a `review.notes` line; the claims ledger was re-extracted and `claims.py check turkey` passes.

- `entry-turkey`: "90 days in any 180-day period" changed to "within a 180-day period", naming the seven EU countries for which the ministry's list gives no period; the 150-day passport rule now carries the exemption for the 21 countries on the ministry's national identity card list (page read 2026-11-29; it no longer redirects), in the answer, section 3 and FAQ 3; source added.
- `antalya`: Aspendos festival "each September" (was "every summer"); source copied from `festivals-and-events-turkey`.
- **Translations (2026-11-29).** The changed strings were carried into the 14 overlays of these guides (de fr it es sv nl da no fi pl pt cs hu ro) by one agent per language and checked against the English by a different agent per language, which then marked them `reviewed`; `translation_check.py turkey` shows 0 ERROR and every overlay of the country is `reviewed`. Strings the checkers fixed: `entry-turkey` wording of the identity-card list in de fr sv nl no pl cs hu ro.
- Tool problem found in this round: `translation_batch.py apply` rebuilt each overlay without its top-level `experience` block (Yuki's travel note), so the translated note was lost in six overlays per language; they were restored from HEAD. Fixed in `tools/content_paths.py` (`scalar_entries` and `translated_skeleton` now carry `experience.text` and `experience.alt`; test `tools/test_experience_translation.py`); `claims.py` skips the note. `apply` still leaves out `review` on purpose, so run `--stamp` and, after the independent check, `--mark reviewed`.
- `entry-turkey`: section 3 calls the passport rule "the 60-day rule" where the answer and FAQ 3 say 150 days. Left as it is: the paragraph before it states the rule as "at least 60 days beyond the end of the stay" (150 days from arrival for a 90-day stay, 90 days for a 30-day e-Visa), so "60-day" is the rule's own number there and "150-day" would be wrong for an e-Visa.
- **Photo duplicate (2026-11-28).** `turkey-14-days-1` (hero) used the same Commons file as the June month guide's photo 3 (`content/middle-east`), which keeps it. Replaced in place (same id) by "File:Sunken City Simena.JPG" (Wusel007, CC BY-SA 3.0 / GFDL; no NoFoP template), the bay and islets off Kaleköy seen from the battlements of Simena castle; 800 px file opened. English alt and caption in `photos.json`, and the 14 overlays' alt and caption, rewritten for the new photo; `edition_lint.py middle-east` shows no duplicate.

## Operator alignment: kas, fethiye, turkey-14-days (2026-11-28)

By Claude (Opus) on `x-turkey-align` (from `x-photo-dupes`), after the `turkish-coast-10-days` verification on
`x-turkey-coast` found three reviewed sentences out of date. Operator pages re-read today (no 403):
Pamukkale Turizm Fethiye–Kaş "yaklaşık 110 kilometre", "yaklaşık olarak 2 Saat", from 460 TL; Batı Antalya Tur
Kaş→Antalya for 5 December 2026: 08:45, 10:15, 12:00, 13:15, 14:45, 15:30, 16:15, 17:00, arriving 4 h 10–4 h 15 later,
485 TRY, "KAŞ MERKEZ KALKIŞ NOKTASI, MERKEZ OTOBÜS DURAĞI"; Vigo Kekova boat 1 April–31 October 2027, 12-island boat
1 May–31 October 2027.

- `kas` (3 sentences): Getting there (Dalaman paragraph), FAQ "Antalya to Kaş" and the Dalaman airport note now say about
  2 hours for the roughly 110 km (was 111 km, 2 h 15). Source line updated.
- `turkey-14-days` (7 sentences in 6 strings): day 11 (about 2 hours, roughly 110 km); day 13 now gives the Kaş departures
  (eight a day, 08:45–17:00, from the central bus stop, about 4 h 15, TRY 485) instead of "Antalya only, ask at Kaş bus
  station"; season and FAQ 3 "November to March", with only the Kekova boat in April (day 10 at Ölüdeniz); the ten-day
  swap line "between November and March"; FAQ 4 ride times. New source: Batı Antalya Tur Kaş–Antalya departures.
- `fethiye`: no sentence carries the Fethiye–Kaş time or the boat season (its Kaş line names no time), so nothing changed.
- Claims: 11 old verdicts set to fixed/removed and moved to `resolved`; 10 new sentences `ok` with quotes;
  `claims.py check turkey` 0 problems.
- Translations: the 13 changed strings (kas 4, turkey-14-days 9, incl. source lines) carried into all 14 overlays by stable
  IDs (`translation_batch.py extract --since`, written by Claude, no MT), local time formats kept; `translation_numbers.py`
  0 changes, `translation_check.py turkey` 0 errors in every language. The 28 changed overlays are `translated`
  (kas was `reviewed`): an independent checker should review the 13 strings per language before they are marked `reviewed`.
- Still open (outside this task): `transport-turkey`'s bus table row and `where-to-go-in-the-middle-east-july` still say
  Fethiye–Kaş about 111 km / 2 h 15 (the July guide also "about 4 hours between Kaş and Antalya"); `kas` FAQ/onward give the
  Antalya→Kaş direction (about 4 hours), which the operator still shows.

## turkish-coast-10-days (English drafted) (2026-11-28)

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

## turkish-coast-10-days (English verified) (2026-11-28)

Independent verification by Claude (Opus; not the writer), skills `menavela-precheck-english` and the review steps of
`menavela-review-english`, on `x-turkey-coast` after merging `main`. `review.status: published` with `factCheckedOn`,
`photosApprovedOn`, `offersCheckedOn` 2026-11-28 (the turkey-14-days shape), registry `published`; not translated,
so only the English page is built; Turkey stays hidden.

- Claims: 145 (ok 79, general 66, 0 unverifiable); `claims.py check turkey` 0 problems. 48 sentences identical to reviewed
  guides kept their verdicts after their quotes were re-found on today's pages; the PDF, form and script pages were opened
  by hand (Ephesus brochure, TÜRKPATENT, DKMP Ek-2, Muttaş 3-40, Kaş brochure, İZBAN timetable form, TCMB). 9 old sentences
  moved to `resolved` (8 fixed, 1 removed).
- Fixes (booking-critical): Fethiye–Kaş "about 2 hours for the roughly 110 km" (Pamukkale Turizm's page today); day 8 from
  Batı Antalya Tur's Kaş–Antalya timetable, which the page now lists (8 departures 08:45–17:00 on 5 December 2026, 4 h 15,
  TRY 485, central bus stop in Kaş; text saved in `.work/precheck/turkey/pages/`); boats "out of season November to March,
  only Kekova in April" (Vigo's Kekova season starts 1 April) in season, section 8 and FAQ 3; FAQ ride times.
  Others: Denizli lunch tied to a midday bus; İZBAN "counted at" TRY 214; KAYAK's August €346 for Yacht Classic removed
  (no longer on the page); Aspendos summer hours sourced (turkishmuseums.com). Budget arithmetic rechecked: TRY 160,787.
- Advisories re-read (UK, Germany Stand 28.11.2026, France, Canada): the paragraph matches. Photos: 4 opened, Commons
  licence and SHA-1 match, no FoP template, no reuse in the 7 ledgers (incl. middle-east). Offers: the four reviewed offers;
  63871P14 tied to its title by search; viator.com not opened (403).
- Blind editor read (briefs/editor.md, by the verifier): 8/10 before fixes; every booking-critical finding fixed.
- Open: the reviewed `kas`, `fethiye` and `turkey-14-days` still say Fethiye–Kaş 111 km / 2 h 15, and `turkey-14-days`
  (and its season line) still says Kaş–Antalya is listed from Antalya only and boats are out of season November to April;
  update them with their translations. Food TRY 2,500 a day rests on restoranim.net ranges (third-party, not per person),
  below the edition's TRY 3,100. Room rates low-season; Turkcell TRY 1,800 campaign ends 31 December 2026; Kaş–Antalya
  times are December's. Polish: no Fethiye dish in the food box; day 9 on your own has no transport line; 63 sources.

## Translation precheck of the batch-2 guides (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc1-c 859637fa): precheck (pt cs hu ro) of turkish-coast-10-days, strings changed by 0426410c in kas and turkey-14-days, photo strings from 7ab0b377. One fix: ro food[0].description "dulci" -> "nepicante". 30 rows/lang: 0 errors.
- de fr it es sv (precheck, x-pc1-a ddc5fe41): precheck de/fr/it/es/sv of turkish-coast-10-days plus strings changed by 0426410c in kas and turkey-14-days and the photo 1 caption: no fixes. Samples (seed 7313, 51/lang) 0 errors.
- nl da no fi pl (precheck, x-pc1-b 20444a28): precheck of turkish-coast-10-days, the 0426410c kas/turkey-14-days deltas and the 7ab0b377 photo 1 strings in nl da no fi pl. 5 fixes (fi 3, pl 1, nl 1). Seeds 7501–7505, pool 9150.

## transport-turkey: Fethiye–Kaş row (2026-11-28)

The bus table row and its source note now give about 110 km and about 2 hours (Pamukkale Turizm page re-read 2026-11-28, as in kas and turkey-14-days), in English and all 14 overlays (numbers and duration unit only). Claims ledger: old table claim moved to resolved as fixed, new one ok.

## Area and region maps (Codex, 2026-11-29)

### City area maps (2026-11-29)

`validate.py` refuses area maps for unpublished guides. While `turkey` is hidden these files wait here.
At publication (skill `menavela-publish`), move `docs/research/turkey-staged/areamaps/*.json` into `content/turkey/areamaps/`.

- [`istanbul`](../research/area-maps/istanbul.json), with OSM background `site/geo/cities/istanbul.json`. Sultanahmet, Sirkeci, Karaköy/Galata, Beyoğlu and Kadıköy. OSM tram stops and ferry terminals were selected from the respective shore and district. A point for the whole Kadıköy fish market could not be verified; nearby individual shops were excluded.
- [`cappadocia`](../research/area-maps/cappadocia.json), with OSM background `site/geo/cities/cappadocia.json`. Göreme, Ürgüp, Uçhisar and Avanos, which the guide names in section 0.

Re-check `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py turkey <slug> en de fi --mobile --out /absolute/path/to/preview`.

### Region maps (2026-11-29)

- `first-trip-turkey`: built and staged in `docs/research/turkey-staged/areamaps/`; spec `docs/research/area-maps/regions-turkey.json`.
- `best-time-turkey`: built and staged in `docs/research/turkey-staged/areamaps/`; spec `docs/research/area-maps/regions-turkey.json`.
- `where-to-stay-turkey`: built and staged in `docs/research/turkey-staged/areamaps/`; spec `docs/research/area-maps/regions-turkey.json`.

## Translation review of the batch-2 guides (2026-11-29)

- Stage: **translation-reviewed** for the overlays that were still `translated`: day-trips-from-istanbul,
  istanbul-stopover, kas, turkey-14-days and turkish-coast-10-days in de fr it es sv nl da no fi pl pt cs hu ro
  (5 x 14 = 70 overlays). Skill `menavela-review-translation`, step 0b; the reviewer and sample workers neither
  translated nor prechecked these strings. Reviewed overlays of other guides were not touched. Country stays hidden.
- Residual sample: 150 of the 228 long strings of those five guides per language, `translation_sample.py turkey LANG
  150 SEED --skip <other slugs>`, seeds 91129401-91129414 (de..ro in site order; not used by the prechecks).
  Acceptance: at most 5 real errors and at most 1 booking-critical.

| Lang | Seed | Errors / booking-critical | Result |
|---|---|---|---|
| de | 91129401 | 0 / 0 | PASS |
| fr | 91129402 | 0 / 0 | PASS |
| it | 91129403 | 0 / 0 | PASS |
| es | 91129404 | 1 / 0 | PASS |
| sv | 91129405 | 1 / 0 | PASS |
| nl | 91129406 | 0 / 0 | PASS |
| da | 91129407 | 1 / 0 | PASS |
| no | 91129408 | 1 / 0 | PASS |
| fi | 91129409 | 3 / 1 | PASS |
| pl | 91129410 | 2 / 0 | PASS |
| pt | 91129411 | 1 / 0 | PASS |
| cs | 91129412 | 2 / 0 | PASS |
| hu | 91129413 | 1 / 0 | PASS |
| ro | 91129414 | 2 / 0 | PASS |

- 32 strings changed in 25 overlay files (sample fixes, the same fix outside the packet, and a few calques
  smoothed). Booking-critical: fi istanbul-stopover s4p0 taxi tariff "voimassa olleen" (a past tariff) ->
  "voimassa olevan" (in force). Patterns: istanbul-stopover `description` had cut "entry rules" to "entry" in
  fr es fi pt ro (all five fixed, 150-170 characters); no "turkist" -> "turkis"; hu Myra -> Müra as in kas and
  turkey-14-days; sv reflexive "med sina lämningar" for Dockyard Island; pl and cs case/construction errors; da/fi
  "Not a good one" calque. Swept: advisory strength (pl "wszelkie", no "alle" render "all but essential" exactly),
  es "incluido(s)/incluida(s)" agreement, hu "panorámaterasz": no errors in these guides.
- Mechanical after the fixes: `translation_check.py turkey` 0 ERROR, every overlay of the country `reviewed`;
  `translation_numbers.py` 0 strings to change; generate + validate pass (2251 pages, 0 indexable); unit tests OK.
- Open (outside scope, reviewed overlays left as they are): the same fixes found by the workers in already reviewed
  guides: no "turkist" in antalya (photo 1 alt), fethiye s1p0, health-and-safety-turkey s5p1 and sources[1],
  transport-turkey (photo 1 alt); sv fethiye s3p0 "med sina lämningar"; fi Topkapı combined ticket without the
  palace in money-turkey s5p1, turkey-trip-cost s2b3 and faqs[3].a, first-trip-turkey s3p0. Fix lists in
  `.work/qa/turkey/sample-{no-91129408,sv-91129405,fi-91129409}.out.json` (not committed).
- Scratch (not committed): `.work/qa/turkey/sample-*-911294*.json`, `.work/rv-turkey/`.

## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 10 strings (fi 4, no 5, sv 1): no "turkist" -> "turkis" (antalya, fethiye, health-and-safety-turkey, transport-turkey); sv fethiye s3p0 Dockyard Island "med lämningarna av ett gammalt varv"; fi money-turkey s5p1, turkey-trip-cost s2b3 + faqs[3].a, first-trip-turkey s3p0: the Topkapı combined ticket now names the palace with the Harem and Hagia Irene. These are the pending rows of the residual samples no-91129408, sv-91129405 and fi-91129409. translation_check 0 ERROR; generate + validate pass, 0 indexable.

## 2026-11-29 Codex audit fixes (PR #43)

- English fixed from Codex's report-only audit (branch codex/audit @ 7ee540fb): see PR #43 for the list (Türkiye 2027 ticket tariff, Nile cruise and Wadi Rum offers, Egypt visa/digital visa/passport validity, Menkaure rotation, Giza 07:00 or 08:00, Jordan Pass 2 vs 3 nights, residence report, Western Desert exceptions, moved sources). English independently prechecked.
- Overlays: only the changed strings refreshed in 14 languages (translation_batch extract --since 3393b67f), applied on top of PR #40, independently prechecked by agents that did not translate (every changed string read; booking-critical fix: "the pass site" read as passport site in de da sv no fi pl cs pt). translation_check 0 errors; overlays that were reviewed on main marked reviewed again.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex independent re-audit fixes

Claude checked each Türkiye finding of Codex's re-audit (run on 5bdb8c9e, before launch) against official pages and fixed the English only (overlays not touched: the changed strings need a translation refresh).
- Entry: 90 days in any 180 is the MFA general rule for every passport (entry-turkey answer, s0, s2, FAQ 0); the e-Visa step sends readers to the nationality list first, with mission-only visas (Nauru, visa.gov.tr) (s1p0, FAQ 1).
- Cash: lira exit threshold TRY 185,000 under Presidential Decision 9595 (HMB consolidated Decision 32), with the stale TRY 25,000 on the customs FAQ named; cash for debts, gifts, donations, dowry or inheritance only through banks (entry-turkey s3p0, FAQ 5; money-turkey s9p0, FAQ 6).
- Stopover: Viator 409763P5 (6-7 h, meets in Sultanahmet) moved from the 8-12 hour section to the one-night section with the product's title; Touristanbul described per tour, arrivals-hall registration 30 minutes ahead, transfer desk information only; airport transit-visa caution; Basilica Cistern current operator (card only, price not readable).
- M11: distance refund only on personalised Istanbulkarts, so the full fare is budgeted (entry-turkey, istanbul, transport-turkey).
- Ministry sites: foreign children aged 8 and under free, visitors pay from 9 (directive Annex 4 no. 10; Dark Church under 8 only); euro prices charged in lira at the previous-day Central Bank rate (antalya, ephesus-and-selcuk). Files: antalya, canakkale-and-troy, cappadocia, day-trips-from-istanbul, fethiye, kas, pamukkale, turkey-14-days, turkish-coast-10-days.
- Itineraries: answers and cost FAQs name the minibus and the optional balloon as extra; the TRY 1,800 SIM flagged as a campaign ending 31 December 2026; Antique Pool swim no longer promised.
- Health and safety: Şanlıurfa and Mardin are Turkish provinces along the Syrian border; yellow-fever certificate conflict (TravelHealthPro vs US State Department) told to the reader; fethiye US advisory source corrected (Level 2, Level 4 within 10 km; no Level 3 provinces).
- Photos: entry-turkey-1, -2 and istanbul-stopover-3 (modern airport interiors) replaced by exteriors entry-turkey-5, -6 and istanbul-stopover-5; entry-turkey hero now entry-turkey-4. Overlay alt/caption for the new ids still to be translated.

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
