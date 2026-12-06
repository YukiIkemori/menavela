# MenaVela: rules for writing and translating a country edition

Read this before the country's own plan and writing brief. It applies to every new or rebuilt
country (for example Singapore). It does not replace `CLAUDE.md`; it turns the mistakes found in
the reviews of South Korea, Thailand and Malaysia (October 2026) into rules and a finish gate.

Each rule gives the mistake that actually happened, so you can recognise it in your own drafts.
The step-by-step procedures for each stage are the skills in `.claude/skills/` (index in
`AGENTS.md`); hand over every stage through `docs/editions/<country>.md`.

## 1. Sources must say exactly what you cite them for

- A source's `supports` line lists only what that page states. Do not add facts you learned
  elsewhere.
  *Happened:* a homepage cited for a new flight route it never mentions; a food page cited for
  three dishes it does not cover.
- The body names the body that published the cited page. Do not write "Tourism Malaysia says"
  when the source is the state tourism board, or the other way round.
- A homepage is not a source for a specific claim. Cite the page that contains the fact.
- Never use a booking or affiliate page (Viator, Klook, Booking.com, aggregators) as a fact
  source. Offers live in `offers`; facts need an official page.
- If a page blocks you (403, Cloudflare, TLS error), do not say you read it. Use another
  official page, or drop the specific claim. In `review.notes`, list per article which domains
  you could only see through search snippets.
  *Happened:* 24 Viator product pages listed as "checked" sources and notes saying they were
  "fetched", although viator.com blocks automated access.

## 2. Prefer the organiser's own page

- For hours, show times, fees, closures and schedules, use the operator's, venue's, park's or
  city's own page. A national tourism board's summary is a fallback, not the authority.
  *Happened:* a national guide gave a drone show at 17:00 and 21:00; the city's notice said
  19:00 and 21:00. A tower's "closed Mondays except public holidays" was really "open only on
  some Mondays".
- Before writing about a museum, park or attraction, check its news or notices page. Closures
  are often posted only as an image.
  *Happened:* a state museum's main galleries had been closed for two years, but the article
  sent readers there.

## 3. Copy rules and prices completely, and say who they apply to

- Hours: give the full rule (which days, which Mondays, last entry, seasonal changes) or tell
  the reader to check the official calendar. Never simplify a complex rule into a neat one.
- Fees: say who pays what (citizen/non-citizen, MyKad/non-MyKad, adult/child/senior). Use the
  official category names.
  *Happened:* "RM5 adult" was the non-citizen rate; citizens pay RM2.
- If a fee is collected twice (a park fee and a separate jetty or access fee), mention both.

## 4. Numbers: never round, widen or keep a doubtful one

- Copy the range the page gives. Do not widen it ("30–45 minutes" when the operators say
  30–40).
- If a figure is outdated or cannot be confirmed, drop the number and keep the advice.
  *Happened:* a canopy walkway length that had changed years earlier; a footbridge length that
  was only its main span.
- News items: check the post's own date. *Happened:* a route launched in December 2025 written
  as "in 2026".

## 5. Dates and time words

- A dated event that has already happened is written in the past tense, or removed.
- Avoid "on 11 October the airline's site was selling…" claims that nobody can verify later.
  Cite the official page that states the route or service.
- Avoid relative time ("next month", "this winter", "recently"). The text is translated into 14
  languages and read for months.
- **Changeable facts carry a `checkedOn` source; the body states the fact plainly** (Yuki, 2 November 2026;
  review item 10). The check date is shown by the sources list and by a small generated note at the end of the
  section: set the section's `asOf` ("asOf": "2026-10-29") and the generator prints "Prices and times checked
  29 October 2026" in each language, so translations carry no date text. Write "when we checked" in the body only
  where the date itself changes the reader's decision: a fare that changes on a known date, a rule announced but
  not yet in force. The ban on relative time above still applies. `edition_lint` counts "when we checked" /
  "checked on" in the body as a warning; the older guides migrate by country (`docs/plans/checked-on-migration.md`).
  *Happened:* the 2 November 2026 review counted about 2,300 "checked on" phrases in about 518 guides; a guide
  read like a lab notebook, and each date was copied into 14 languages.

### Writing dates that do not age (2026-10 freshness pass)

Write every date so the sentence is still true, or still clearly marked, after the date passes.
`tools/freshness.py` lists the dates that have expired or fall within 30 days; run it before handover.
- **Annual festivals and events.**
  - If the organiser's page shows the same season every year, write "usually in early October" and
    give no dates.
  - If the dates move (lunar calendar and the like), write "dates change each year; the organiser
    announces them [about N weeks ahead]" and cite the announcement page.
  - Next year's dates may be given only once they are officially announced.
- **Example dates** (model stays, budget dates). Describe the condition, not the date: "a three-night
  weekday stay", "outside the hotel's blackout dates", "in the dry season". The price-check date stays, for
  honesty, in the sources and the section's `asOf` note, not in the sentence (section 5 above).
- **Real deadlines** (fare changes, closures, works, timetable validity, offers).
  - Say plainly what changes and when, so the sentence still reads correctly afterwards: "from
    3 November 2026, …", or give both the before and after states, or "valid to 29 October 2026;
    check the new timetable after that".
  - When a deadline has passed, confirm the current state on the official page and rewrite the
    sentence. If you cannot confirm it, write one sentence telling the reader to check the operator's
    page before travelling, and cite that page. Never guess the new rule.

## 6. Names: one current official name

- Use the current official name, with the former name in brackets on first use, and keep it the
  same in every article. *Happened:* "Teluk Gading (Tanjung Gemok)" in one guide, "Tanjung Gemok"
  in another.
- "The current X operator" implies there is only one. Name the operator, or say "operators
  include…".

## 7. Itineraries: count the nights

- N days = N − 1 nights, with departure on day N. The title, `duration`, `base`, `answer`, the
  day bullets, the hotelBases notes and the FAQs must all agree.
  *Happened:* a "7 days" route that was really 7 nights with an 8th-day departure.
- One base per stay unless the plan clearly moves you. If an alternative night elsewhere is
  offered, label it as optional. *Happened:* "stay five nights on one beach" in the answer, then
  "move to a town hotel on day 4" in the plan.
- Every transfer must exist (route, operator, season) and match the destination guide's facts.
  *Happened:* a place described as road-only although it also has river and rail access.
- Every itinerary gets a route map (Yuki, 2026-10-20): write `content/<country>/routemaps/<slug>.json`
  from the final text (bases in order with nights, every leg with the mode the text states, day trips,
  real coordinates; format in `site/routemap.py`), render it with
  `python3 tools/route_map_preview.py COUNTRY SLUG en pl de` and look at every PNG. Update the map
  whenever the route, the nights or a transfer changes. Only a one-city itinerary is exempt
  (`site/routemap-skip.json`); `edition_lint.py` warns about the rest.

