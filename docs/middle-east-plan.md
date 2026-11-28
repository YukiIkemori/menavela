# Middle East month guides: plan (2026-11-28)

> Superseded on two points (2026-11-29, see `docs/editions/middle-east.md`): Ramadan 2027 is now "expected to begin on
> or around 8 February 2027" for all six countries (not 7 February for five), and `oman-trip-cost` and
> `morocco-trip-cost` now have a `costSummary`. The text below is kept as written on 2026-11-28.

Twelve region-wide guides, `content/middle-east/en/where-to-go-in-the-middle-east-<month>.json`, served at
`/<lang>/middle-east/<slug>/` with a hub at `/<lang>/middle-east/`. Model: AsiaVela's
`content/asia/en/where-to-go-in-asia-<month>.json` (reference only). The writer's brief is
`docs/middle-east-writing-brief.md`. Nothing is written yet; this plan changes no file under `site/` or `content/`.

Short names below: `BT-x` = `x/best-time-x`, `FE-x` = `x/festivals-and-events-x`, `HS-x` = `x/health-and-safety-x`.
All 125 country guides are `published` with `factCheckedOn` 2026-11-28; all six countries are `hidden`.

## 1. How a region guide builds (read from the code, tested in a scratch copy)

- `site/country-policy.json` `regionPages` already sets slug `middle-east`, `monthPrefix`
  `where-to-go-in-the-middle-east-` and the 15 breadcrumb names. No change needed there.
- `generate.py` `load_country('middle-east')` reads the folder like a country folder, and only when
  `registry.json` exists. Only articles with `review.status == "published"` are loaded. The hub
  (`region_hub`) sorts month guides in calendar order and takes its preview image from the first card.
  Once the hub is live in a language, every country hub and every `best-time-*` guide gets a generated box with
  the twelve month links (`hub_month_links`, `month_links`), and the home theme row and header link to the hub.
- `validate.py` checks the folder like a public country (`check_articles`), with the bounding box
  `SECTION_GEO` (lon -18 to 63, lat 12 to 43). No unit test covers the region.

### Files the region needs

| File | Content | When |
|---|---|---|
| `content/middle-east/registry.json` | 12 rows `{slug, name, kind: "planning", region: "", status}`; `status` `planned` until the file exists (validate fails a row that says `published` with no file) | before writing |
| `content/middle-east/country.json` | hub copy: `title`, `description`, `heading`, `intro`, `label` (link text in the header and home row), `sections: []`, `regions: []` | before writing |
| `content/middle-east/en/<slug>.json` | the 12 guides | writing |
| `content/middle-east/photos.json` | photo ledger; `tools/photos.py approve` creates it | writing |
| `site/assets/photos/middle-east/<id>.webp`, `<id>-800.webp` | written by `photos.py approve` | writing |
| `docs/editions/middle-east.md` | edition log, updated at every handover | writing |
| `content/middle-east/<lang>/country.json` and `<lang>/<slug>.json` | 14 overlays of the hub copy (`title`, `description`, `heading`, `intro`, `label`) and of each guide | translation stage |

Not needed: `routemaps/`, `areamaps/`, `routes.json`, `old-url-map.json`, calendar or entry-table rows, a country
card or front image, a `GEO` entry, an entry in `SLUGS`.

Proposed hub copy (English; 14 translations follow at the translation stage):

- `title`: "Where to go in the Middle East and North Africa by month | MenaVela"
- `heading`: "Where to go, month by month"
- `label`: "Where to go by month"
- `description`: "Month-by-month answers for the UAE, Oman, Jordan, Egypt, Morocco and Turkey: where the weather suits a trip, which holidays fall that month and what to avoid."
- `intro`: "One page per month: the countries and regions whose weather suits a trip, the holidays and festivals that change a booking, the places to leave for another month, and what a day costs."

Registry `name`: "Where to go in the Middle East in January" … "in December" (matches the slug).

### What blocks publishing (not writing)

Tested in a scratch copy with one stub guide:

