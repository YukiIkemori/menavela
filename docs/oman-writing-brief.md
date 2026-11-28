# Oman English edition — worker brief (2026-11-28)

You are writing part of MenaVela's Oman edition, English only. Repo: /home/user/menavela (branch
claude/project-thread-y58e0l, already checked out). Oman stays `hidden`; the site stays noindex. Another Claude
thread prechecks afterwards, so record honestly what you could and could not verify.

## Read first
1. /home/user/menavela/CLAUDE.md (Non-negotiables) and AGENTS.md.
2. /home/user/menavela/.claude/skills/menavela-write-english/SKILL.md — follow step 3 ("Write each article") and the
   finish-gate commands for your own slugs. Ignore its Malaysia model paths (not in this repo).
3. /home/user/menavela/docs/english-edition-rules.md — sections 1-12 and 14 are mandatory. Read it fully.
4. MODELS (reviewed AsiaVela guides, read-only, same JSON schema): /home/user/mononippon/asiavela/content/uzbekistan/en/
   Use the matching Uzbekistan guide as the structural model (keys, section count, answer box, FAQs, sources, review,
   offers, hotelBases, food...). Mapping: first-trip-uzbekistan -> first-trip-oman, entry-uzbekistan -> entry-oman,
   money-uzbekistan -> money-oman, transport-uzbekistan -> transport-oman, best-time-uzbekistan -> best-time-oman,
   uzbekistan-trip-cost -> oman-trip-cost, where-to-stay-uzbekistan -> where-to-stay-oman, uzbekistan-food -> oman-food,
   festivals-and-events-uzbekistan -> festivals-and-events-oman, health-and-safety-uzbekistan -> health-and-safety-oman,
   solo-female-travel-uzbekistan -> solo-female-travel-oman, samarkand/bukhara/tashkent -> muscat, nizwa;
   shahrisabz -> jebel-shams, jebel-akhdar, wahiba-sands (day trip / one night); khiva -> sur-and-ras-al-jinz;
   nukus-and-moynaq -> salalah, musandam (remote, advisory); uzbekistan-7-days/-10-days -> itineraries.
   Never copy Uzbekistan facts; the model gives shape only. Never write to /home/user/mononippon.

## Oman plan (21 guides; content/oman/registry.json and country.json exist — do not edit them). See docs/oman-plan.md.
- planning: first-trip-oman, entry-oman, transport-oman, best-time-oman, oman-trip-cost, where-to-stay-oman,
  festivals-and-events-oman, oman-food, money-oman, health-and-safety-oman, solo-female-travel-oman
- destination: muscat, sur-and-ras-al-jinz, wahiba-sands (region muscat-and-the-east); nizwa, jebel-akhdar, jebel-shams
  (region nizwa-and-the-mountains); salalah, musandam (region dhofar-and-musandam)
- itineraries: oman-7-days, oman-10-days
- Gateways: Muscat International (MCT); Salalah (SLL) and Khasab (KHS) only in their own guides.
- Internal links use `oman/<slug>` (e.g. `[Nizwa](oman/nizwa)`); related lists use bare slugs for Oman guides.

## Night splits (fixed; every guide uses these)
- oman-7-days: 7 days / 6 nights, start and end MCT, hire car: Muscat 2, Nizwa 2 (Jebel Shams or Jebel Akhdar as a
  day trip), Wahiba Sands 1 (desert camp, Wadi Bani Khalid on the way), Sur 1 (Ras al Jinz turtle visit in the
  evening), day 7 back to Muscat by the coast road with Wadi Shab and Bimmah Sinkhole, fly out from MCT.
- oman-10-days: 10 days / 9 nights, start and end MCT: Muscat 2, Jebel Akhdar 1, Nizwa 2 (Jebel Shams day trip,
  Bahla and Jabrin), Wahiba Sands 1, Sur 1, Muscat 2 (Wadi Shab on the way back; a Daymaniyat Islands boat day).
- Salalah and Musandam are not in either itinerary (advisory below); the 10-day guide may name them once as
  separate trips with the advisory link.