### 7a. Area maps and comparison tables (Yuki, 25 October 2026)

City guides and stay guides may carry an **area map** and **comparison tables** when they make the reader's
choice easier (which area to sleep in, how to get in from the airport, which city to base yourself in).
The first set and its open items are listed in `docs/city-visuals-plan.md`.

- **Area map.** One city split into 2-6 areas from the guide, each with its main sight and its station (or airport, pier,
  bus terminal) as a marker. Data: `content/<country>/areamaps/<slug>.json` (one file per guide; two maps in
  `"maps": [...]`), format in `site/areamap.py`; the figure follows section `afterSection`. Who an area
  suits goes in the text or the table under the map, never in the map.
- **Airport-to-city map (30 October 2026).** Follow the guide's existing airport comparison table with
  a city-scale map of the airports and the stops that table names. Its optional `lines` list is
  `[{"mode": "train", "via": ["airport", "station"], "name": "Service name", "names": {"de": "..."}}]`:
  each `via` id refers to a point with real OSM coordinates, in stop order. Lines are straight joins,
  not the exact track or road; reuse the route-map modes and strokes. The compact SVG legend explains
  the modes, and a translated service key below the SVG names every option. Use the table's service
  names; introduce no new fares or times in labels. Such a map may use `"areas": []`; other city maps
  need 2-6 areas. Keep an existing city map with `"maps": [...]`, and use a separate wide OSM
  background (for example `tokyo-airports`) rather than changing one used by another map. When city
  stops cluster at airport scale, split the airports into separate figures where useful; an optional
  point `labelAt: [lon, lat]` places the text anchor with a subtle leader to its marker. It is a layout
  position inside the bbox, not another stop; `label` keeps its alignment. Check the complete figure,
  including the service key, at phone width in en, de and fi.
- **Look.** The route maps' style: pale blue sea, off-white land, thin lines, system-ui text. Area colours are
  symbols `a`-`f` (pale fills in `site/areamap.py`); every area also carries its name, so colour is never the
  only way to tell areas apart. Labels are SVG text per language (`names[lang]`), never baked into an image.
  No AI-generated images.
