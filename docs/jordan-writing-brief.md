# Jordan English edition — worker brief (2026-11-28)

You are writing part of MenaVela's first country edition: Jordan, English only. Repo: /home/user/menavela
(branch claude/project-thread-jsa4s7, already checked out). Jordan stays `hidden`; the site stays noindex.
Another agent (Codex) will fact-check afterwards, so record honestly what you could and could not verify.

## Read first
1. /home/user/menavela/CLAUDE.md (Non-negotiables) and AGENTS.md.
2. /home/user/menavela/.claude/skills/menavela-write-english/SKILL.md — you follow step 3 ("Write each article")
   and the finish-gate commands for your own slugs. Ignore its Malaysia model paths (not in this repo).
3. /home/user/menavela/docs/english-edition-rules.md — sections 1-12 and 14 are mandatory. Read it fully.
4. MODELS (reviewed AsiaVela guides, read-only, same JSON schema): /home/user/mononippon/asiavela/content/uzbekistan/en/
   Use the matching Uzbekistan guide for each of yours as the structural model (keys, section count, answer box,
   FAQs, sources, review notes, offers, hotelBases, food...). Mapping: first-trip-uzbekistan -> first-trip-jordan,
   entry-uzbekistan -> entry-jordan, money-uzbekistan -> money-jordan, transport-uzbekistan -> transport-jordan,
   best-time-uzbekistan -> best-time-jordan, uzbekistan-trip-cost -> jordan-trip-cost, where-to-stay-uzbekistan ->
   where-to-stay-jordan, uzbekistan-food -> jordan-food, festivals-and-events-uzbekistan -> festivals-and-events-jordan,
   health-and-safety-uzbekistan -> health-and-safety-jordan, solo-female-travel-uzbekistan -> solo-female-travel-jordan,
   samarkand/bukhara/tashkent -> destinations, shahrisabz -> jerash (day trip), uzbekistan-7-days/-10-days -> itineraries.
   Never copy Uzbekistan facts; the model gives shape only. Never write to /home/user/mononippon.

## Jordan plan (20 guides; content/jordan/registry.json and country.json already exist — do not edit them)
- planning: first-trip-jordan, entry-jordan, transport-jordan, best-time-jordan, jordan-trip-cost, where-to-stay-jordan,
  festivals-and-events-jordan, jordan-food, money-jordan, health-and-safety-jordan, solo-female-travel-jordan
- destination: amman, jerash (region amman-and-north); dead-sea, madaba-and-mount-nebo (region dead-sea-and-kings-highway);
  petra, wadi-rum, aqaba (region petra-and-the-south)
- itineraries: jordan-7-days, jordan-10-days (Dana / Wadi Feynan, Wadi Mujib, Ajloun, desert castles may appear inside
  the 10-day route or as day trips; there is no separate guide for them)
- Gateways: Queen Alia International Airport (AMM), King Hussein International Airport Aqaba (AQJ). Land borders
  (King Hussein/Allenby Bridge, Wadi Araba, Sheikh Hussein) — follow the travel advisories (UK FCDO, US State Dept,
  plus one more such as Germany/Australia/Canada) and write no looser than the strictest; mention the regional
  situation once, plainly, where it changes a booking.
- Internal links use `jordan/<slug>` (e.g. `[Petra](jordan/petra)`), related lists use bare slugs for Jordan guides.

## Shared facts — use the same wording everywhere, link instead of repeating
- Entry, visa on arrival, Jordan Pass, Aqaba Special Economic Zone entry: owned by entry-jordan. Others state the
  minimum and link to [entry](jordan/entry-jordan). Read https://www.jordanpass.jo/Contents/Prices.aspx yourself for figures.
- Petra tickets/hours: owned by petra (official: visitpetra.jo / Petra Development & Tourism Region Authority).
- Buses (JETT and others), car hire, distances, journey times: owned by transport-jordan. Use operators' pages.
- Money (JOD, cards, ATMs, tipping): owned by money-jordan. Safety/advisories: health-and-safety-jordan.
- Prices: only from a dated, local official/operator/booking page you read today. No invented prices, times, hours.

## Research tools
- `cd /home/user/menavela && python3 tools/readpage.py URL "regex"` to read official pages. WebSearch/WebFetch are allowed
  for finding pages. A blocked page (403, bot wall): don't claim it, don't get around it; note it in review.notes.
- Viator returns 403 to scripts: find real product URLs by web search; offers must match the place; never a fact source.
- Photos: `cd /home/user/menavela && MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search jordan <slug> "q1" "q2"`,
  LOOK at every contact sheet image (Read tool), `approve` 4+ location-correct photos (first = bright natural hero),
  then open the converted site/assets/photos/jordan/<id>-800.webp to check. Photos must not repeat across guides —
  before approving, check content/jordan/photos.json for the same sourceTitle used by another guide.
  The tool locks photos.json, so parallel use is safe.
- Itineraries also need content/jordan/routemaps/<slug>.json (rules §7; model: uzbekistan routemaps).
  Skip area maps (areamaps/) — not required for this trial.

