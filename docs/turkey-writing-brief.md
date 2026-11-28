# Turkey English edition — worker brief (2026-11-28)

You are writing part of MenaVela's Turkey edition, English only. Repo: /home/user/menavela
(branch claude/project-thread-7c8n5d, already checked out — do not switch branches). Turkey stays `hidden`; the site
stays noindex. Another agent will precheck afterwards (skill menavela-precheck-english), so record honestly what you
could and could not verify.

## Read first
1. /home/user/menavela/CLAUDE.md (Non-negotiables) and AGENTS.md.
2. /home/user/menavela/.claude/skills/menavela-write-english/SKILL.md — follow step 3 ("Write each article") and the
   finish-gate commands for your own slugs. Ignore its Malaysia model paths (not in this repo).
3. /home/user/menavela/docs/english-edition-rules.md — sections 1-12 and 14 are mandatory. Read it fully.
4. MODELS (reviewed AsiaVela guides, read-only, same JSON schema): /home/user/mononippon/asiavela/content/uzbekistan/en/
   Use the matching Uzbekistan guide as the structural model (keys, section count, answer box, FAQs, sources, review
   notes, offers, hotelBases, food...). Mapping: first-trip-uzbekistan -> first-trip-turkey, entry-uzbekistan ->
   entry-turkey, money-uzbekistan -> money-turkey, transport-uzbekistan -> transport-turkey, best-time-uzbekistan ->
   best-time-turkey, uzbekistan-trip-cost -> turkey-trip-cost, where-to-stay-uzbekistan -> where-to-stay-turkey,
   uzbekistan-food -> turkey-food, festivals-and-events-uzbekistan -> festivals-and-events-turkey,
   health-and-safety-uzbekistan -> health-and-safety-turkey, solo-female-travel-uzbekistan -> solo-female-travel-turkey,
   samarkand/bukhara/tashkent/khiva -> destinations, shahrisabz -> day-trip style guides, uzbekistan-7-days/-10-days ->
   itineraries (routemaps in /home/user/mononippon/asiavela/content/uzbekistan/routemaps/). Never copy Uzbekistan facts;
   the model gives shape only. Never write to /home/user/mononippon.
5. Jordan (a sister edition drafted today, not yet reviewed) may help with MenaVela-specific details:
   `git show origin/claude/project-thread-jsa4s7:content/jordan/en/petra.json` (read only).

## Turkey plan (21 guides; content/turkey/registry.json and country.json already exist — do not edit them)
See docs/turkey-plan.md. Regions: istanbul-and-marmara (istanbul, canakkale-and-troy), aegean (ephesus-and-selcuk,
pamukkale), turquoise-coast (antalya, fethiye, kas), central-anatolia (cappadocia).
Internal links use `turkey/<slug>` (e.g. `[Cappadocia](turkey/cappadocia)`); related lists use bare slugs.
Use "Turkey" in English text (the state's official name Türkiye may be mentioned once where it matters, e.g. e-Visa
pages, Museum Pass Türkiye). Place names with Turkish letters: İstanbul is written Istanbul; keep Selçuk, Göreme,
Ürgüp, Kaş, Ölüdeniz, Çanakkale, Topkapı with their letters.

## Night splits (coordinator decision) — all guides use these
- turkey-7-days: 7 days / 6 nights: Istanbul 3, Cappadocia 2 (fly IST/SAW -> Kayseri ASR or Nevşehir NAV),
  Selçuk 1 (fly Cappadocia -> Izmir ADB; transfer to Selçuk), day 7 Ephesus then fly out of Izmir ADB.
  If no direct Cappadocia–Izmir flight exists on the airlines' own schedules, the itinerary owner says so and routes via
  Istanbul; do not invent a direct flight.
- turkey-10-days: 10 days / 9 nights: Istanbul 3, Cappadocia 2, Selçuk 2, Pamukkale 1, Fethiye 1, depart Dalaman DLM.
  Selçuk -> Denizli by train (TCDD) then minibus to Pamukkale; Pamukkale -> Fethiye by bus.
- Recommended 7-day trip for the trip-cost guide = turkey-7-days.