## Travel advisories (read 2026-11-28 by the coordinator) — use in every guide that routes travel
- France (Dernières minutes, updated 29 Oct 2026): given the regional situation, travel to the Salalah region, Duqm and
  Musandam, and to the Yemen border, is advised against except for an imperative reason ("déconseillé sauf raison
  impérative").
- Canada (6 Aug 2026): avoid non-essential travel to Oman due to the volatile security situation in the region;
  avoid approaching the Yemeni border.
- UK FCDO (updated 18 Nov 2026): regional tensions since conflict began in early 2026, risk of attacks across the region
  at short notice, possible flight cancellations and airspace closures; flash floods in wadis Oct–Mar (check the
  forecast, avoid for a day after heavy rain); no alcohol in public, zero drink-driving; wandering camels on roads.
- Germany (Auswärtiges Amt, 28.11.2026): advises against travel to the Musandam exclave and the immediate Yemen
  border region; warns airspace may close again as in spring 2026. US: travel.state.gov returns 403; do not state it.
- Entry (owner entry-oman): visa-free stay 14 days for listed nationalities (fm.gov.om), not extendable; otherwise
  the tourist e-visa at evisa.rop.gov.om. Link entry-oman for details.
- Shared wording (once per guide, where it changes a booking): "Governments differ: Canada advises against
  non-essential travel to Oman as a whole; France advises against the Salalah region, Duqm, Musandam and the Yemen
  border except for an imperative reason; Germany advises against travel to Musandam and the immediate Yemen
  border region; the UK warns of regional tensions that can close airspace at short notice.
  Read [health and safety](oman/health-and-safety-oman) and your own government's advice before you book."
- salalah and musandam guides are still written, but open with France's advice plainly; they are not linked from
  other guides as recommended stops. No route to the Yemen border or Duqm.

## Shared facts — one owner each; others state the minimum and link
- Entry, visa-free stays / e-visa (evisa.rop.gov.om), passport validity, customs, land borders with the UAE: owner
  entry-oman. Others say "check [entry](oman/entry-oman)" and give no numbers they did not read themselves.
- Hire cars, 4x4 rule and Royal Oman Police checkpoint for Jebel Akhdar, Mwasalat buses, taxis, flights to Salalah and
  Khasab, National Ferries Company to Musandam, distances and drive times: owner transport-oman. Use operators' pages.
- Money (OMR = 1,000 baisa, cards, ATMs, tipping, VAT 5%): owner money-oman. Safety/advisories: health-and-safety-oman.
- Ras al Jinz turtle reserve tickets and times: owner sur-and-ras-al-jinz (rasaljinz-turtlereserve.com / official).
- Ramadan and Eid 2027 dates, National Day: owner festivals-and-events-oman.
- Prices: only from a dated, local official/operator/booking page you read today. A hotel `rate` or a room price in a budget may
  come from the hotel's own page or a booking-site page for that hotel (or "about" with its basis), with the date
  read. Booking sites never supply star ratings, addresses, landmarks, distances or descriptions: use the hotel's site. No invented
  prices, times, hours.

## Research tools
- `cd /home/user/menavela && python3 tools/readpage.py URL "regex"` to read official pages. WebSearch/WebFetch are
  allowed for finding pages. A blocked page (403, bot wall): don't claim it, don't get around it; note it in
  review.notes. Useful official sites: experienceoman.om / mht.gov.om (Ministry of Heritage and Tourism),
  rop.gov.om and evisa.rop.gov.om (Royal Oman Police), omanairports.co (airports), mwasalat.om (buses),
  nfc.om (ferries), cbo.gov.om (Central Bank), omanair.com, salamair.com, mzi.gov.om? (check), met.gov.om (weather).
- Viator returns 403 to scripts: find real product URLs by web search; offers must match the place; never a fact source.
- Photos: `cd /home/user/menavela && MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search oman <slug> "q1" "q2"`,
  LOOK at every contact sheet image (Read tool), `approve` 4+ location-correct photos (first = bright natural hero),
  then open the converted site/assets/photos/oman/<id>-800.webp to check. Photos must not repeat across guides —
  before approving, check content/oman/photos.json for the same sourceTitle used by another guide. The tool locks
  photos.json, so parallel use is safe.
- Itineraries also need content/oman/routemaps/<slug>.json (rules §7; model: uzbekistan routemaps). Skip areamaps.

## Ownership and git
- You own ONLY the files in your assignment (content/oman/en/<slug>.json, your routemaps, your photos via the tool,
  your notes in .work/research/oman/<slug>.md). Do not edit any other file (no site/*.json, no registry).
- Do NOT git commit or push. The coordinator commits.
- review.status "drafted"; review.notes lists pages you could not open, claims resting on search snippets, gaps.
  Do not set factCheckedOn. publishedAt/modifiedAt "2026-11-28"; checkedOn "2026-11-28".

## Finish (per slug)
cd /home/user/menavela && python3 tools/article_check.py oman <slug>   # 0 errors
python3 tools/edition_lint.py oman    # fix errors that are yours; ignore missing guides owned by others
Then reread against rules section 14 and the four questions at the end of the rules.
Time box: finish all your guides within about 90 minutes; a complete, honest guide with open items noted beats a
perfect half-guide. Write and finish one guide completely before starting the next. Report back: per slug, checks
result, photos count, sources count, open items (short).
