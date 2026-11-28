# Oman files staged until publication

`validate.py` refuses area maps for guides that are not published, so while `oman` is hidden
these files wait here. At publication (skill `menavela-publish`) move them into place:

- `areamaps/*.json` → `content/oman/areamaps/`

Region spec: [regions-oman.json](../area-maps/regions-oman.json). Muscat, Nizwa, Sharqiyah, Salalah and Musandam. Khasab uses a city marker; the guide documents the domestic Muscat–Khasab service.
Unassigned admin-1 areas are left uncoloured. Point identifiers and coordinates are from OpenStreetMap.
Re-check each map's `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py oman <slug> en de fi --mobile --out /absolute/path/to/preview`.
