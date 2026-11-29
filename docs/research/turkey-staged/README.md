# Turkey files staged until publication

`validate.py` refuses area maps for guides that are not published, so while `turkey` is hidden
these files wait here. At publication (skill `menavela-publish`) move them into place:

- `areamaps/*.json` → `content/turkey/areamaps/`

Region spec: [regions-turkey.json](../area-maps/regions-turkey.json). Istanbul, Cappadocia, the Aegean and the Turquoise Coast. Municipality-level OSM results replace same-name matches outside the route for Selçuk, Fethiye, Dalaman and Kaş. The Nevşehir marker uses the city municipality.
Unassigned admin-1 areas are left uncoloured. Point identifiers and coordinates are from OpenStreetMap.
Re-check each map's `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py turkey <slug> en de fi --mobile --out /absolute/path/to/preview`.