## Ownership and git
- You own ONLY the files listed in your assignment (content/jordan/en/<slug>.json, your routemaps, your photos via the
  tool, your notes in .work/research/jordan/<slug>.md). Do not edit any other file (no site/*.json, no registry).
- Do NOT git commit or push. The coordinator commits.
- review.status "drafted"; review.notes lists pages you could not open, claims resting on search snippets, gaps.
  Do not set factCheckedOn. publishedAt/modifiedAt "2026-11-28"; checkedOn "2026-11-28".

## Finish (per slug)
cd /home/user/menavela && python3 tools/article_check.py jordan <slug>   # 0 errors
python3 tools/edition_lint.py jordan    # fix errors that are yours; ignore missing guides owned by others
Then reread against rules section 14 and the four questions at the end of the rules.
Time box: aim to finish all your guides within about 80 minutes; a complete, honest guide with open items noted beats
a perfect half-guide. Report back: per slug, checks result, photos count, sources count, open items (short).

## Advisory facts (from the safety owner, read 2026-11-28; CORRECTED) — use in every guide that routes travel
- Germany (Auswärtiges Amt, 28.11.2026): against travel to the Syrian border area, the north-east and the Iraq border
  region; against non-essential travel to the rest of Jordan.
- France (country page, Sécurité 30 Oct 2026; alert 19 Jul): formally against the Syrian and Iraqi borders; strongly
  against the Azraq and Mafraq regions; against travel EXCEPT FOR AN IMPERATIVE REASON to the city of Ma'an, the strip
  next to the red zones, the border zone with the Palestinian territories, the north-east, and the CITY OF AQABA AND ITS
  SURROUNDINGS (missile/drone debris risk since 17 July). Also: no night driving (esp. Desert Highway, Dead Sea road,
  Amman–Trebil); prefer the better private bus companies (e.g. JETT) over local buses; women advised not to travel alone,
  preferably by day.
- Canada (28 Oct 2026, high degree of caution): no travel within 5 km of the Iraq/Syria borders and east of Ruwaished;
  no non-essential travel to Zarqa and Mafraq governorates; vigilance at Aqaba port and AQJ.
- UK FCDO (18 Nov 2026): against all travel within 3 km of the Syrian border; Israel/West Bank crossings can close at
  no notice; emergency number 911; flash floods Nov–Mar; arrest risk inside Petra outside opening hours.
- Consequences (coordinator decision): no route or day trip to the desert castles (Azraq, Qusayr Amra), Mafraq or
  Umm el-Jimal. Itineraries start and end at AMM and do NOT use Aqaba or AQJ as a base, end point or gateway; Wadi Rum
  is reached from Petra/the Desert Highway, not via Aqaba. Do not plan night driving; schedule drives in daylight.
  The aqaba guide is still written, but opens with France's advice plainly and is not linked as a recommended stop.
  Do not route through Ma'an town (passing on the highway is fine; say nothing more than the facts).
- Shared wording (once per guide, where it changes a booking): "Governments differ: Germany advises against
  non-essential travel to Jordan as a whole; France advises against Aqaba and its surroundings, the city of Ma'an, the
  north-east and the border zone with the Palestinian territories except for an imperative reason, and strongly against
  the Azraq and Mafraq areas; the UK advises against all travel within 3 km of the Syrian border, and Canada against travel within 5 km of
  the Iraqi and Syrian borders and non-essential travel to the Zarqa and Mafraq governorates. Read
  [health and safety](jordan/health-and-safety-jordan) and your own government's advice before you book."

## Night splits (coordinator decision, 2026-11-28) — all guides use these
- jordan-7-days: 7 days / 6 nights, start and end AMM: Amman 2, Petra 2, Wadi Rum 1, Dead Sea 1.
- jordan-10-days: 10 days / 9 nights, start and end AMM: Amman 2 (Jerash day trip), Madaba 1, Dana 1, Petra 2,
  Wadi Rum 1, Dead Sea 2.
## Shared entry facts (owner entry-jordan; reuse, link to entry-jordan)
- Single-entry visa JOD 40 on arrival at QAIA/AQJ and Sheikh Hussein; not at King Hussein/Allenby (e-visa in advance).
- Jordan Pass JOD 70/75/80 (Wanderer/Explorer/Expert = 1/2/3 consecutive Petra days); waives the visa fee if bought
  before arrival and you stay at least two consecutive nights (jordanpass.jo; UK and France say three nights, so we
  advise three). Land-border departure tax JOD 10. Declare cash over JOD 10,000. CBJ 26/11/2026: USD 1 = 0.708-0.710 JOD.
## Shared Petra facts (owner petra, visitpetra.jo read 2026-11-28; details in .work/research/jordan/petra.md)
- Visitors staying a night in Jordan: JD 50 one day, JD 55 two, JD 60 three (consecutive). Day visitors not staying
  overnight: JD 90. Under 12 free by day. Hours 06:00–18:00 (2 Mar–1 Oct 2026), 06:30–17:00 (2 Oct 2026–1 Mar 2027).
- Petra by Night: Sun–Thu 20:30–22:30, JD 30 (petrabynight.jo), not in the Jordan Pass, sold on site on the day.
## Corrections from the precheck (2026-11-28)
- The shared advisory wording above was corrected: the UK line covers the Syrian border only (3 km); Canada's covers
  5 km of both borders plus non-essential travel to Zarqa and Mafraq governorates. Use the corrected sentence.
- "JETT does not run to X" must be checked against https://www.jett.com.jo/api/v2/live-schedule, not the home-page tiles.
- Precheck patterns (Amman): the RJ City Terminal Shuttle is for Royal Jordanian passengers only; the QAIA
  ride-hailing booth names no app (don't name one); JETT fares are per adult (child JOD 7.6 on the Petra route);
  Jerash is "about 45 km" from Amman.
- Auswärtiges Amt: use .../jordaniensicherheit/218008 (the -212756 link redirects elsewhere). Canada also covers all
  areas east of Ruwaished. custodia.org is 403: Vatican News (Jan 2026) is the readable stand-in for Mount Nebo.
- (Corrected) A dated booking-site rate for a named hotel IS allowed (rules: write "about", say it is a booking-site
  rate, keep the date). A booking site may NOT supply stars, addresses, landmarks, distances or descriptions as facts.
  Car hire and flights: operator first, otherwise a dated range from listings.
