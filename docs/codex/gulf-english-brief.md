# Brief for Codex: English editions for Saudi Arabia, Qatar and Bahrain (2026-11-29)

Requested by Yuki (2026-11-29: "Codex has plenty of capacity; let it write Saudi, Qatar and Bahrain").
Written by Claude (thread "Have Codex write Saudi, Qatar, Bahrain"). Claude verifies, fixes and merges.
Repository: `YukiIkemori/menavela`. Read `AGENTS.md` and `CLAUDE.md` first; their rules win over this brief.

You are the **writer** in the basic English workflow (`docs/english-workflow.md`): plan, write, self-check,
hand over, then STOP. You do not review, translate, merge or publish. An independent Claude acceptor checks
every guide afterwards, so record honestly what you could and could not verify.

## 0. Ground rules (non-negotiable)

- Git: push only to `codex/*` branches and open **draft** PRs. Never push to `main`, never merge, never mark a
  PR ready (drafts are not built; Claude starts the one CI run). No force push on a branch Claude has touched.
- All three countries stay `hidden` in `site/country-policy.json`. Do not touch `site/firebase.json` (the
  site-wide noindex stays). Nothing is published.
- The full-sweep audit (`codex/audit`) is stopped (2026-11-29); Claude threads fix its findings. Do not mix
  audit work into these branches, and do not edit the six existing countries' guides.
- Effort: **high** (writing is the most expensive stage to get wrong).
- No invented prices, timetables, opening hours, entry rules, visits, reviews or ratings. A blocked page
  (403, bot wall, TLS) is not read: never get around it; use another official page or drop the claim.
- AsiaVela (`YukiIkemori/mononippon`, `asiavela/`) is reference only. Never write there.
- Small decisions: take the safe, conservative option yourself and record it in the edition log. Ask (via
  dots) only when a step would change the goal.
- Commit size: at most ~30 new non-content files and 2 MB of scratch-derived summaries per commit; scratch
  work goes in `.work/` (git-ignored). Photos and article JSON are content and are fine.

## 1. Read first (in this order)

1. `AGENTS.md`, `CLAUDE.md` (Non-negotiables, Layout, Environment notes).
2. `.claude/skills/menavela-write-english/SKILL.md` — follow it step by step. Its Malaysia model paths do not
   exist here: use the MenaVela models in point 5 instead.
3. `docs/english-edition-rules.md` — all of it; sections 1-12, 14, 15 and the finish gate are mandatory.
   Pay special attention to §7 (itineraries: N days = N-1 nights everywhere; route maps), §9 (hotel, food,
   offers, generated boxes), §10 (photos), §14 (reader voice, all-in budgets).
4. `docs/english-workflow.md` §1 (what the writer hands over).
5. Models — reviewed MenaVela editions, same JSON schema:
   - Gulf-closest: `content/uae/` (24 guides incl. `dubai-stopover`, `day-trips-from-dubai`) and
     `content/oman/` (21 guides). Plans/briefs: `docs/uae-plan.md`, `docs/oman-plan.md`,
     `docs/oman-writing-brief.md`, `docs/jordan-writing-brief.md` (advisory wording pattern).
   - One per kind: `content/oman/en/muscat.json` (destination), `content/oman/en/first-trip-oman.json`
     (planning), `content/oman/en/oman-7-days.json` + `content/oman/routemaps/oman-7-days.json` (itinerary),
     `content/oman/en/where-to-stay-oman.json` (named hotels), `content/oman/en/oman-trip-cost.json` (budget),
     `content/uae/en/solo-female-travel-uae.json`, `content/uae/en/dubai-stopover.json`.
   - Edition logs: `docs/editions/oman.md`, `docs/editions/uae.md` (what reviewers found; avoid those errors).
   - Claims ledger format: `docs/precheck/oman/english-claims.json` and `python3 tools/claims.py --help`.
   Never copy facts from a model: it gives shape only.

## 2. Slugs, scaffolding (PR 1, small, first)

Country slugs (final; never change once public): **`saudi-arabia`**, **`qatar`**, **`bahrain`**.
Branch `codex/gulf-scaffold` from current `main`, draft PR "Add Saudi Arabia, Qatar and Bahrain as hidden
countries". It must contain only what the build needs to know the three countries exist, and the build and
validate must pass with them hidden and empty of guides (or with a registry but no guides yet):

