# UAE files staged until publication

`validate.py` refuses route rows and area maps for guides that are not published, so while `uae` is hidden
these files wait here. At publication (skill `menavela-publish`) move them into place:

- `routes.json` -> `content/uae/routes.json`
- `areamaps/*.json` -> `content/uae/areamaps/`

Specs stay in `docs/research/area-maps/` (`regions-uae.json`, `dubai.json`); the Dubai background is
`site/geo/cities/dubai.json`. Re-check each map's `afterSection` against the reviewed guides, then run
`tools/area_map_preview.py uae <slug> en de --mobile`.

## City area map

- [`abu-dhabi`](../area-maps/abu-dhabi.json), with OSM background `site/geo/cities/abu-dhabi.json`. City centre, Saadiyat, Yas and the Grand Mosque. The museum footprint extends onto the waterfront; its outline uses a wider coastal tolerance.

Re-check `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py uae <slug> en de fi --mobile --out /absolute/path/to/preview`.