- **Coordinates from OpenStreetMap only.** Every marker comes from an OSM node, or the centre of a way or
  relation, and keeps its `"osm"` id: `python3 tools/city_geo.py point way/123`, or `find "Senso-ji, Tokyo"`
  (Nominatim, OSM's own search; check the type and place it prints). Never from memory or another map
  service. A map starts as a spec in `docs/research/area-maps/<slug>.json` (areas and the points that make
  them up); `python3 tools/area_map_build.py` turns it into the areamaps file: each area is the hull of its
  points widened by `radius` metres, cut where it meets a neighbouring area and clipped to land, so its
  markers stay inside (`validate.py` checks it). `python3 tools/area_map_labels.py COUNTRY SLUG` then places
  the labels. The caption says the outlines are approximate.
- **Background.** Coast, rivers and lakes come from OSM through `tools/city_geo.py fetch` (Overpass) or, when
  Overpass is blocked, `fetch-api` (the OSM land polygons from osmdata.openstreetmap.de plus the rivers and
  lakes found at `--probe` points through api.openstreetmap.org), then `build` (Natural Earth is too coarse
  at city scale). The raw download stays in `.work/geo/`; only the clipped, rounded file
  `site/geo/cities/<city>.json` is committed (about 80 KB at most, 5 decimals). If no OSM host can be
  reached, make no map: give the guide its comparison table and list the city as an open item.
- **Credit.** OSM data is ODbL: the caption ends "Map data © OpenStreetMap contributors", linked to
  https://www.openstreetmap.org/copyright (`areaMapCredit` in `site/ui.json`).
- **Check.** `python3 tools/area_map_preview.py COUNTRY SLUG en de --mobile`, then look at every PNG:
  English, one long-label language (de or fi) and the 390 px phone width. Fix every layout warning it prints
  (labels on top of each other, a label on a marker, the legend over a marker) with `label`, `labelAt` or
  `legend`.
- **Region map (Yuki, 29 October 2026).** The country-wide planning guides (best time, first trip, where to
  stay in the country) carry a region map: the regions the guide itself uses (north, centre, south; the two
  coasts; the islands), coloured, with the places the guide names and a diamond for each city with an
  international airport. Same file and look as an area map with `"scale": "country"` (format in
  `site/areamap.py`). The spec is `docs/research/area-maps/regions-<country>.json`: each area lists its
  provinces by ISO 3166-2 code (Natural Earth admin-1), points come from OpenStreetMap as above, and `pages`
  names every guide that carries the map with its `afterSection`; `tools/area_map_build.py` writes them all.
  A region the guide does not discuss stays uncoloured. An island that the padded provinces of two regions
  both reach (Tioman, between Pahang and Johor) goes in its area's `islands` list. Check it
  like an area map.
  A country overview may use 2-6 regions when those are the regions the text actually explains.
- **Comparison table.** The existing pipe table (`section_paragraph()` in `site/generate.py`), as its own
  paragraph after one sentence that introduces it; no new table mechanism. 3-6 columns, 3-8 rows; the first
  column is the option, the last often who it suits. Typical tables: airport to the city (journey time, fare,
  hours, who it suits), one city against another as a base, the areas of a stay guide.
- **Table facts.** Fares, journey times and hours come from the operator's, airport's or tourism authority's
  own page read when the table is written, and that page is in `sources` (rules 1-4: copy ranges, never
  round or widen). A taxi or transfer fare says per car or per person. A value no official page states is left
  out or given as "about" with its basis. The table and the body never disagree, and a fact other guides of
  the country share uses their wording and number; fix the wrong one when they differ. Before adding a table,
  check the guide has none on the same subject. Practical guides get no hotel or food columns (section 9).
- **Dates.** A new or changed table edits the article body: `modifiedAt` moves to that day;
  `factCheckedOn` does not (the table is not a check of the whole guide). Add one `review.notes` item
  ("2026-10 city visuals: what was added, sources, date"). The branch merges with its translations.
  A map added or changed only through the separate areamaps file, without an article-text edit, does
  not move the article's `modifiedAt` or `factCheckedOn`.

## 8. Booking-critical completeness, by guide type

A guide is not finished until it answers the questions that change a booking.

- **Entry / first trip**:
  - visa-free stay by nationality, pointing to the official visa-by-country page
  - passport validity rule
  - digital arrival card: deadline and main exemptions
  - internal immigration (e.g. Sabah/Sarawak)
  - cash declaration limit
- **Islands and boats**:
  - every fee (marine park plus jetty or access fees)
  - closure or monsoon windows by coast
  - current departure jetty
  - all main operators
  - tide- or weather-dependent departures
- **Parks, climbs, permits**:
  - permit and conservation fees
  - daily quota
  - mandatory guide and ratio
  - every booking channel (e.g. a park package and a separately run lodge)
  - porter or guide minimum charges
  - health rules, copied exactly
- **Safety advisories**:
  - name the government advisory you cite and state its exact scope
  - note that other governments may draw a wider line, and tell readers to check their own
  - state the warning once, where it changes a booking
- **Budget guides**: give one all-in total (see "All-in budgets" below): rooms, every meal and
  the ground costs in one figure, plus a worked day. *Happened:* two budget guides answered "how
  much per day" without rooms or food.

## 9. Hotel box, food box, offers

- **Stay22 only (Yuki, 1 December 2026).** Viator offers, GetYourGuide and Klook searches, Klook ticket and eSIM
  boxes and 12Go route boxes were removed from every guide, tool and policy page (`site/klook.json` and
  `site/twelvego.json` deleted, `offers` removed from every guide and overlay). Quick picks, trip needs and every
  booking box are Stay22 only; do not write `offers`, `searchQuery` or non-stay `tripNeeds`, and do not refer in
  the body to a tour or ticket "below". The older rules about those partners further down are kept for history only.
- `hotelBases` are the areas the article itself discusses. Set `staySection` to the index of
  the section about where to sleep, so the box follows it.
  *Happened:* a Bangkok budget explanation was interrupted by Chiang Mai and Hua Hin hotel
  boxes.
- If the food box would interrupt a comparison, set `foodSection` (for example to the last
  section).
- **Practical guides carry no hotel box and no food box** (Yuki, 2026-10-17; from Sri Lanka, Nepal and
  India on, and for the older editions as they are cleaned). A practical guide is any `kind: planning`
  guide: first trip, entry, transport, best time, money, SIM, health, safety, etiquette and the like.
  It has no `food`, no `hotelBases`, no `staySection` and no `foodSection`, and its text does not steer
  the reader to a restaurant, dish or hotel that the topic does not need. Link to the where-to-stay
  guide or a place guide instead. Three exceptions, each keeping only its own box: a stay guide
  (`where-to-stay-*` or another slug about stays) keeps `hotelBases`, and a food guide (`food-*`,
  `*-hawker-food` and the like) keeps `food`.
  A trip-cost guide (`*-trip-cost`) keeps `hotelBases` too (Yuki, 2026-10-29): one base for each stop of
  its model itinerary, `staySection` set to the last budget level so the box follows the levels, a
  `stayText` that ties the box to the budget, and a note per base with its nights on the route. No food
  box. A first-trip guide may still give a per-day cost range
  (rule 15, "Answer the budget question"), but no named hotel.
  *Happened (audit, October 2026):* the entry guides opened with three nights in Bangkok, hotel
  comparisons and a food list; readers asking about visas got dinner suggestions. 97 of 108 practical
  guides had a stay block. `edition_lint` reports these.
- **Named hotels in stay guides (Yuki, 2 November 2026; review item 4).** Every where-to-stay guide names three
  hotels in each district it recommends, one per price band, in that district's `hotelBases` entry:
  `"hotels": [{"name", "address", "band": "budget" | "mid" | "upper", "note", "rate"}]`. `name` is the hotel's real
  name, `address` its street address, `note` one sentence on why (location, what kind of traveller), `rate` a
  dated rate from the hotel's own page or a booking-site page for that hotel, or "about" with its basis. The box
  shows the three under the district, each with a Stay22 button that opens that property (`hotelname` plus the
  street `address`, and `link` when the hotel's booking-site page is known). The old district-only form still
  renders. Prefer hotels with a long track record; no hostel dorm as the budget pick unless the guide is about
  backpacking; never a hotel in the answer box. `edition_lint` warns about a district without three.
  *Happened:* the 2 November 2026 review found no named hotel in 16 of 31 stay guides (Tokyo, Kyoto, Bangkok and
  Bali among them): the reader got six area searches and no hotel.
- **Named hotels are links where the reader meets them (Yuki, 6 December 2026).** The generator turns the first
  mention in the body (paragraphs, tables, bullets) of every named hotel in `hotelBases` (stay-guide `hotels`,
  itinerary and trip-cost stops with `"hotel": true`) into a disclosed Stay22 link (`rel="sponsored noopener"`,
  campaign placement `inline`), and puts each stay-guide district's three buttons right after the section that names
  most of its hotels (placement `section`), besides the box after `staySection`. Write the hotel's exact `name`
  (or its `hotelName`) in the body for this to work; do not write the link yourself, and keep hotel names untranslated.
  This is the one exception to "no external links in body prose".
  *Happened:* a reader review of LatamVela's Mexico stay guide (6 December 2026) found 24 named hotels whose only links sat
  in one box at the end of a 13-minute read.
- **Itinerary stops** keep one named hotel each (section 14), and every itinerary must have them. A stop's
  `hotelBases` entry is the hotel (`"hotel": true`, name, street address, optional `link`) with `"nights": N`;
  the generator writes the nights on the button and `site/assets/site.js` adds `checkin` = today + 30 days and
  `checkout` = checkin + nights when it is clicked (first-party, no request; without JavaScript the link works
  without dates). A stay tied to an event with known dates may set `"checkin"` and `"checkout"` (YYYY-MM-DD)
  instead. `edition_lint` warns about an overnight stop that is an area.
  *Happened:* 49 of 91 itineraries had no named hotel for a stop (review of 2 November 2026).
- **"Quick picks" after the answer box** is generated in every destination, stay, itinerary and trip-cost
  guide that has a hotel base (on by default since Yuki's 3 November 2026 click plan; `"answerBooking": false` turns
  it off for one guide, with the reason in the edition log). It carries the "Advertising · affiliate links" label
  and up to three Stay22 hotel buttons (the named hotels of the first base, labelled by price band, or else the
  first bases) plus one Viator button for the guide's first offer (4 November 2026). Never in an entry, transport or
  other practical guide. The affiliate disclosure sentence lives once in the footer of every page, not in each box;
  the label stays on every box.
- **"What this trip needs" box for planning guides** (`kind: planning`). Instead of a hotel or food box, a
  planning guide may carry `"tripNeeds"`: a list of only the items its topic needs, built only from Stay22 and
  Viator links. Each item is `{"need": "stay", "text": "one sentence", "stay22": {"address", "checkin",
  "checkout", "hotelname"}}` (the event-date or first-night stays the trip needs, with dates where known) or
  `{"need": "tour" | "transfer" | "pass", "text": "one sentence", "viator": "<id of one of the guide's own offers,
  or a real https://www.viator.com/tours/ product URL from search>"}`. Nothing else goes in the box: no eSIM,
  insurance or other partner, no plain external link and no internal guide link; an item without its Stay22 or
  Viator link is not rendered. The only affiliate partners are Stay22, Viator, GetYourGuide, Klook and 12Go (Yuki, 2 November 2026;
  GetYourGuide and Klook added 3 November 2026, 12Go 4 November 2026, IDs in `generate.py`): do not add any other partner, ID or partner
  placeholder until Yuki has the account. GetYourGuide is generated, not written: every Viator experiences box ends
  with one GetYourGuide and one Klook search for the place of its first experience, and `site/klook.json` puts a
  small Klook ticket box after the section that tells the reader to buy a ticket or pass Klook sells (never an
  official-only product such as a park pass, e-visa or the Angkor pass). A Klook entry with `"kind": "esim"` is a travel eSIM for the guide's country, placed only after a section that tells the reader to buy a SIM or eSIM (Yuki, 4 November 2026: eSIM through Klook instead of a separate eSIM partner). `site/twelvego.json` puts a small 12Go box
  (at most two routes) after the section that describes a bus, train or ferry journey between two places 12Go
  serves (`TWELVEGO_PLACES`); never in an entry guide. Booking clicks on these partners are the site's one KPI, so
  these components sit where the reader decides, without other changes to the design or layout. The button and the
  box are generated components, not body links: in-body prose still has no external links (section 11).
  *Happened:* readers of planning guides asked what to buy and book; the guides could only say "see our other
  guides" in prose (review of 2 November 2026).
- **Write the plan around what can be booked** (Yuki, 4 November 2026: "the information is complete; now make it easy
  to use and make the products sell"). When a day in a plan is a guided tour, a transfer or a ticket a partner
  sells, write that day as the booked option first and the do-it-yourself way second, and let the offer's `fit`
  say which day it covers ("Day 3: covers the temple day"). Never invent urgency, scarcity or prices, never
  recommend a product the facts do not support, and keep the independent route complete enough to follow. New
  and rewritten guides follow this; existing guides change when they are next edited, with their translations.
- **Two generated stay boxes on practical and event guides** (Yuki, 2026-11-03; affiliate clicks are
  the site's one KPI). They come from `site/stay-boxes.json`, never from the guide's own JSON, so the
  rule above still holds for authors: do not add `hotelBases` to these guides.
  - *Festival dates* (`festival-stays`): festival and event guides listed under `events` get a Stay22
    box right after the short answer, one button per calendar row ("name · place (dates)"). Confirmed
    day-precise 2027 dates go to Stay22 as check-in on the first day and at most two nights; expected
    or provisional rows pass no dates. Past rows drop out by themselves.
  - *First nights* (`first-nights`): entry, first-trip, best-time, money, payment and solo female travel guides (money and payments
    added 8 November 2026, solo female travel 29 November 2026) get a box after their first
    section with the first two hotel bases of the country's gateway guide (`arrival`), and a link to it.
  - Each button carries its own campaign placement (`event`, `arrival`) so clicks can be compared by
    placement. Guides in `hold` (title test) get neither box until its date. `generate.py` stops on a
    row id that is not in `calendar.json`, a nationwide row without `where`, or a guide without a base.
- Viator offers:
  - only real products that start in, or clearly visit, the article's place
  - if a tour departs from another city, `fit` says so plainly ("a day trip from Kota
    Kinabalu, not a Kundasang-based tour")
  - do not describe details the operator decides on the day as fixed (e.g. which island)
  - an empty `offers` list is better than a mismatch
  - normalise the URL to `https://www.viator.com/tours/<City>/<Name>/d<digits>-<code>`

## 10. Photos

- The hero (`photos[0]`) is bright, natural and representative: no heavy filters, HDR, night
  shots or grey skies when a better image exists.
- The location must be verifiable from the Commons title, description or categories. If it
  cannot be confirmed, do not use the image. *Happened:* an "unnamed road" islet presented as
  Langkawi.
- Captions describe what the image shows (no "clear river" when the water is brown, no "tour
  boats" when they are working boats).
- No near-duplicates within an article or across the site. No identifiable close-up people as
  the main subject.
- Open every converted `-800.webp` after approval.

## 11. Write for translation

- Keep each fact in one place, and refer to it elsewhere rather than restating it. Repeated
  facts drift apart, and the drift is copied into 14 languages.
- Use one spelling per place name throughout the country.
- Keep numbers, times and currency in a plain form (`RM40`, `09:00–17:00`, `1,535`). The
  translation check compares numbers.
- Do not put research notes, evidence caveats or instructions to editors in reader copy; they
  go in `review.notes`.

### Inline links

- Link the first useful mention, at the point where the reader needs it: choosing a district
  -> the where-to-stay guide; a transfer -> the transport guide; a visa question -> the entry
  guide.
- Use descriptive anchor text that names the guide or the decision ("our Kyoto where-to-stay
  guide"), never "here", "this guide" or a URL.
- At most 2 links per paragraph, bullet or answer; the same guide once per section; never a link
  to the guide itself.
- No "see the related guides below": the related guides already close every article.
- Destination guides also get a generated box linking the country's first-trip, best-time, transport,
  where-to-stay and entry guides (`plan_links` in `site/generate.py`). Spend inline links on what the box
  cannot know: the next destination on a common route (Tokyo -> Kyoto, Seoul -> Busan) and side trips.
- The next stops themselves also get a generated box ("Where to go next", `route_links` in
  `site/generate.py`), filled from `content/<country>/routes.json`: each destination guide's slug maps to
  2-5 guides in order, chosen by a common route or a short transfer, never by distance alone; a
  cross-border stop is written `country/slug` (Fukuoka -> `south-korea/busan`). The box needs no
  translation. When you add a destination guide, add its row and add it to its neighbours' rows.
- Syntax: `[anchor text](country/slug)`, for example `[where-to-stay guide](japan/where-to-stay-kyoto)`.
  The target must be a published guide. Body text only (paragraphs, bullets, FAQ answers, the
  answer box, intro, cta, food and offer text, hotel notes); never in a title, heading, FAQ
  question, name, description or photo text. External URLs are not links here: they go in
  `sources`. `**bold**` may sit inside an anchor or around a link, but must not start inside a link and
  end outside it. `validate.py` and `article_check.py` fail on a bad target or a link in a heading;
  `edition_lint.py` warns on the style points above.

## 12. Handover and process

- The writer delivers each article with `review.status: drafted` (or the brief's equivalent). In
  `review.notes`, list:
  - what could not be opened
  - which claims rest on search snippets
  - any gaps left
- `factCheckedOn` is set by the reviewer after the independent check, not by the writer.
- Two dates, kept apart (Yuki, 20 October 2026). `modifiedAt` is the day of the last edit a reader can see
  (new or reworded text, a travel note); the page shows it as "Updated" and it is the Article `dateModified` and
  the sitemap `lastmod`. `review.factCheckedOn` is the day prices, hours and rules were last checked against the
  sources; the page shows it as "Facts checked" (`lastReviewed` in the JSON-LD). An edit moves `modifiedAt` only,
  and the translations' `sourceModifiedAt` with it once they carry the same change; a new check moves
  `factCheckedOn` (and the sources' `checkedOn`) only. Changes that leave the text as it was (related links, photos, offers, route maps,
  metadata) move neither. Never refresh either date in bulk without the edit or the check behind it.
  A recheck of even one source moves `factCheckedOn` to that day too: the page lists every source with its
  check date, so "Facts checked" may never be older than the newest of them. `validate.py` fails a published
  guide whose `factCheckedOn` is missing or older than a source's `checkedOn` (2026-10-25: 266 guides had kept
  the old date after the all-in budget and freshness rechecks).
- Rebuilding a retired country (Singapore and the Philippines are `retired`):
  - set `site/country-policy.json` to `hidden`
  - update the retired-archive manifest
  - list the old slugs: they 404 while retired, so redirects must be decided before the
    country goes `public`
- Translations start only after the English has passed review. An English error otherwise
  spreads to 15 languages.
- Every stage is checked by another agent before the independent review: the English by a precheck with a
  claims ledger (skill `menavela-precheck-english`), the translations by an independent full review
  and a self-measured sample (skill `menavela-precheck-translation`). the independent review samples the
  precheck and sends the stage back when the sample fails.
- Redirects for the old slugs go in `content/COUNTRY/old-url-map.json` and as 301 rules in
  `site/firebase.json`, before the country goes `public`. Map each old slug to the closest new
  guide only when it covers the same topic; otherwise map it to the country page. Never map into
  an area under a travel advisory. No redirect may match a live page.

### Replacing a live country (Thailand, Taiwan)
When a rebuilt edition replaces guides that are already public, do not merge the English to `main`
on its own. The rebuild hides the country and retires the old URLs, so a merge would take the live pages
down until the translations are ready. Instead:
1. Translate on the rebuild branch.
2. Merge once all 14 languages have passed review, together with the redirects (`menavela-publish`).

### Pausing a stage
A pause is a commit and a push, plus `docs/precheck/<country>/pause-note.md`: what passed, what is open,
and the exact next step. Do not build archives or re-verify saved files; that time belongs to the guides.

## 13. Translating an edition (14 languages)

- **Translate every sentence in full; never compress.** Each English condition ("if…",
  "unless…", "not…"), comparison, reason and example must appear in the translation, in natural
  prose a native editor would publish. Voice: section 15.
  *Happened:* about 1,340 Malaysia strings, mostly Spanish, Swedish, Hungarian and Dutch, became
  note-like fragments that dropped verbs and conditions. For example, a full English sentence
  ending "…and return easily after an evening elsewhere" became "enkel kvällsretur". All of them
  had to be retranslated.
- A translation is normally about as long as the English: German, French, Italian, Spanish,
  Portuguese and Romanian are usually 5–15% longer, and the Nordic languages, Czech and Polish
  roughly the same length. A string under about 70% of the English length is almost always
  missing something: check it before handover.
- Register, fixed per language:
  - de Sie, fr vous, it voi (2nd person plural), es tú
  - sv/da/no du, nl je/jij, fi informal singular, pl ty
  - pt European Portuguese você-verb forms (comboio, autocarro, telemóvel, pequeno-almoço;
    never Brazilian ônibus/trem/celular)
  - cs vy, hu Ön, ro dumneavoastră
- Keep every number, time, price and `**bold**` marker. Do not translate URLs, addresses or
  official names of operators, parks, tours and jetties. Translate an airport's name the same
  way in every article.
- Inline links `[anchor](country/slug)`: translate the anchor text; keep the target, the number of
  links and their order (`translation_check.py` fails otherwise).
- Do not let one language's words slip into another (e.g. Danish "neseape" in Norwegian, where
  the word is "nesape").
- Watch the recurring meaning errors:
  - west/east coast rendered as "Western/Oriental"
  - "required" vs "recommended"
  - "per room" vs "per person"
  - "hardest" rendered as "longest"
  - dropped "not…" clauses in titles
  - dropped "only" and other single words; a stay turned into a day trip; "sold out" vs "reserved";
    "return" vs one way; "at best" vs "at most"; a reason attached to the wrong clause
    (Indonesia, October 2026: these were most of what was left after a first full review)
- An English sentence that is ambiguous is misread in every language. Rewrite it in English before
  translation (the English precheck lists them) and check it in all 14 languages afterwards
  (`tools/translation_compare.py`).
- Errors found in the Indonesia proofreads (October 2026; about 6% of strings in the first French
  draft, most of them booking-relevant):
  - **Deadlines turned into times.** "by about 09:00", "by mid-afternoon", "by about 2 March" mean
    *at the latest* (fr "au plus tard vers 09:00", de "spätestens gegen 09:00", es "como muy
    tarde hacia las 10:00", sv "senast"). A plain "around 09:00" loses the deadline.
  - **Negations reversed.** "can be neither refunded nor changed" became "non-refundable or
    changeable"; "is not refunded and is not valid on the next train" became "refunded or replaced".
  - **Small words that change a booking dropped**: *airport* (airport train; the toll road *to the
    airport*), *e-ticket*, *departure point*, *near* the airport (not *at*), *one way*, *per day*,
    *the page says* / attributions.
  - **Noun lists instead of clauses.** "Ask whether X is included", "what happens if the park
    changes the status", fees, hours and refund rules must stay full sentences with verbs.
  - **Calques that change the meaning**: "park fees" as parking fees, "against the sunset" as
    "before sunset", "the six-day market" (held every six days) as a market lasting six days,
    "stay put" as "stand still".
  - **Ranges**: write "from 09:00 to 17:00" in words (fr "de 09:00 à 17:00", de "von 09:00 bis
    17:00"), not "de 09:00–17:00"; the same for dates and ages.
  - **The domestic fee tier** means Indonesian (national) visitors, not local residents
    (de "inländische Besucher", not "Einheimische").
- What to translate and what to keep:
  - Keep as in the English only real proper names of operators, companies, boats, booking systems,
    apps, named tours and products (BlueWater Express, Ferizy, SiOra), URLs, addresses, short legal
    codes ("PP 36/2024", "SE 07/2025") and source labels that quote a page title.
  - Translate the generic part of geographic names the way the language normally writes them:
    fr "mont Bromo", "lac Toba", "Java oriental", "île de Komodo"; de "Tobasee", "Ostjava",
    "Insel Komodo"; it "lago Toba". Use one form per place and per airport across the edition.
  - Translate law and decree names ("Government Regulation 36 of 2024" -> de "Regierungsverordnung
    Nr. 36 von 2024", fr "règlement gouvernemental n° 36 de 2024"), province and regency names,
    and "X Regency", in the body text and in `sources[].label` alike.
  - Translate offer titles in full, keeping their numbers, with no "Tour:" / "Excursion :" prefix.
  - Leave English thousands separators ("IDR 150,000") as they are; one script converts them to
    each language's style for the whole edition after proofreading.
- Before handover, run `python3 tools/translation_check.py COUNTRY LANG` for every language
  (no errors). Then have a reviewer proofread a booking-critical sample in each language: entry,
  transport, the main permit or climb guide, islands, one itinerary and the capital.

- **Names, from the Philippines translation (October 2026).** "Philippines" was left in English in
  13 of 14 languages (about 190 strings each), and "Cebu Province", "Magellan", saints' names,
  "Ordinance", "Endangered" and "PWD" stayed English too. Rules:
  - Translate the country name and every province, city, island, bay, lake, river, waterfall, cave,
    mountain and strait the way the language normally writes it (de Philippinen, fr Manille, nl Manilla,
    de Bacuit-Bucht). Do the same for historical persons and saints (es Magallanes, pt Fernão de Magalhães).
  - Keep in English only operators, brands, official bodies, page titles, named tours, and named beaches,
    lagoons and tour stops.
  - Translate common nouns and abbreviations (ordinance, endangered, PWD, senior) into the language's own
    word.
  - After a mass name change, re-read the grammar around each name: case endings in cs and pl, articles
    and gender in de, nl and ro. A language that passed its sample before the change is sampled again.

## 14. Reader voice: help, do not hedge

The reader comes to book a trip. Give what you know, once, where it matters; a guide full of
"confirm", "verify" and "get it in writing" tells them nothing they could act on.
*Happened (Philippines, October 2026):* the Bohol and Siquijor drafts asked for an "itemised
quote in writing" 7–8 times each, told the reader to "require" a fare breakdown from the ferry
company, and explained that a timetable page "calls itself the January 2025 schedule". Both
had to be rewritten before review.

- **Each caution once, at the booking it changes.** Weather cancellations, refund terms and
  "bring cash" belong at the crossing or booking they affect, not at every step. `edition_lint`
  warns above 10 caution phrases per guide (Japan's guides use 5 or fewer).
- **Lead with facts.** Fares, crossing times, frequencies, opening hours and distances that an
  official page states come first. Operator posts often type numbers in Unicode bold (𝟖𝟎𝟎);
  `readpage.py` normalises them, so search the text before deciding a fare is unpublished.
- **Answer the budget question.** "There is no official price list, so we give no budget" is not
  an answer. Give a model budget built from published prices: real hotels' and operators' own
  rates, park and transport fares, with the date checked, the party (two adults sharing a room),
  the room type and what is included. One example trip per guide that needs it ("Bali, 7 days, two
  people, mid-range rooms: about IDR ... per day, checked on DATE"), not a national average.
  *Happened (Indonesia, October 2026):* `first-trip-indonesia` refused to give any daily budget;
  an external reader called it the weakest answer in the edition.
- **Named hotels and whole-trip budgets only where they belong.** They go in `where-to-stay-*`, the
  itineraries and a cross-border guide that needs a night (`first-trip-*` gives a per-day range, no named
  hotel; see section 9). Every other guide (entry,
  transport, a sight, a neighbourhood, a hike) gives only the costs of its own topic (tickets, fares,
  meals) and links to the where-to-stay guide for rooms. Never put a hotel rate in an entry or transport
  answer box. Shared facts are reused word for word, but a shared hotel rate is used only in the guides
  listed here.
  **Itineraries (Yuki, 17 October 2026):** an itinerary names one recommended hotel for each overnight
  stop, and that stop's `hotelBases` entry is the hotel itself (its name and street address), so the
  Stay22 button opens that hotel rather than an area search. The same hotel may appear in several
  itineraries and in the where-to-stay guide; the repeat rule above covers the other guides only. The
  rate still comes from the hotel's own page with its checked date, and the hotel stays out of the
  answer box.
  **Stay guides and itineraries (Yuki, 2 November 2026; review item 4):** every where-to-stay guide names three
  hotels per recommended district, one per price band (budget, mid-range, upper), with real name, street address,
  band, a one-sentence reason and a dated rate or an "about" estimate with its basis; every itinerary names one
  hotel per overnight stop. Data fields and the booking button after the answer box: section 9.
  *Happened:* 16 of 31 stay guides and 49 of 91 itineraries named no hotel (review of 2 November 2026).
  *Happened (Hong Kong + Macau, October 2026):* the same Salisbury suite appeared in all 19 Hong Kong
  guides and Hotel Sintra in all 8 Macau guides, 15 of them in the answer box, the entry guide's
  included.
- **Give journey times as a condition, not a guarantee.** A timetable or operator page gives a
  range ("KAI's timetable lists X h to Y h for A–B on DATE"); a crossing gives its scheduled
  duration. Without either, give the distance from an official page and what it means for the day
  ("about N km by road: plan most of the day"). Never write "we give no hours".
  *Happened:* `east-java-volcanoes-5-days` gave no drive time for Bromo–Banyuwangi, and
  `indonesia-14-days` sent readers to a booking app instead of giving train durations.
- **No duplicate headings.** A section title must not repeat the food or hotel box heading
  ("What to eat and where to look"); name the section by its content. Put the food box after the
  day-by-day flow of an itinerary, not between two days (`foodSection`).
- **A gap is one plain sentence**, e.g. "No official fee table is published; carry pesos for the
  jetty." Never narrate the research ("we found no page", "the page does not say", "the post
  calls itself 2025", "not presented as current"). Use what is reliable; put the doubt in
  `review.notes`.
- **Do not instruct the reader to demand things** from operators ("require an itemised
  total"). Say what is included, what is not, and what is unknown.
- **Law and rights in one sentence plus the source.** A passenger-rights circular or a refund
  table gets a short summary, not a paragraph of legal reading.
- **Sights are described, not only managed.** Say what the reader will see and why it is worth
  the day (dates, sizes, what is inside), then the access facts. A section that is only a
  checklist of things to check is not finished.
- **Food: 4–5 distinct dishes or specialities of the area.** Not several products of one shop.
  A restaurant or bakery may be named as one place to try it.
- **Businesses as sources only for themselves.** A hotel, resort or dive shop page supports
  facts about that business (its rates, its boat, its address). Do not use one as an "anchor
  address" for an area or as evidence for a public rule. Keep such pages to a handful; official
  sources carry the guide.
- **No private contacts.** Tourism listings often show the personal mobiles and Gmail/Yahoo
  addresses of guides, homestay owners or staff; never copy those into reader copy. A mobile or
  webmail address that an office or operator publishes as its own (many Philippine town tourism
  offices use Gmail) may stay, named as that office's; one contact per office is enough.
  `edition_lint` warns on every mobile and webmail contact.
- **Advisories stay inside their area.** Quote the plan's advisory once; never stretch it to a
  nearby place it does not name (e.g. a "Mindanao Sea" warning applied to a Bohol dive site).
- **`stayProfile` matches the place** (`island` for an island stay, not `beach`).
- **No "checked on DATE" in the sentence** unless the date changes the decision (section 5, 2 November 2026);
  the section's `asOf` note carries it. Before that rule: one per price block, not one per sentence. The Philippines drafts carried
  13-16 per guide; the reference guides about 5.
- **The budget follows the trip the guide recommends.** `first-trip-philippines` recommended a
  Cebu-Bohol week and budgeted a Boracay week; El Nido's budget used a private charter and sixteen
  portions of one noodle dish. Use the shared tour most readers book and real meals.
- **Every answer box gives two key prices** (the park ticket, the ferry, the shared van, the
  environmental fee), besides nights, base and what to book first.
- **Hotels are not sources for public journey times** (a resort's "5-6 hours by van" is that
  resort's estimate); use the operator's or a transport authority's page, or the distance.
- **One wording for a shared route.** A crossing that several guides describe (El Nido-Coron,
  Puerto Princesa-El Nido) is written once and reused, so the guides cannot drift apart and no
  hedge is copied three times.
- **Food is what the place eats** (kinilaw, tamilok, lato), never cashew snacks, souvenirs, or a
  restaurant's creation ("herb-crusted mahi-mahi", "fish tacos"); one allergen caution per guide.
- **Food box**: at most two items from one business, each at a named place on the reader's route, not
  mostly sweets (Bohol's box drifted to four sweets out of five; Boracay's had two items at one restaurant).
- **The budget covers the whole recommended trip**: every night, every meal, the day tours and the ground
  legs at one room tier, as one all-in total (see "All-in budgets" below). If no fare is published for the
  recommended flight, price the stay and give the flights as the one separate line; never price a different
  route than the one the guide recommends.
- **A total quoted in another guide** ("the Boracay guide's model plus flights") drifts when the source guide
  changes. Give each guide its own itemised model; do not claim it equals another guide's.
- **Public fees from public pages.** A resort's or a transfer company's page may give only its own prices;
  if it is the only page listing a public fee, say who lists it, in one sentence.

### All-in budgets (October 2026)
Readers and external reviews (ChatGPT, Grok) found budgets with long "not included" lists hard to use:
the reader could not see what the trip costs. From now on every budget is all-in.
- **One total that includes everything on the ground**: rooms (taxes and breakfast as booked), every
  meal and drink a normal day has, local transport and transfers, admissions, tours, a SIM or eSIM,
  and a small buffer for snacks and tips. Lead with this total per person and for the party.
- **No "not included" list.** The only cost given apart is the international flight, because it depends
  on where the reader starts; give it as one line with an example origin and a range, and also show the
  total with that flight.
- **No missing price is counted as zero.** Where no published price exists, use an estimate labelled
  "about" and say in a few words what it is based on (menu prices at named places on the route, an
  operator's listed fares, the room rates checked). An estimate with its basis is better than a gap.
- **Price each item locally (Yuki, 26 October 2026).** Price each item from a local, dated source: the
  operator, the venue, an official page, or a booking-site page for that town and a real hotel there,
  with the date you read it. If there is none, give the item as a range from local listings, with the
  date. If that fails too, leave the item out of the total and say plainly that it is extra and why.
  Never use another town's price, not even "as a comparison", "as a proxy" or "adjusted for location".
  *Happened (October 2026):* an external review found Jaipur's room priced from an Agra hotel, Kochi's
  cars from an Agra operator, Ipoh's and Penang's meals from one Kuala Lumpur menu, and Marina Bay's room
  from one Outram Park hotel, each saying so in the text.
  *Happened (review of 2 November 2026; review item 10):* about 22 Thailand guides used the menu of La Casita, a
  Mexican restaurant in Chiang Mai, as the food-cost basis for towns across the country, about 13 of them presenting
  its drink and meal prices in the body as local prices. Each town's meals come from that town's own menus, markets
  or listings.
- **Define the model first**: number of people, nights, room type, season, and the date prices were
  checked. Then show labelled subtotals (rooms, food, transport, sights and tours, other) that add up
  to the total.
- **Give three levels when the guide is a budget guide** (budget, mid-range, comfort), each all-in.
- **Show the totals first, in a small table** (level | per person | for two), then one short paragraph on
  the model, then the subtotals. A reader should see the answer before any explanation.
- **Round what the reader sees.** Totals and subtotals to a sensible unit (MOP/HKD/MYR/SGD 10, THB/TWD
  100, JPY 1,000, KRW 10,000, VND 100,000, IDR 10,000, INR 100, USD/EUR/GBP 10); never cents. Keep the
  exact arithmetic in the claims ledger. Rounded subtotals may differ from the total by one unit; say
  "about" once, not on every figure.
- **Estimates are typical prices, not worst cases.** Use what a normal traveller at that level pays
  (a typical meal at the named kind of place, a usual fare), not padded "headroom". The 10% buffer is
  the only cushion. A budget-level food day should look like a budget traveller's day.
- **Plain words.** Write "rooms", "food", "getting around", "sights", "SIM and extras"; never
  "allowance", "funded", "provision", "headroom" or "planning allowance" in reader copy.
- **Flights**: one line with a typical return economy range from one European hub, rounded to 50 or 100
  in that currency, and the total including it. Do not pad it with transit costs.
  *Happened (Macau pilot, October 2026):* totals shown to the cent, a budget food day of about MOP 540
  per person and a London flight of GBP 1,400-1,900 made the all-in budget harder to read than the old one.

### Lessons from the Taiwan rebuild (October 2026)
- **Write a must-cover list first.** List the places, experiences and transport a reader expects from
  the guide's topic, then check that the guide covers them. Taiwan failed the editor's read twice for what
  was missing, not for what was wrong: Taipei without Yangmingshan, a night-market guide without Shilin,
  Penghu without its flights, a hot-spring town without a bathhouse you can enter.
- **Journey-time ranges cover the whole timetable**, not two sample trains: THSR Zuoying-Tainan is
  12-16 minutes, not "13-16". Give the published range, or name the train you quote.
- **A model budget for two uses services two people can book.** No tour with a minimum of four.
- **Safety reopenings only from a dated official page** (Taroko: the park's own notice, with its date).
  An undated FAQ is not evidence that something has reopened.
- **No research or legal phrasing in reader copy.** Banned: "verified", "unstated", "remains unclear",
  "has no verified fare in this guide", "not established". State the fact, or give one plain sentence
  about the gap.
- **Clean text and sources.** No missing spaces ("Exit2", "route98", "7metres"). Write the `sources`
  field for readers: no file paths, no notes on how a page was saved, and about 40 sources per guide at
  most. Research evidence goes in the ledger.

## 15. Voice: write like a travel editor, not a manual

Section 14 says what not to do. This is what to aim for. The reader should not be able to tell
that a machine wrote the guide.

- **Who is writing.** An experienced travel-magazine editor who has been there, writing for a
  friend who is planning the trip: calm, warm and precise. Polite but never chatty: no slang,
  no exclamation marks, no "you'll love it!".
- **Start from the reader's question.** Open guides, sections and card descriptions with the
  decision the reader faces ("Whether Nikko is a day trip or worth a night"), not with a
  template ("Plan a half-day around X with practical advice on Y"). Vary how sentences and
  descriptions begin; never repeat one pattern down a list page.
- **Be concrete.** Name the station, the pier, the dish, the view, the hour when it is quiet.
  Not "selected attractions", "confirmed room features" or "a sensible base".
- **Describe, then advise.** Say what a place is like and why it is worth the time before the
  logistics.
- **Never let the brief show.** Words from the writing instructions do not belong in reader
  copy: practical, realistic, confirmed, sensible, invented, verified, "without assuming",
  "instead of guessing". If a sentence explains how the guide was made, cut it.
- **Full sentences.** No note style without verbs or articles; this is also what breaks
  translations (German, Hong Kong + Macau, October 2026).
- **Describe the sight (Yuki, 2 November 2026; review item 10).** Say what the reader sees: Kinkakuji's gold-leaf
  pavilion over its pond, not only that a ministry recommends it. One or two concrete sentences per main sight,
  with no superlative you cannot source.
  *Happened:* the review found sights introduced only by who recommends them or how to reach them.
- **The source is not the subject.** Write the fact; put who says it in `sources`. Name the source in the
  sentence only when the attribution changes trust, for example a government warning or two official pages
  that disagree. "The ministry calls the waterfall…" becomes "The waterfall…". `edition_lint` lists such
  sentences as INFO lines.
  *Happened:* "The ministry calls…", "According to the official site…" opened many paragraphs (review of
  2 November 2026), so the guides read as summaries of web pages.
- **Tour blurbs book, they do not hedge.** A Viator offer's `fit` says what the tour includes and its limits
  (pickup or meeting point, duration, what is not included, a day trip from another town); it never tells the
  reader to check, confirm or verify before booking: the Viator box already carries `offerCheck`. `edition_lint`
  warns, and the warning stands for the 14 translations of that string.
  *Happened:* offer blurbs ending "confirm the pickup area before booking" (review of 2 November 2026).

| Instead of | Write |
|---|---|
| Plan a Southern Islands half-day with practical advice on ferries, instead of assuming unrestricted island hopping. | Two small islands, one ferry: how to fit St John's and Kusu into a morning, and which crossing to catch back. |
| Group neighbourhood visits without invented timings. | Split the city into east, centre and west days so you are not zigzagging across it. |
| A sensible base with confirmed room features. | Stay near an MRT interchange with a hawker centre downstairs, so early starts and late dinners stay easy. |

The examples show the voice only. Every fact in a real guide still needs its source.

**Translations follow the same voice.** Write as that language's own travel magazines do. Do not
copy the English sentence shape when it reads stiffly. Keep the meaning, every condition and every
number (section 13). The full review and the long-string read check voice as well as meaning.

## 16. Asia-wide pages (content/asia/)

Guides that cover several countries at once, such as the monthly "Where to go in Asia in <Month>" pages, live in `content/asia/`. They are served at `/<lang>/asia/<slug>/`, with a hub at `/<lang>/asia/` that lists them (monthly pages first, in calendar order). The home page and the header menu link to the hub once it has a guide in that language. `asia` is not a country. It has no country card, it is not counted, and it has no calendar or entry-table row.

- The folder has the same shape as a country folder: `registry.json`, `en/<slug>.json`, `<lang>/<slug>.json` overlays, and `photos.json`. The hub copy is in `country.json` and `<lang>/country.json`, and is already written in 15 languages.
- Use the normal article JSON with `kind` "planning" and `region` "". The practical-guide rules in §9 apply: no hotel box and no food box.
- Photos: add them to `content/asia/photos.json` with `tools/photos.py asia ...`. The files go in `site/assets/photos/asia/`. The photo rules in §10 and CLAUDE.md apply unchanged: at least four photos, and none that is already used, or nearly the same as one used, in any other guide, country guides included.
- Links: inline links and `related` use the usual `country/slug` form (`japan/best-time-japan`). Country guides can link back with `asia/<slug>`.
- `coordinates`, if set, must fall inside Asia. Omit them for a page that covers the whole region.
- Translations follow §13 and `tools/translation_numbers.py` as for any guide.

## Finish gate (run before handover)

```bash
python3 tools/article_check.py COUNTRY SLUG     # every article must print OK
python3 tools/edition_lint.py COUNTRY           # 0 errors; every warning fixed or explained in review.notes
python3 tools/edition_lint.py COUNTRY --urls    # optional: source URLs that do not answer 2xx
```

`edition_lint.py` finds the mechanical repeats:

- affiliate pages listed as sources
- "fetched" claims about blocked domains
- attributions ("X lists…") that match no source label
- itinerary night counts that do not match the number of days
- `staySection` or `foodSection` outside the section range
- dark heroes
- too many caution phrases, research notes in reader copy, mobile and webmail contacts
- inline links: more than 2 per paragraph, the same target twice in a section, bare anchors, self-links
- photos reused or near-duplicated from other countries
- review of 2 November 2026 (warnings while the older guides migrate): "when we checked" / "checked on" in the
  body, Viator blurbs that tell the reader to check or confirm before booking, a stay-guide district without
  three named hotels, an itinerary stop that is an area rather than a hotel; sentences whose subject is the
  source are listed as INFO

It does not judge facts; the independent review does that.

Then reread each article and ask:

- Does the answer tell the reader how many nights to book, and where?
- Is every number traceable to a source that states it?
- Does each hotel box and offer match the section it follows?
- Would the reader know every fee, every booking channel and every closure that affects this
  trip?
- Read the answer and one section aloud: does it sound like a well-informed friend, or a legal
  notice? Is each caution said once?