- `site/generate.py`: `COUNTRY_ISO` += `'saudi-arabia': 'SA', 'qatar': 'QA', 'bahrain': 'BH'`; `SLUGS`
  **appended at the end** in that order (card colours follow the order; never reorder existing ones).
- `site/routemap.py` `ISO` += `SAU`, `QAT`, `BHR`.
- `tools/validate.py` `GEO` += map bounds (lon_min, lon_max, lat_min, lat_max), e.g. Saudi Arabia
  ~(34.4, 55.8, 16.3, 32.2), Qatar ~(50.7, 51.7, 24.4, 26.2), Bahrain ~(50.3, 50.9, 25.75, 26.35) — confirm
  against Natural Earth, do not trust these numbers.
- `site/geo/land.json`: extend with the three countries via `tools/route_geo.py` (Natural Earth 1:10m,
  public domain), same method as the existing six; keep the file size sane.
- `site/country-policy.json`: the three as `hidden`; add them to the `arabian-peninsula` group in
  `homeRegions` (order: uae, oman, saudi-arabia, qatar, bahrain).
- `tools/translation_currency.json`: SAR (QAR and BHD exist; check their aliases: "riyal", "SR", "QR", "BD").
- `site/stay-boxes.json` `arrival`: `saudi-arabia/riyadh`, `qatar/doha`, `bahrain/manama` (add only when the
  gateway guide exists in the same branch, or the build stops; otherwise add it in the country PR).
- Anything else the generator or validator requires for a hidden country (grep for `'turkey'`/`"turkey"` in
  `site/` and `tools/` to find every per-country table). If a table needs 15-language strings (country
  names, region names, photo captions), write them and list every non-English string you wrote in the PR
  body: Claude has them checked independently before translation.
- `CLAUDE.md` and `AGENTS.md`: country list line -> nine countries (Yuki, 2026-11-29). `STATUS.md`: one line.
- Do **not** add calendar, entry-table, entry-americas, official-sources or alerts rows in PR 1.

Run: `cd site && python3 generate.py --origin https://menavela.com && python3 ../tools/validate.py --origin https://menavela.com`
and `python3 -m unittest discover -s tools -p 'test_*.py'`. Push, tell dots. Claude merges PR 1 quickly; then
merge `main` into your country branches (or branch them from `codex/gulf-scaffold` and merge `main` later).

## 3. The three editions (PRs 2-4, one per country)

Branches `codex/saudi-arabia-english`, `codex/qatar-english`, `codex/bahrain-english`; one draft PR each.
Start with Saudi Arabia (largest). Per country, as the write skill says: `docs/<country>-plan.md`,
`docs/<country>-writing-brief.md` (your own shared facts: entry, money, transport, advisories, with the
owning guide for each fact), `content/<country>/country.json`, `registry.json` (all guides `drafted`),
`en/<slug>.json`, `photos.json`, `routemaps/`, `docs/precheck/<country>/english-claims.json`,
`docs/editions/<country>.md`. No translation overlays. No area maps (validate rejects them for hidden guides).

The plans below are the agreed scope (AsiaVela model: ~20 guides for a big country, scaled down for small
ones). You may merge or drop a guide if the facts cannot support it (say why in the plan); do not add guides
without asking. Every planning guide answers one booking decision; write its must-cover list first.

### Saudi Arabia — 20 guides