## Shared facts — one owner each, others state the minimum and link
- Entry (visa-free lists, e-Visa at evisa.gov.tr, passport validity, Schengen-style 90/180 rules): entry-turkey.
- Museum Pass Türkiye (muze.gov.tr / muzekart.gov.tr) and euro-priced state museum tickets: first-trip-turkey owns the
  pass; each destination owns its own site tickets (Hagia Sophia, Topkapı: istanbul; Göreme Open Air Museum:
  cappadocia; Ephesus and Terrace Houses: ephesus-and-selcuk; Pamukkale-Hierapolis: pamukkale). Ticket prices only
  from the official ministry/site page (muze.gov.tr, Türkiye Kültür Portalı, the site's own page) read today.
- Domestic flights (Turkish Airlines, AJet, Pegasus, SunExpress), buses, TCDD/YHT trains, distances, journey times:
  transport-turkey. Use operators' pages for times; no invented timetables.
- Money (TRY, cards, ATMs, tipping, dynamic currency conversion): money-turkey. Safety/advisories/earthquakes:
  health-and-safety-turkey. Ramadan, bayram and holiday dates: festivals-and-events-turkey (official calendar).
- Prices: only from a dated, local official/operator/booking page you read today. Lira prices change fast with
  inflation: give the date and the source and say whose price it is. A dated hotel rate or room price may come from
  the hotel's own page or a booking-site page for that named hotel (rules: named hotels, "Price each item locally"),
  with the date read; a booking site may NOT supply star ratings, addresses, landmarks, distances or descriptions
  (use the hotel's own site for those). No invented prices, times, hours.

## Advisories (read 2026-11-28) — use in every guide that routes travel
- UK FCDO: against all travel within 10 km of the border with Syria; it also notes regional tensions and that
  airports and airspace can close at short notice.
- Germany (Auswärtiges Amt, Stand 28.11.2026): avoid all non-essential travel to the immediate border areas with
  Syria (Şanlıurfa and Mardin provinces) and with Iraq.
- US State Department (28 Apr 2026): Level 2 overall; Level 4 (do not travel) within 10 km of the Syria and Iraq
  borders; Level 3 (reconsider travel) to 22 south-eastern provinces including Adana, Mersin, Gaziantep, Hatay,
  Kahramanmaraş and Malatya. Canada (29 Sep 2026): avoid all travel within 10 km of the Iraq and Syria borders.
  Details: .work/research/turkey/shared-advisories.md (owner health-and-safety-turkey).
- Consequences (coordinator decision): no route, day trip or recommendation in the south-east or the US Level 3
  provinces; do not route via Adana or Mersin airports; Hatay/Antakya is not a destination. None of the 21 guides is
  in those areas.
- Destination guides (editor feedback): the long sentence changes no booking there, so use ONE short sentence
  instead, e.g. "Advisories for Turkey cover only the far south-east and the borders with Syria and Iraq; see
  [health and safety](turkey/health-and-safety-turkey)." Planning guides and itineraries use the full wording below.
- Shared wording (once per guide that routes travel, where it changes a booking): "The UK, US and Canada advise
  against all travel within 10 km of Turkey's borders with Syria (the US and Canada also Iraq), and the US advises
  reconsidering travel to the south-east provinces (including Adana, Mersin, Gaziantep and Hatay); none of the places
  in this guide is in those areas. Read [health and safety](turkey/health-and-safety-turkey) and your own
  government's advice before you book."

## Research tools
- `cd /home/user/menavela && python3 tools/readpage.py URL "regex"` to read official pages. WebSearch/WebFetch are
  allowed for finding pages. A blocked page (403, bot wall): don't claim it, don't get around it; note it in review.notes.
- Viator returns 403 to scripts: find real product URLs by web search; offers must match the place; never a fact source.
- Photos: `cd /home/user/menavela && MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search turkey <slug> "q1" "q2"`,
  LOOK at every contact sheet image (Read tool), `approve` 4+ location-correct photos (first = bright natural hero),
  then open the converted site/assets/photos/turkey/<id>-800.webp to check. Photos must not repeat across guides —
  before approving, check content/turkey/photos.json for the same sourceTitle used by another guide.
  The tool locks photos.json, so parallel use is safe.
- Itineraries also need content/turkey/routemaps/<slug>.json (rules §7). Skip area maps (areamaps/).

## Ownership and git
- You own ONLY the files in your assignment (content/turkey/en/<slug>.json, your routemaps, your photos via the tool,
  your notes in .work/research/turkey/<slug>.md). Do not edit any other file (no site/*.json, no registry, no docs).
- Do NOT git commit, push, stash, checkout or reset. The coordinator commits. Other workers write in the same tree.
- review.status "drafted"; review.notes lists pages you could not open, claims resting on search snippets, gaps.
  Do not set factCheckedOn. publishedAt/modifiedAt "2026-11-28"; checkedOn "2026-11-28".

## Finish (per slug)
cd /home/user/menavela && python3 tools/article_check.py turkey <slug>   # 0 errors
python3 tools/edition_lint.py turkey    # fix errors that are yours; ignore missing guides owned by others
Then reread against rules section 14 and the four questions at the end of the rules.
Time box: finish all your guides within about 80 minutes; a complete, honest guide with open items noted beats a
perfect half-guide. Report back: per slug, checks result, photos count, sources count, open items (short).
