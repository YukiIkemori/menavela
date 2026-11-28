# Jordan files staged until publication

`validate.py` refuses area maps for guides that are not published, so while `jordan` is hidden
these files wait here. At publication (skill `menavela-publish`) move them into place:

- `areamaps/*.json` → `content/jordan/areamaps/`

Region spec: [regions-jordan.json](../area-maps/regions-jordan.json). Amman and the north, Dead Sea, Petra and Wadi Rum, and the King’s Highway. The Karak marker uses the OSM town rather than the governorate.
Unassigned admin-1 areas are left uncoloured. Point identifiers and coordinates are from OpenStreetMap.
Re-check each map's `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py jordan <slug> en de fi --mobile --out /absolute/path/to/preview`.
