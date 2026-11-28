# Egypt files staged until publication

`validate.py` refuses area maps for guides that are not published, so while `egypt` is hidden
these files wait here. At publication (skill `menavela-publish`) move them into place:

- `areamaps/*.json` → `content/egypt/areamaps/`

Region spec: [regions-egypt.json](../area-maps/regions-egypt.json). Cairo and Giza, Upper Egypt, the Red Sea and Alexandria.
Unassigned admin-1 areas are left uncoloured. Point identifiers and coordinates are from OpenStreetMap.
Re-check each map's `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py egypt <slug> en de fi --mobile --out /absolute/path/to/preview`.