| Kind | Slug | Region | Booking decision |
|---|---|---|---|
| planning | first-trip-saudi-arabia | | 7 or 10 days, which cities, fly or train between them, what to book first |
| planning | entry-saudi-arabia | | tourist eVisa / visa on arrival / GCC-resident and transit options, passport validity, customs, Mecca and Medina restrictions for non-Muslims, Umrah is out of scope |
| planning | transport-saudi-arabia | | domestic flights, Haramain high-speed rail (Jeddah–Makkah–Madinah; who may board through Makkah), SAR trains Riyadh–Hail–Qassim and Riyadh–Dammam, Riyadh Metro, car hire, ride-hailing, King Fahd Causeway to Bahrain |
| planning | best-time-saudi-arabia | | months, summer heat, Ramadan, Riyadh Season / AlUla events |
| planning | saudi-arabia-trip-cost | | all-in budget for the recommended 7-day trip |
| planning | where-to-stay-saudi-arabia | | which bases and nights; 3 named hotels per district (rules §9) |
| planning | festivals-and-events-saudi-arabia | | Ramadan, Eids, Founding Day, National Day, Riyadh Season, AlUla events, Formula 1 Jeddah (2027 dates only from organisers) |
| planning | saudi-arabia-food | | kabsa, mandi, jareesh, mutabbaq, Saudi coffee and dates |
| planning | money-saudi-arabia | | SAR, cards and mada, ATMs, VAT, tipping |
| planning | health-and-safety-saudi-arabia | | advisories (section 4 below), heat, driving, laws (alcohol, drugs, dress, photography, LGBT+, public conduct), emergency numbers, insurance |
| planning | solo-female-travel-saudi-arabia | | dress (no abaya requirement for tourists — verify), hotels, ride-hailing, driving, family sections; kind planning, no hotelBases (generated first-nights box) |
| destination | riyadh | central | nights and area, National Museum, Masmak, Diriyah's At-Turaif and Bujairi, Kingdom Centre |
| destination | day-trips-from-riyadh | central | Edge of the World (access rules, 4x4, guided), Ushaiger, Diriyah if not a full guide |
| destination | alula | northwest | Hegra tickets and tours, old town, Elephant Rock, Maraya, flights to AlUla (ULH), where to stay |
| destination | jeddah | west | Al-Balad (UNESCO), Corniche, Red Sea, flights; Makkah is not a stop |
| destination | taif | west | rose season, the mountain road, cable car; reach from Jeddah |
| destination | al-ahsa | east | UNESCO oasis, Jabal Qarah, Hofuf souq; train from Riyadh; Dammam/Khobar as gateway |
| destination | abha-and-asir | south | Rijal Almaa, Habala, Abha — **only if no government in section 4 advises against the area**; otherwise write it advisory-first and do not route it (as Oman's Salalah) |
| itineraries | saudi-arabia-7-days | | 6 nights, e.g. Riyadh 3 (Diriyah, Edge of the World), AlUla 2, Jeddah 1, open-jaw RUH -> JED or round trip |
| itineraries | saudi-arabia-10-days | | 9 nights, e.g. Riyadh 3, Al-Ahsa 1, AlUla 3, Jeddah 2 (+Taif day) |

Gateways: RUH, JED, DMM, ULH. Domestic flights: name only carriers' own schedules (Saudia, flynas, flyadeal).

### Qatar — 13 guides

| Kind | Slug | Booking decision |
|---|---|---|
| planning | first-trip-qatar | stopover or a 3-4 day trip, Doha base, desert day, what to book |
| planning | entry-qatar | visa-free/Hayya/eVisa by nationality, passport validity, customs |
| planning | transport-qatar | Doha Metro and Metrolink, Karwa taxis/buses, ride-hailing, car hire, airport links |
| planning | best-time-qatar | months, heat, Ramadan, events |
| planning | qatar-trip-cost | all-in budget for the 4-day trip |
| planning | where-to-stay-qatar | West Bay, Msheireb/Souq Waqif, The Pearl, Lusail, desert camps; 3 named hotels per district |
| planning | festivals-and-events-qatar | Ramadan, Eids, National Day, Qatar National Sports Day, events (2027 dates only from organisers) |
| planning | qatar-food | machboos, harees, luqaimat, karak, Souq Waqif |
| planning | money-qatar | QAR, cards, ATMs, tipping, prices |
| planning | health-and-safety-qatar | advisories, heat, laws, driving, emergency numbers |
| planning | solo-female-travel-qatar | as Saudi, no hotelBases |
| destination | doha | Museum of Islamic Art, National Museum, Souq Waqif, Msheireb, Katara, Corniche; nights and area |
| destination | doha-stopover | model `uae/dubai-stopover`: transit vs. entry, what fits 8, 24 and 48 hours (no airline stopover prices unless on the airline's page) |
| destination | day-trips-from-doha | Khor Al Adaid / Inland Sea (licensed operators, 4x4), Al Zubarah (UNESCO), Al Khor, Zekreet |
| itineraries | qatar-4-days | 3 nights in Doha (one may be a desert camp) |

(14 with the itinerary; drop `qatar-trip-cost` into `first-trip-qatar` only if the budget cannot be priced.)

### Bahrain — 12 guides

| Kind | Slug | Booking decision |
|---|---|---|
| planning | first-trip-bahrain | weekend, stopover or 3 days; combine with Saudi via the causeway or by air with Qatar |
| planning | entry-bahrain | eVisa/visa on arrival by nationality, passport validity, causeway entry, customs |
| planning | transport-bahrain | buses, taxis, ride-hailing, car hire, airport, King Fahd Causeway (who may drive, insurance, Saudi visa) |
| planning | best-time-bahrain | months, heat, Ramadan, Grand Prix weekend |
| planning | where-to-stay-bahrain | Manama areas (Bab Al Bahrain/souq, Seef, Juffair, Bahrain Bay), Muharraq; 3 named hotels per district |
| planning | festivals-and-events-bahrain | Formula 1 Bahrain Grand Prix (organiser dates), Ramadan, Eids, National Day, Spring of Culture |
| planning | bahrain-food | machboos, muhammar, halwa, Bahraini breakfast |
| planning | money-bahrain | BHD (fils, three decimals), cards, ATMs, VAT, tipping |
| planning | health-and-safety-bahrain | advisories, laws, heat, driving, emergency numbers |
| destination | manama | Bahrain National Museum, Bab Al Bahrain and souq, Al Fateh Mosque (visiting rules), Qal'at al-Bahrain (UNESCO) |
| destination | muharraq | Pearling Path (UNESCO), Shaikh Isa bin Ali House, Bu Maher fort |
| itineraries | bahrain-3-days | 2 nights; Dilmun burial mounds (UNESCO), Tree of Life, Bahrain International Circuit only on event dates |

No separate Bahrain solo-female guide or trip-cost guide: cover women travellers in health-and-safety and the
budget in first-trip (per-day range only, rule 15). Cross-border: one shared sentence about the causeway in
transport-saudi-arabia, entry-bahrain and transport-bahrain; there is no road link between Qatar and Bahrain
(verify the Qatar–Bahrain causeway project status before mentioning it at all).

## 4. Travel advisories: state them clearly, route nothing through a warned area

For each country read, on the day, the official advisory pages of **UK FCDO, US State Department, Germany
(Auswärtiges Amt), France (Diplomatie, Conseils aux voyageurs) and Canada**. Record each with URL, the date on
the page, the date you read it, and a quote, in the ledger and in `docs/<country>-writing-brief.md`. US
travel.state.gov returned 403 to scripts before: if blocked, say so; do not get around it.

- Write one plain shared sentence per country naming what each government advises (like the Jordan
  pattern in `docs/jordan-writing-brief.md`, "Governments differ: ... Read [health and safety](...) and your
  own government's advice before you book."). Put it once in each guide where it changes a booking, and in
  full in health-and-safety.
- **Routing rule (strictest wins):** if any of the five governments advises against all travel, or against
  all but essential / non-essential travel, or "except for an imperative reason", to an area, no itinerary,
  day trip, recommended base or route map goes there or through it. A destination guide for such an area
  may exist only advisory-first and unrouted (Oman's Salalah/Musandam precedent). For Saudi Arabia expect
  the Yemen border areas (Jizan, Najran, parts of Asir) to be warned — check, then apply. If France or
  another government warns about a whole country, say so in the first section of first-trip and
  health-and-safety; do not soften it, and do not refuse to write the edition (Jordan precedent).
- Regional missile/drone risk, airspace closures and border closures: state what the advisories say, with
  their date, plainly; no speculation.
- Laws that change what a traveller does (alcohol, drugs, dress, photography of people and government sites,
  same-sex relationships, unmarried couples, Ramadan daytime eating, social-media posts): one factual
  sentence each from an official or government source, once, where it applies.

## 5. Facts and the claims ledger

- Every checkable sentence goes into `docs/precheck/<country>/english-claims.json` with URL, quote and
  `checkedOn` (format and statuses as in `docs/precheck/oman/english-claims.json`); `python3 tools/claims.py
  check <country>` must report 0 problems. Mark claims you could not verify as such; do not drop them silently.
- Source priority: government / operator / venue official page > official tourism board
  (visitsaudi.com, visitqatar.com, bahrain.com) > reputable press with date > nothing. Booking sites never
  supply stars, addresses, distances or descriptions as facts (a dated rate for a named hotel is allowed,
  labelled as a booking-site rate). Prefer government figures over vendors.
- Facts that change carry `checkedOn` on their source and the section's `asOf` note, never "checked on" in
  the sentence. 2027 dates (Ramadan, Eid, events) only from an official calendar or the organiser; Islamic
  dates are "expected" / "about" unless announced.
- Shared facts: one owner guide each (entry -> entry guide, fares -> transport, budgets -> trip-cost, safety ->
  health-and-safety); others state the minimum with the same wording and link (`[entry](qatar/entry-qatar)`).
- Useful official starting points (verify each, they are not sources until read): Saudi — visitsaudi.com,
  visa.visitsaudi.com / ksavisa.sa, sar.com.sa, hhr.sa, rcrc / riyadh metro, experiencealula.com, sama.gov.sa,
  ncm (weather), the Ministry of Interior. Qatar — visitqatar.com, portal.moi.gov.qa, hayya.qa, qr.com.qa
  (Doha Metro), mowasalat.com (Karwa), qcb.gov.qa, qm.org.qa (Qatar Museums). Bahrain — bahrain.com,
  evisa.gov.bh, kfca.sa (King Fahd Causeway), cbb.gov.bh, culture.gov.bh, bahraingp.com.

## 6. Affiliate slots (rules §9)

- Partners: Stay22, Viator, GetYourGuide, Klook, 12Go only; IDs are already in `site/partners.json` — do not
  touch it. All links `rel="sponsored noopener"`; no `letmeallez.js`.
- Practical (`kind: planning`) guides: no `hotelBases`, `food`, `staySection`, `foodSection`; a `tripNeeds`
  box is allowed with Stay22/Viator items only. Exceptions keeping their own box: `where-to-stay-*` (3 named
  hotels per district: real name, street address, band budget/mid/upper, note, dated rate), food guides
  (`food`), trip-cost guides (one base per stop, `staySection` = last budget level).
- **Solo female travel guides** (`solo-female-travel-saudi-arabia`, `solo-female-travel-qatar`) get the
  generated *first-nights* Stay22 box (Yuki, 29 November 2026) like entry, first-trip, best-time and money
  guides: do not give them `hotelBases`; just make sure `stay-boxes.json` `arrival` names the gateway guide.
- Festival guides: add `site/stay-boxes.json` `events` items only for calendar rows that exist; calendar rows
  for the new countries are a later step (not yours) unless your festival guide needs them to build.
- Destinations and itineraries: `hotelBases` with named hotels (itinerary stops: one hotel each with
  `nights`); "Quick picks" is generated.
- Viator: real products found by web search (viator.com returns 403 to scripts; never get around it), that
  start in or clearly visit the place; `fit` says when a tour starts elsewhere; normalised URL; empty list
  better than a mismatch; Viator is never a fact source.
- Klook (`site/klook.json`): only for tickets Klook sells and the guide tells the reader to buy (e.g. Hegra
  tours, museum passes); never for an official-only product (eVisa). 12Go: probably no routes here; skip
  unless `TWELVEGO_PLACES` covers them.

## 7. Photos (rules §10)

- `MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search <country> <slug> "q1" "q2"`; look at every
  contact sheet; `approve` 4+ real, location-correct, commercially licensed photos per guide (first = bright,
  natural hero), none reused across guides or countries; 1200 px WebP q75 (the tool does this); open every
  converted `-800.webp`. Wikimedia Commons needs a descriptive User-Agent (the tool sets one).
- Licences: CC0, PD, CC BY, CC BY-SA only (no NC/ND, no "fair use"). Record author and licence as the tool does.
- **Freedom of panorama — safe side.** Saudi Arabia, Qatar and Bahrain are likely no-FoP countries (check
  Commons:Freedom_of_panorama for each and record the result in the plan). Any photo whose Commons page carries a
  `{{NoFoP-...}}` template or deletion discussion, or whose main subject is a modern building, sculpture or
  artwork (e.g. Museum of Islamic Art, National Museum of Qatar, Kingdom Centre, Maraya, Bahrain WTC, the
  Pearl monument) is **not used**. Prefer landscapes, old forts, souqs, archaeological sites, desert and
  coast; a modern building only as an incidental part of a wide cityscape. If a guide cannot reach 4 safe
  photos, list it in the handoff instead of lowering the bar.
- No identifiable close-up people as the main subject; nothing in a mosque prayer hall where photography is
  restricted; no military or government buildings.

## 8. Self-check and handover (per country PR)

Finish gate (all must pass, output summary in the PR body):

```bash
for s in $(ls content/<c>/en | sed 's/.json//'); do python3 tools/article_check.py <c> $s; done
python3 tools/edition_lint.py <c>            # 0 errors; warnings fixed or explained in review.notes
python3 tools/edition_lint.py <c> --urls     # explain 403/000 in review.notes
python3 tools/claims.py check <c>            # 0 problems
cd site && python3 generate.py --origin https://menavela.com && python3 ../tools/validate.py --origin https://menavela.com
python3 -m unittest discover -s tools -p 'test_*.py'
```

Then, per the write skill: a 40-claim sample with a seed (record the seed), one blind editor score per guide
(`.claude/skills/menavela-review-english/briefs/editor.md`, by a worker that did not edit it) and one fix round
toward 8.5, reread with the four questions at the end of the rules.

Handover:
- `review.status: "drafted"`, no `factCheckedOn`, `publishedAt`/`modifiedAt` = the day written.
- `docs/editions/<country>.md`: stage `english-drafted`, branch, head commit, guide count, seeds, scores,
  open items, blocked domains, the advisory record.
- `docs/runbooks/<country>-handoff-english.md` as in `docs/english-workflow.md` §1.
- Draft PR body: the article list, finish-gate summary, open items, and "Writer: Codex. Acceptor: Claude".
- Tell dots the branch + commit; dots forwards to Claude. Then STOP: do not continue into review or
  translation, and do not edit the branch after handover unless Claude asks for something through dots.

## 9. What happens after (Claude, for your information)

Claude runs the precheck and acceptance with independent agents (skills `menavela-precheck-english`,
`menavela-review-english`), fixes, merges with the countries still hidden, then translates into the 14
languages with an independent translation precheck. Publication is separate and only when Yuki asks.

## 10. Addendum (Yuki, 2026-11-29): multi-country itineraries and theme guides, same job

After the three country PRs (or in parallel once Saudi Arabia is pushed), write the Gulf multi-country and
theme guides on branch `codex/gulf-multi-country`, one draft PR. Same rules, same ledger, same finish gate,
same handover (edition logs of each folder you touch). Models: `content/uae/en/uae-and-oman-10-days.json`,
`content/jordan/en/jordan-and-egypt-14-days.json` (multi-country itineraries, route maps included) and
`content/middle-east/en/desert-camps-middle-east.json`, `travel-during-ramadan-middle-east.json` (region theme
guides; rules §16, read "Asia-wide" as `content/middle-east/`; `docs/editions/middle-east.md`).

| Folder / slug | Kind | What it answers |
|---|---|---|
| `qatar/uae-qatar-and-bahrain-10-days` | itinerary | 9 nights by air, e.g. Dubai 3, Abu Dhabi 1, Doha 3, Bahrain 2 (no road link Qatar–Bahrain; flights from the carriers' own schedules) |
| `saudi-arabia/saudi-arabia-and-bahrain-7-days` | itinerary | 6 nights: Riyadh, Al-Ahsa, across the King Fahd Causeway to Bahrain (who may cross, by bus or car, visas both sides) |
| `saudi-arabia/saudi-arabia-and-jordan-12-days` | itinerary | **only if a route exists that avoids every warned area**: by air only (e.g. AlUla or Riyadh to Amman), Jordan part following the Jordan rules (start/end AMM, no Aqaba or AQJ, no Ma'an, no desert castles; `docs/jordan-writing-brief.md`). No overland crossing. If no such route stands, drop it and say why in the plan. |
| `middle-east/gulf-stopovers-compared` | planning (region theme) | Dubai, Abu Dhabi, Doha, Muscat, Bahrain and Riyadh/Jeddah as stopovers: transit vs. entry rules, airport to city, what fits 12/24/48 hours; links to each stopover/city guide. No airline stopover prices unless on the airline's page. |
| `middle-east/visas-for-a-gulf-trip` | planning (region theme) | entering several GCC countries on one trip: each country's visa route by nationality group, the GCC unified tourist visa **only as its official status on the day** (launched or not, with source), land borders that are open, order of entry |

Rules for this set:
- A multi-country itinerary lives in the folder of a new country (as above), so it publishes with that
  country; it is `drafted` like the rest. Route maps in that country's `routemaps/`.
- Region theme guides get `registry.json` rows in `content/middle-east/` with status `drafted` (they are not
  loaded until published, so they cannot break the live region pages). Practical-guide rules: no hotel box,
  no food box (`tripNeeds` allowed).
- Do **not** edit existing reviewed guides (the 12 month guides, desert-camps, Ramadan, or any country guide)
  to add the new countries. List in the handoff where each existing guide should mention Saudi Arabia, Qatar
  or Bahrain; Claude makes those edits with their translations.
- Travel advisories as in section 4, applied to every leg: strictest government wins, nothing routed through a
  warned area, one plain shared sentence per country where it changes a booking.

## 11. Addendum (Yuki, 2026-11-29): Codex also translates into the 14 languages

Codex translates all of this job's guides (the three countries and section 10) into de fr it es sv nl da no fi
pl pt cs hu ro — **only after Claude has accepted and merged the English** of that country or set. Do not
translate a draft. Claude tells you through dots which merge commit to start from, country by country.

- Skill: `.claude/skills/menavela-translate/SKILL.md`, step by step; rules §13 of `docs/english-edition-rules.md`.
  No machine-translation service of any kind: you translate yourself, in bulk by stable IDs
  (`tools/translation_batch.py`), then `tools/translation_numbers.py` and `tools/translation_check.py` for
  every language (0 errors). Overlays in `content/<country>/<lang>/<slug>.json` (and
  `content/middle-east/<lang>/` for the theme guides); statuses `translated`, never `reviewed` or `published`.
- Branches `codex/<country>-translations` (and `codex/gulf-multi-country-translations`), draft PRs; split a
  country into a few commits by language group if it is large. Same git rules as section 0.
- Country-level strings the new countries need in 15 languages (country.json overlays, region names, home
  card copy) are part of this stage if they were not written in PR 1.
- **Known error patterns — check every language for each before handover** (found on the six existing
  countries; per-language passes missed them, only cross-language greps caught them; see
  `docs/editions/jordan.md` and `docs/editions/*.md` "Translation precheck/review"):
  1. A named pass or ticket (Riyadh Season pass, museum pass, Hayya, stopover pass, day pass) translated as the
     bare word for *passport* (de Pass, da/no pas, sv pass, nl pas, fi passi, cs pas). Keep the name or say
     ticket/card.
  2. Advisory "lines" / "governments draw the line differently" turned into national *borders*.
  3. "Return" fare/ticket (round trip) read as the trip *back* (da returrejse, pl lot powrotny, fi paluulippu,
     cs). Also "one-way" vs "round trip" must survive exactly.
  4. Per-person costs ("per person, two sharing") turned into a total for two, or the reverse.
  5. "Book X first / before [holiday]" read as "not until" (da/no/sv først); "arrive by X" losing "at the latest".
  6. "Plan visits around prayer times" read as "avoid/outside prayer times".
  7. Numbers: local formats (decimal comma, thousands space), BHD and the fils (three decimals: BHD 1.500),
     hh:mm times never turned into decimals, ranges and currency codes kept; meta descriptions that drop a
     night count or a price.
  8. Advisory sentences: which government says what, about which area, at which level — never softened,
     merged or generalised; no area name changed.
  9. Place-name and transliteration consistency (souq/souk, Al-Balad, Diriyah, At-Turaif, Hegra, AlUla, Souq
     Waqif, Muharraq): one spelling per language across all guides; follow how the existing six countries'
     overlays handle souq and Arabic article names.
  10. Laws (alcohol, dress, LGBT+, photography, Ramadan) kept exactly as strict as the English.
- Self-check before handover: a cross-language grep for patterns 1-6 over all 14 languages, a full read of the
  booking-critical guides (entry, transport, trip-cost, health-and-safety, itineraries) in every language, and
  the finish gate (build + validate + unit tests). Record seeds and results in `docs/editions/<country>.md`
  ("Translation (Codex)").
- Then STOP and report branch + commit. Claude runs the independent translation precheck and review (skills
  `menavela-precheck-translation`, `menavela-review-translation`) with agents that did not translate, fixes and
  merges. Nothing is published.
