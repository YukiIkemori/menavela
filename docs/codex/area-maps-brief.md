# Brief for Codex: MenaVela area maps and region maps (2026-11-28)

Requested by Yuki. Written by Claude (thread "Have Codex make area maps"), who reviews and merges the PRs.
Repository: `YukiIkemori/menavela`. Read `CLAUDE.md` / `AGENTS.md` first; their rules win over this brief.

## Goal

Give MenaVela the same in-article maps AsiaVela has (AsiaVela: 106 area-map files; MenaVela: only the UAE set
staged so far). The tooling is already in this repo, copied from AsiaVela: **do not write new tools and do not
change `site/areamap.py`, `site/generate.py` or `tools/validate.py`** unless a real bug blocks you (then say so
in the PR). Reference implementation: `YukiIkemori/mononippon` `asiavela/` (read only, never write there).

Read before starting:
- `docs/english-edition-rules.md` section 7a (area maps, region maps, OSM-only coordinates, credit, checks).
- `site/areamap.py` docstring (file format) and `tools/area_map_build.py` docstring (spec format).
- The UAE set, which is the model to copy: specs `docs/research/area-maps/regions-uae.json` and
  `docs/research/area-maps/dubai.json`, background `site/geo/cities/dubai.json`, outputs and README in
  `docs/research/uae-staged/`.

## Important: maps are staged, not placed in content/

All countries are `hidden`. `validate.py` rejects `content/<country>/areamaps/*.json` for unpublished guides.
So, exactly as UAE did: build into `content/<country>/areamaps/` locally, preview, then **move** each output
to `docs/research/<country>-staged/areamaps/<slug>.json` and add/extend `docs/research/<country>-staged/README.md`
(copy the UAE README wording: move into place at publication, re-check `afterSection`, re-run the preview).
Nothing is left in `content/*/areamaps/` in the commit.

## What to make

### PR 1: region maps (5 specs, 15 staged files)

`docs/research/area-maps/regions-<country>.json` with `"scale": "country"` for oman, jordan, egypt, morocco,
turkey. `pages` = `first-trip-<country>`, `best-time-<country>`, `where-to-stay-<country>`, each with the
`afterSection` of the section where that guide first explains the regions (read the English guide in
`content/<country>/en/`). Regions = the 2-6 regions the guides actually use (read all three guides; use the
same region names as the text). Points = the places those guides name, kind `city`, and `gateway` for a city
with an international airport; link `guide` to the country's city guide where one exists. Provinces by ISO
3166-2 code from Natural Earth admin-1. A region the guides do not discuss stays uncoloured.

### PR 2: city area maps (9 specs, up to 9 backgrounds, 9 staged files)

Each guide below has section 0 "where to sleep" that names the areas: the map goes after section 0
(`afterSection: 0`) and shows exactly those areas (3-6), each with its main sight(s) from the guide and its
station / airport / pier / bus terminal as markers.

| Guide | Areas (from section 0 and the guide; confirm against the text) |
|---|---|
| `uae/abu-dhabi` | city centre (Corniche / Qasr Al Hosn), Saadiyat, Yas, Grand Mosque area |
| `oman/muscat` | Mutrah, Old Muscat, Qurum (+ airport side only if the text uses it) |
| `jordan/amman` | Downtown, Jabal Amman / Rainbow St, Jabal al-Weibdeh, Citadel |
| `egypt/cairo` | Downtown / Tahrir, Zamalek, Garden City, Islamic Cairo, Coptic Cairo (Giza is a separate guide) |
| `egypt/luxor` | East bank (Luxor Temple, Karnak), West bank (Valley of the Kings, Hatshepsut, Medinet Habu) |
| `morocco/marrakech` | Medina areas the guide names (Jemaa el-Fnaa, Kasbah, Mouassine...), Gueliz / Majorelle |
| `morocco/fes` | Fes el-Bali (Bab Boujloud, Qarawiyyin / tanneries), Fes el-Jdid, Ville Nouvelle (station) |
| `turkey/istanbul` | Sultanahmet, Sirkeci, Galata / Karaköy, Kadıköy |
| `turkey/cappadocia` | Göreme, Ürgüp, Uçhisar (+ Avanos only if the text uses it) |

Spec `docs/research/area-maps/<slug>.json`, background `site/geo/cities/<city>.json` (`tools/city_geo.py
fetch`, or `fetch-api` if Overpass is blocked; ≤ ~80 KB, 5 decimals, raw data stays in `.work/geo/`).
Small medinas (Fes, Marrakech) may need a smaller `radius`. If no OSM host is reachable for a city, skip that
map and list it as an open item in the PR; never invent coordinates.

Optional, only if time allows and in PR 2 or a PR 3: an airport-to-city map (section 7a "Airport-to-city map")
for a guide whose arrival section already has an airport comparison table. Do not add new fares or times.

## Rules that matter

- **Coordinates from OpenStreetMap only** (Nominatim / `tools/city_geo.py`), every point keeps its `osm` id.
  Check the printed type and place of every Nominatim match (a hotel or shop with the same name is wrong).
  Use a descriptive User-Agent; respect Nominatim's 1 request/second (the tool already sleeps). Never get
  around a 403, rate limit or bot wall.
- **Licensing:** OSM data is ODbL; the caption credit "Map data © OpenStreetMap contributors" linked to
  https://www.openstreetmap.org/copyright is already in `site/ui.json` (`areaMapCredit`, `regionMapCredit`);
  keep it. Natural Earth is public domain. No other map service, no screenshots, no AI images.
- **Names in 15 languages:** every area and point name that differs by language gets `names` for
  en de fr it es sv nl da no fi pl pt cs hu ro, matching the spelling the existing translations of that guide
  use (`content/<country>/<lang>/<slug>.json`). Write them yourself; no machine-translation service.
- **Do not edit article text or translations.** If the text and the map disagree, follow the text and note it.
- Map shows areas and places only; who an area suits stays in the text.
- **Check every map:** `python3 tools/area_map_labels.py COUNTRY SLUG`, then
  `python3 tools/area_map_preview.py COUNTRY SLUG en de fi --mobile --out .work/preview` and look at every PNG
  (en, de/fi, 390 px). Fix every layout warning. Do this before moving the file to the staged folder.
- Update `docs/editions/<country>.md` (one short line per map: built, staged, spec path) and the staged README.

## Build, CI and PR

- Branch `codex/area-maps-regions` (PR 1) and `codex/area-maps-cities` (PR 2), from `main`.
- Locally before pushing: `cd site && python3 generate.py --origin https://menavela.com && python3
  ../tools/validate.py --origin https://menavela.com`, and
  `python3 -m unittest discover -s tools -p 'test_*.py'`. All must pass.
- Open each PR as a **draft**, push fixes together, then mark it ready (that starts the single billed CI run).
  A CI job that fails in 1-2 s with no log is the billing limit: do not re-run, report it.
- Limits per PR: at most 30 new files and 2 MB. Never push to `main`. Do not merge: Claude reviews and merges.
- Everything stays private/noindex: do not change `site/country-policy.json`, `site/firebase.json` (the
  site-wide `X-Robots-Tag: noindex` stays) or any status flag.
- PR body: list each map, its spec, the areas, the OSM lookups you had to correct, open items, and confirm the
  previews were checked (attach or describe the en and 390 px views).

When a PR is ready, tell dots (who tells Claude). Questions go the same way.
