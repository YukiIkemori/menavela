# MenaVela status

Updated 2026-11-29. Steps follow chapter 9 of the build guide ("menavela 構築説明書（AsiaVela方式）").
[Yuki] / [dots] marks work that needs an account; dots receives requests through the relay, by way of the
project's dots thread.

## Decided

- Countries: UAE, Oman, Jordan, Egypt, Morocco, Turkey, Saudi Arabia, Qatar, Bahrain. Saudi Arabia, Qatar and Bahrain are registered as hidden and on hold (Yuki, 2026-11-29: German/US advisories). Qatar and Bahrain English drafts by Codex are on main as `drafted`; Saudi Arabia has no guides (dropped).
- Languages: the same 15 as AsiaVela (en de fr it es sv nl da no fi pl pt cs hu ro).
- Domain: menavela.com (registered by Yuki). Separate repository: YukiIkemori/menavela.
- Region pages: `/<lang>/middle-east/`. Brand: MenaVela.
- No country articles yet: the system comes first (Yuki, 2026-11-28).

## A. Preparation

- [x] Copy the generator, tools, skills, rules, runbooks and workflows from AsiaVela; rename to MenaVela.
- [x] Country lists, region names, ISO codes, map bounds and route-map land (`site/geo/land.json`) for the six countries.
- [x] Every account ID moved to `site/partners.json` (affiliate IDs filled with AsiaVela's on 2026-11-29, see B).
- [x] Data files emptied (calendar rows, entry table rows, official sources, ministry pages, affiliate items, redirects, image licences).
- [x] Front page, theme hubs, calendar and entry-table copy rewritten for the region in 15 languages. These
      strings were translated by the same agent that wrote the English. Independent language check done 2026-11-28
      (every rewritten string, 77 per language, by fresh native-level workers; 58 fixes, mostly legal wording in
      terms/privacy, the affiliate disclosure and the entry-table description).
- [x] New logo mark and icons (M).
- [x] CI: draft PRs skipped, `changes` job skips docs-only PRs, `--changed` on PRs, translation-check cache,
      60-minute deploy limit, schedules offset from AsiaVela's. Deploy and domain jobs stay idle until the
      repository variables below exist.
- [ ] [Yuki] Ruleset on `main` (dots drafted it; saving needs Yuki's passkey): PR required, 0 approvals, required check `check`, no force push or deletion,
      "up to date" not required.

## B. Accounts and hosting

- [x] Firebase project and Hosting site `menavela-5d675` on Blaze (dots, 2026-11-28).
- [x] [dots] Workload Identity (limited to the two deploy workflows on `main`) and the four repository variables
      (dots, 2026-11-28). Monitoring SA `menavela-monitor@menavela-5d675.iam.gserviceaccount.com`: no key, no
      project role, GA4 viewer, Search Console restricted viewer. Was: Workload Identity and repository variables: Workload Identity pool for GitHub Actions
      (`YukiIkemori/menavela`); then repository variables `FIREBASE_PROJECT_ID`, `FIREBASE_SITE_ID`
      (also put in `site/firebase.json` `hosting.site`), `GCP_WIF_PROVIDER`, `GCP_SERVICE_ACCOUNT`.
- [ ] [dots/Yuki] Connect menavela.com and www. DNS done (dots, 2026-11-28: Firebase DNS, apex A 199.36.158.100,
      www CNAME menavela-5d675.web.app); HTTPS certificate still pending. Original step: (www → bare domain). The `menavela-domain` workflow registers the
      domain on Hosting and prints the DNS records Firebase wants; the DNS thread sets them.
- [x] Site-wide noindex removed at launch (2026-11-29); each page's robots meta decides (hidden countries, fallbacks and unpublished overlays stay noindex).
- [x] GA4 property 566099608, measurement ID in `site/partners.json` (dots, 2026-11-28).
- [x] Microsoft Clarity project `zkz1h6m82a` for menavela.com (dots, 2026-11-29; Yuki approved adding Clarity),
      in `site/partners.json`. It loads only after its own opt-in, as on AsiaVela.
- [ ] [Yuki] decide consent: keep Clarity's separate opt-in (AsiaVela's separate button collected almost
      nothing) or merge it into one banner with GA4.
- [x] Affiliate IDs in `site/partners.json`: AsiaVela's IDs reused for Stay22, Viator, GetYourGuide, Klook and
      12Go (Yuki, 2026-11-29). The per-link campaign (language, country, article) tells MenaVela sales apart.
      menavela.com is declared in Stay22 (with www) and Klook (dots, 2026-11-29); Klook issued MenaVela its own
      site AID 145553, which replaced AsiaVela's. Viator and GetYourGuide have a single website field and stay as
      they are (Yuki); 12Go has no field, Yuki applied himself.
- [ ] Terms, privacy, contact and editorial policy: copied from AsiaVela (same operator); confirm the public
      contact address and that FormSubmit accepts menavela.com before launch.

## C. First guides (not started, on hold)

- [ ] Per country: `country.json`, `registry.json`, official-sources and entry-table rows, ministry pages in
      `site/readers.json`, country photo (CC 4.0 / CC0 / PD), `make_og.py`.
      Entry-table rows, country photos and OG images: done 2026-11-29, see C2.
- [ ] Place-name table per language for main cities, airports and currencies (AED, OMR, JOD, EGP, MAD, TRY are
      in `tools/translation_currency.json`; check the aliases against the first guides).
- [ ] Strong types first: entry and visa, where to stay, Ramadan and festivals, money and safety.

## C2. Region data (2026-11-29; how it was made and how to maintain it: `docs/region-data.md`)

Done, in all 15 languages, for the six hidden countries (the calendar and entry pages are built only once a
country is public):

- [x] Festival calendar rows, `site/calendar.json`: 120 rows for 2027 (uae 23, oman 17, jordan 14, egypt 19,
      morocco 26, turkey 21): 28 confirmed, 32 provisional, 60 expected, 25 "book early". Event markup for 14
      rows (`site/event-markup.json`), one Klook box (`site/klook.json`).
- [x] Entry table rows, `site/entry-table.json`: 6 rows (visa-free: uae, oman, morocco; visa: jordan, egypt;
      mixed: turkey), each with the reader's own-passport line (`yours`) per language, shown on the entry guides.
- [x] Americas columns, `site/entry-americas.json`: 42 cells (US, CA, MX, BR, AR, CL, CO × 6 countries), 6 notes;
      research note `docs/research/entry-americas-2026-11-29.md`.
- [x] 12Go, `site/twelvego.json`: 22 boxes on 11 routes, `TWELVEGO_PLACES` in `generate.py` (15 places). Links
      carry no ID until `twelveGoId` is in `site/partners.json`.
- [x] Country photos and licence table: `site/image-licenses.json` (6), captions in `site/photo-copy.json`,
      `-480.webp` thumbnails and `site/assets/og/<country>.jpg`.
- [x] Stay boxes, `site/stay-boxes.json`: 19 festival hotel buttons on the six festivals guides, arrival
      cities, short place names.
- [x] Independent check of every row (a verifier per country that did not produce it) and of every translated
      string (a checker per language that did not translate it).

Open:

- [ ] Ramadan 2027 start: the calendar says 8 February (Ramadan 8 February to 8 March, Eid al-Fitr from
      9 March); the country guides say "on or around 7 February" (uae, oman, jordan, egypt, morocco: festivals,
      best-time, first-trip and a few other guides). Align the guides in their next English revision.
- [ ] Other guide disagreements found while checking the data (guides not edited): uae festivals guide gives
      Eid al-Fitr "8 to 11 March" (data 9 to 11) and places the Al Dhafra finale beyond what the release says;
      uae entry guide counts six months from arrival for everyone (Sweden's embassy counts from departure);
      oman jebel-akhdar lacks the 2026 festival edition and the festivals guide the second Isra and Mi'raj of
      2027 (25 December); jordan festivals guide says Run Jordan has no next date (AIMS lists 2 April 2027);
      egypt festivals guide expects the Abu al-Haggag moulid in late January 2027 (no official source, no row);
      turkey antalya says Aspendos is "every summer" (ministry: September); turkey entry guide names only
      Bulgaria and Romania for identity cards (ministry list: 21 countries) and says "most EU countries" for the
      180-day period (11 of 26).
- [ ] 10 Americas cells without a confirmed length of stay (uae and egypt: MX, BR, AR, CL, CO), shown with the
      note "length of stay not confirmed". Fill when an official page states it.
- [ ] `costSummary` is missing in `oman-trip-cost` and `morocco-trip-cost`: the budget hub fails the build as
      soon as those countries are public (launch blocker).
- [ ] Translation overlays of the country guides are `reviewed`, not `published` (step of `menavela-publish`).
- [ ] Calendar `where` texts that are not a guide (e.g. "Emirate of Abu Dhabi") have no per-language field;
      country lists sort accented names last (Ägypten, Égypte). Both cosmetic.
- [ ] Not done: 12Go for Marrakech–Fes and Istanbul–Cappadocia (no schedule read), no 12Go box for Oman;
      `-480` thumbnails for guide photos (`tools/make_thumbs.py`); Commons re-check of 5 of 6 country photos
      (429 on the day); English wording notes in `docs/region-data.md`.

## D. Launch day / E. After launch

- [x] 2026-11-29 (Yuki: publish everything at once): all six countries (159 guides), the 15 region guides (12 months,
      Ramadan, desert camps, travel with kids) and the theme/calendar/entry pages public in all 15 languages.
      Saudi Arabia, Qatar and Bahrain stay hidden (on hold, Yuki 2026-11-29). Travel advice for the six re-read
      on 2026-11-29 (UK, DE, FR, CA; US blocks scripts): unchanged since 2026-11-28.

Search Console: domain + 15 language prefixes verified (dots, 2026-11-28). Otherwise as in the build guide:
per-path noindex, Search Console (domain + 15 language prefixes), sitemaps, Bing and
IndexNow, llms.txt / robots.txt check; then the watch-only thread with daily, weekly and monthly tasks.
Everything reviewed goes live at once in all 15 languages (Yuki, 2026-11-29), not in weekly batches.

## Known gaps from the copy

- 31 unit tests that exercised AsiaVela's real guides (Japan, Thailand, Vietnam...) were removed because
  those guides are not in this repository. Rebuild them on MenaVela guides once they exist; the list is in
  `docs/backlog.md`.
- `tools/edition_lint.py`, the skills and `docs/english-edition-rules.md` still use AsiaVela guides as examples.