1. **There is no hidden state for the region.** A region guide with `review.status: "published"` is rendered
   `indexable` and put in the sitemap whatever the country policy says (`generate.py` line 2017:
   `country in PUBLIC_SLUGS or country == REGION`). With all six countries hidden, `validate.py` then fails with
   three kinds of error: "indexable page links to non-public country" for every link to a country guide, "broken
   link /en/middle-east/" (the hub is built only for `UI_LANGS`, which is empty before launch) and "broken link
   /en/editorial-policy/". So before launch the guides must stay `drafted` or `reviewed`: they are then not built at
   all, and the build and validate pass unchanged (tested: 1981 pages, 0 errors).
2. **After launch the same rule holds per country.** Every month guide links to all six countries. While any linked
   country is `hidden`, a published month guide fails validate. Either all six countries go public first, or the
   generator learns to treat the region as hidden (noindex, hub built, links kept) until then. That is a change
   to `site/generate.py` and `tools/validate.py` for the system owner, proposed, not made here.
3. Drafts can be checked now without a build: `tools/article_check.py middle-east <slug>` and
   `tools/edition_lint.py middle-east` both work (a draft's only expected error is "published without
   review.factCheckedOn"). A local preview needs a scratch copy; the recipe is in the brief.

## 2. Photos

- Rule: at least 4 real, location-correct, commercially licensed photos per guide, none reused anywhere on the
  site; 1200 px WebP q75. Plan 4 or 5 per guide (48-60 in all), one per recommended country, hero = the month's
  lead trip, bright and natural.
- Tool: `MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search middle-east <slug> "query"...`, then
  `approve`. It writes `content/middle-east/photos.json` and `site/assets/photos/middle-east/`. The guide's JSON
  file must exist before `approve` (it appends to `photos`). A lock makes parallel writers safe.
- **The tool does not exclude photos already used by the country guides.** `photos.py` compares a candidate only
  with the ledger of its own folder (same Commons title, same SHA-1, dhash distance under 8). `validate.py` also
  checks each folder alone. The six country ledgers hold 634 photos (uae 105, oman 102, jordan 99, egypt 113,
  morocco 112, turkey 103), and a search for "Petra Treasury" will offer the very files `jordan/petra` uses.
  Only `tools/edition_lint.py middle-east` looks across folders, and only as a warning (same Commons `source`, or
  dhash distance of 6 or less). So the writer checks every candidate against all ledgers before approving
  (one-liner in the brief) and treats those two lint warnings as errors.
- Season: a photo must not contradict the month (no snow-free Cappadocia captioned as January). Captions say
  what the image shows; they claim a month only when the Commons date confirms it.
- Pick subjects the country guides did not use up: for example a winter corniche in Muscat, the Karnak columns,
  tulips at Emirgan, the Essaouira ramparts in summer, the Jerash South Theatre, the Göreme valleys in snow.

## 3. Month by month

Ratings are the country guides' own month labels (`BT-x`, "Month by month"). Every number below is quoted from
the guide named; the writer copies the sentence and its source from that guide.

Ramadan and the Eids in 2027, as the guides state them: Ramadan expected to begin on or around **7 February**
(`BT-uae`, `BT-oman`, `BT-jordan`, `BT-egypt`, `BT-morocco`); Turkey's Diyanet calendar gives **8 February to
8 March** (`BT-turkey`, `FE-turkey`). Eid al-Fitr about **9 March** (Ramazan Bayramı 9-11 March in Turkey). Eid
al-Adha about **16 May** (Kurban Bayramı 16-19 May). Hijri New Year about 6 June, the Prophet's birthday about
14 August (`FE-uae`, `FE-oman`, `FE-jordan`, `FE-egypt`, `FE-morocco`). Outside Turkey each date can move by a
day or two with the moon.

| Month | Recommend (why, guide) | Possible with conditions | Steer away (why, guide) |
|---|---|---|---|
| January | **UAE**: coolest month, Dubai highs 24°C (`BT-uae`). **Oman**: Muscat 25°C, Nizwa 26°C, best for the loop; Saiq nights 5°C (`BT-oman`). **Egypt, Nile valley**: Luxor and Aswan about 23°C by day, nights 6-9°C (`BT-egypt`, `egypt/luxor`, `egypt/aswan`). | Morocco: "fair", mild days, cold nights, desert in season (`BT-morocco`, `morocco/merzouga-and-the-sahara`). Hurghada: highs 21.7°C, sea 23.6°C (`BT-egypt`). Dead Sea as the mild night in Jordan (`BT-jordan`). | **Jordan plateau**: coldest and wettest month, Amman 3.6-12.3°C, 63.4 mm, snow possible, flash floods (`BT-jordan`). **Turkey**: Istanbul rain on about 16 days, Nevşehir -3.6°C at night, balloons lose many mornings (`BT-turkey`). Alexandria: wettest month, 52.9 mm (`BT-egypt`). |
| February | **Oman**: Muscat 26°C, "best" (`BT-oman`). **UAE**: 24.6°C, Dubai's wettest month (`BT-uae`). **Egypt**: cool on the Nile; Abu Simbel sun festival 22 February, ticket EGP 1,200, sleep in Abu Simbel (`BT-egypt`, `FE-egypt`, `egypt/abu-simbel`). All three inside Ramadan in 2027. | Morocco: "fair", Ramadan, clocks move to GMT (`BT-morocco`). | **Jordan**: "hard", still cool and wet (`BT-jordan`). **Turkey**: cold plateau, balloons grounded most often in winter (18 days from 5 February 2025) (`BT-turkey`). Red Sea at its coolest, 22.8°C (`BT-egypt`). |
| March | **Morocco**: spring opens in Marrakech, Fes and Ouarzazate; desert still in season (`BT-morocco`). **Jordan**: "good", Amman 6.1-17.2°C, rain on about 8 days (`BT-jordan`). **UAE**: 27.9°C; Dubai World Cup on the last Saturday of March (`BT-uae`, `FE-uae`). **Oman**: Muscat 30°C, rose season begins on Jebel Akhdar (`BT-oman`, `oman/jebel-akhdar`). **Egypt**: Cairo 23-28°C, Luxor about 30°C; dust storms (`BT-egypt`). | Turkey: "fair"; Ramazan Bayramı 9-11 March 2027 and the school break 8-12 March fill buses and flights (`BT-turkey`, `FE-turkey`). | No country is out. Book around Eid al-Fitr (about 9 March 2027) everywhere (`FE-*`). |
| April | **Jordan**: "best", Amman 9.5-22.6°C, rain on about 4 days (`BT-jordan`, `jordan/petra`, `jordan/wadi-rum`). **Morocco**: cities, north and desert all in season (`BT-morocco`). **Turkey**: "best", Istanbul 17.4°C, tulips, Anzac Day 25 April, Göreme on summer hours from 1 April (`BT-turkey`, `FE-turkey`). | Egypt: "good", but Luxor and Aswan reach 35°C, start early; dust storms (`BT-egypt`). UAE: 32.4°C, likely a little cheaper (`BT-uae`). Oman: mountains pleasant (Saiq 24°C), rose harvest to mid-April (`BT-oman`, `oman/jebel-akhdar`). | Oman lowlands: Muscat 35°C, Nizwa 38°C (`BT-oman`). |
| May | **Jordan**: "best", 13.5-27.8°C, rain on fewer than 2 days (`BT-jordan`). **Turkey**: "best", warm on the whole route; May is Cappadocia's wettest month, 57.9 mm (`BT-turkey`). **Morocco**: Marrakech, Fes and the north in season; rose festival at Kelaat M'Gouna (`BT-morocco`, `FE-morocco`). Eid al-Adha about 16 May 2027 and Kurban Bayramı 16-19 May fill rooms and transport in all three (`FE-*`). | Red Sea: Hurghada 22.4-31.8°C, sea 26.1°C (`BT-egypt`, `egypt/hurghada`). Jebel Akhdar: Saiq 29°C (`BT-oman`). | **UAE**: summer begins, 36.8°C, Global Village closes (`BT-uae`). **Oman lowlands**: Muscat 40°C, "too hot for the loop" (`BT-oman`). **Luxor and Aswan**: 39°C (`BT-egypt`). Merzouga: the desert season has ended (`BT-morocco`). |
| June | **Turkey**: sea 23.9°C on the Turquoise Coast; coast fills after 25 June (`BT-turkey`, `turkey/fethiye`, `turkey/kas`). **Morocco, north and Atlantic coast**: Rabat, Tangier and Chefchaouen in season to June; Gnaoua, Fes sacred music, Mawazine (`BT-morocco`, `FE-morocco`, `morocco/essaouira`). **Jordan**: "good", dry, Amman 30.8°C, start Petra early (`BT-jordan`). | Cairo and the Red Sea rather than Upper Egypt (`BT-egypt`). Jebel Akhdar and Jebel Shams, Saiq 31/20°C (`BT-oman`, `oman/jebel-shams`). | **UAE**: 38.8°C, midday break from 15 June (`BT-uae`). **Oman lowlands**: Nizwa 44°C (`BT-oman`). **Luxor and Aswan**: 41°C (`BT-egypt`). Marrakech and the south: summer has begun inland (`BT-morocco`). |
| July | **Turkey, the coast**: sea 26.7°C; hottest and busiest month, 7.1 million foreign visitors in July 2025 (`BT-turkey`, `turkey/antalya`). **Morocco, Atlantic coast and High Atlas**: Essaouira's average summer maximum 21.9°C, Rabat 26.9°C; Toubkal is climbed in summer (`BT-morocco`, `morocco/imlil-and-the-high-atlas`). | Jordan for the Jerash Festival, late July to early August: sleep in Amman, 18.5-32.0°C (`BT-jordan`, `FE-jordan`, `jordan/jerash`). Red Sea with Cairo: sea 28.9°C, Hurghada 35.0°C (`BT-egypt`). Dubai as a short indoor stay with Summer Surprises offers (`BT-uae`, `FE-uae`). | **UAE** 40.6°C; **Oman lowlands**; **Luxor and Aswan** 41.4°C; **Marrakech, Fes, Ouarzazate** (summer maxima 36.3, 33.8, 37.3°C); **Ephesus and Pamukkale** at midday (Izmir 33.3°C, Denizli 34.8°C); Dead Sea shore and Aqaba (39.4°C) (`BT-*`). |
| August | As July: **Turkey's coast** (sea 28.1°C, the warmest) and **Morocco's Atlantic coast**; three Moroccan holidays on 14, 20 and 21 August (`BT-turkey`, `BT-morocco`). | Red Sea at its warmest, 29.8°C (`BT-egypt`). Jerash Festival's first days (`FE-jordan`). Jebel Akhdar, Saiq 30°C, wettest months on the plateau (`BT-oman`). | As July: UAE 40.4°C, nights 29.3°C; Luxor and Aswan 41°C; inland Morocco; Jordan's low ground; Amman 18.6-32.4°C is the hottest month (`BT-*`). |
| September | **Turkey**: "best", sea 27.0°C, crowds thin after August, Cappadocia's walking season resumes; Aspendos festival in September (`BT-turkey`, `FE-turkey`). **Morocco**: autumn season begins in the cities; Rabat and Chefchaouen in season (`BT-morocco`). **Jordan**: "good", 16.6-30.7°C, almost rainless (`BT-jordan`). | Red Sea, sea 29.0°C (`BT-egypt`). Ras al Jinz: hatchlings best seen May to September (`BT-oman`, `oman/sur-and-ras-al-jinz`). | **UAE**: 38.7°C, midday break to 15 September (`BT-uae`). **Oman lowlands**: Nizwa 40°C (`BT-oman`). **Luxor and Aswan**: 39-40°C (`BT-egypt`). Merzouga: desert season starts in October (`BT-morocco`). |
| October | **Jordan**: "best", 13.8-27.1°C (`BT-jordan`). **Morocco**: cities, north and desert all in season (`BT-morocco`). **Turkey**: "best", sea 24.6°C, clear days on the plateau (`BT-turkey`). **Egypt**: heat breaks, Cairo about 30°C, sea 28.0°C; sun festival 22 October (`BT-egypt`, `FE-egypt`). | UAE: beach weather but 35.1°C at midday; Global Village opens (`BT-uae`). Oman: "warm; season opens", Muscat 35°C, Saiq 24°C (`BT-oman`). Luxor and Aswan still 35°C (`BT-egypt`). | Nothing is out; keep long midday walks out of the Gulf lowlands. |
| November | **Egypt**: "best", Luxor and Aswan 29°C, Cairo 25°C, sea 26.5°C (`BT-egypt`). **UAE**: "best", 30.5°C (`BT-uae`). **Oman**: Muscat 30°C, Nizwa 32°C; National Day 20-21 November is a long weekend, book the camp early (`BT-oman`, `FE-oman`). **Morocco**: last month of the autumn season in Marrakech and Fes, desert in season (`BT-morocco`). | Jordan: pleasant in the first half, then rain and the flash-flood season (`BT-jordan`). Turkey: quiet, half October's visitors; Istanbul 78.1 mm on about 11 days, sea 21.4°C (`BT-turkey`). | The Turquoise Coast as a beach trip (boat days end 31 October) (`BT-turkey`, `turkey/kas`). Jordan's wadis after rain (`BT-jordan`). |
| December | **UAE**: 26.2°C, the month Abu Dhabi's tourism department rates best; National Day 2 December, the Grand Prix, Liwa festival, New Year: book rooms first (`BT-uae`, `FE-uae`, `uae/liwa`). **Oman**: "best", Muscat 27°C (`BT-oman`). **Egypt**: mild on the Nile; Christmas and New Year are the busiest weeks (`BT-egypt`). | Morocco: "fair", mild coast and desert days, cold nights, rain in the north (`BT-morocco`). Konya's Şeb-i Arus ceremonies each December as a two-night trip (`FE-turkey`). Dead Sea (`BT-jordan`). | **Turkey**: wettest month in Istanbul (99.2 mm) and on the coasts (Antalya 250.9 mm), snow possible in Cappadocia (`BT-turkey`). **Jordan plateau**: 5.2-14.4°C, rain, cold nights in Wadi Rum (`BT-jordan`). |

Crowds and prices, as far as the guides state them: Turkey's foreign-visitor counts by month (`BT-turkey`); Abu Dhabi
"April and May slightly cheaper" and Dubai Summer Surprises offers (`BT-uae`); Egypt's busy Christmas and New Year
weeks (`BT-egypt`); the Eid and bayram weeks everywhere (`FE-*`). No guide gives hotel price levels by month, so
the month guides make no price claim beyond these.

### Travel advice the month guides must respect

A month guide never recommends a place the country edition avoids, and states each country's advice once, in that
country's section, in the wording of its guide, with a link to the health-and-safety guide.

- **Jordan** (`HS-jordan`): Germany advises against non-essential travel to all of Jordan. France advises against
  Aqaba and its surroundings, the city of Ma'an, the north-east and the border zone with the Palestinian
  territories except for an imperative reason, and strongly against the Azraq and Mafraq areas. The UK advises
  against all travel within 3 km of the Syrian border; Canada within 5 km of the Iraqi and Syrian borders. No
  Aqaba as a base or Red Sea stay, no desert castles, no night driving. Recommend only Amman, Jerash, Madaba,
  the Dead Sea, Petra and Wadi Rum.
- **Egypt** (`HS-egypt`): the UK's lines cover the Libyan border, North Sinai, northern South Sinai, east of the
  Suez Canal in Ismailiyah and the Western Desert, and leave out Luxor, Qina, the Valley of the Kings, Aswan and
  Abu Simbel. Recommend only places with a guide: Cairo, Giza, Alexandria, Luxor, Aswan, Abu Simbel, Hurghada, a
  Nile cruise. No Sinai, Siwa or Western Desert as a recommendation, and no night road transfer (the sun
  festival means a night in Abu Simbel).
- **Turkey** (`HS-turkey`): the UK advises against all travel within 10 km of the Syrian border; Germany against
  non-essential travel to the border areas with Syria and Iraq; Canada within 10 km of both borders and
  non-essential travel to Hakkari and Şırnak. The guides' routes are far from these; recommend no place in the
  south-east.
- **Oman** (`HS-oman`, `BT-oman`): Canada advises against non-essential travel to Oman as a whole. France advises
  against the Salalah region, Duqm and Musandam except for an imperative reason; Germany against Musandam. So
  the khareef in Salalah (June to September) and Musandam (winter) are never lead recommendations; the summer
  guides mention the khareef only with France's advice, as `BT-oman` does.
- **UAE** (`HS-uae`): Germany advises against non-essential travel to the UAE; the UK warns of airspace closures
  at short notice. Use the flexible-fares sentence of `FE-uae`.
- **Morocco** (`HS-morocco`): no advice against the country; lines cover Western Sahara and the Algerian border.
  Merzouga lies near that border: keep `HS-morocco`'s sentence about checking the camp's location.

## 4. Order of work

1. Coordinator: create `registry.json` and `country.json` (section 1), open `docs/editions/middle-east.md`.
2. Twelve writers, one month each, from `docs/middle-east-writing-brief.md`; status `drafted`.
3. Precheck and independent review as for a country (`menavela-precheck-english`, `menavela-review-english`);
   the checker never wrote the guide. One reviewer reads all twelve side by side for contradictions (a place
   recommended in one month with a number that another month uses against it).
4. Translation into 14 languages plus the 14 hub `country.json` overlays.
5. Publish only when section 1's blockers are solved. 12 guides in 15 languages are 180 URLs plus 15 hubs, so
   four to six weekly batches under the 30-50 URLs rule; start with the months readers are booking for.

## 5. Risks and open questions

1. **Publishing blocker** (section 1): the generator needs a hidden mode for the region, or the guides wait until
   all six countries are public. Decide before the translation stage.
2. **Yearly upkeep.** AsiaVela removed year-specific dates from its month guides (Yuki, 2 November 2026: no
   yearly rewrite). Ramadan cannot be handled that way: it decides February and March in 2027 and starts about
   eleven days earlier each year (`BT-jordan`), so it reaches January soon after. Proposal: one dated paragraph per affected guide ("In 2027 …") in a section with `asOf`, so
   the yearly refresh is one paragraph in February, March and May; `tools/freshness.py` will list them.
3. **Ramadan start differs between guides**: "on or around 7 February" in five countries, 8 February in Turkey
   (Diyanet). Both are sourced; the month guides must say which country each date belongs to.
4. **Daily costs.** AsiaVela's month guides quote a mid-range day from each trip-cost guide through
   `tools/theme_data.cost_row`. That works for the UAE (EUR 105), Jordan (EUR 115), Egypt (EUR 165, a 10-day route
   with a cruise) and Turkey (EUR 180). `oman-trip-cost` and `morocco-trip-cost` have no `costSummary`, so
   `cost_row` fails for them. Add `costSummary` to those two guides first (a content change outside this plan),
   or the month guides quote their totals as written (OMR 275 for seven days; MAD 11,200, about EUR 1,020, for
   ten days).
5. **Monthly climate numbers are uneven.** `BT-uae` and `BT-oman` give all twelve months. `BT-jordan` lacks
   February; `BT-egypt` and `BT-turkey` give January, April, July and October in tables plus scattered months
   (Hurghada and the Red Sea are complete); `BT-morocco` gives only seasonal normals. For a missing month the
   writer either stays with the guide's wording or opens the guide's own source (WMO World Weather pages, MGM,
   Morocco's weather service) and cites it with a new `checkedOn`.
6. **Title wording.** The slug says "Middle East"; half the countries are in North Africa or straddle Europe.
   Proposal: `name` and `title` follow the slug ("Where to go in the Middle East in April: …"), and the intro
   names the six countries in its first sentence. Yuki may prefer "Middle East and North Africa" in the title
   (it fits the 75-character limit only with a short hook).
7. **Photo reuse** is not machine-enforced across folders (section 2).
8. **Advisories move.** The health-and-safety guides were read on 2026-11-28. A month guide that repeats an
   advisory sentence must be updated with the country guide; keep the wording identical so a search finds it.
9. Six countries give fewer real choices than AsiaVela's 24: in July and August only Turkey's coast and Morocco's
   Atlantic coast are plain recommendations. Those guides should say so rather than pad the list.
