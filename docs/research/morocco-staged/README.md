# Morocco files staged until publication

`validate.py` refuses area maps for guides that are not published, so while `morocco` is hidden
these files wait here. At publication (skill `menavela-publish`) move them into place:

- `areamaps/*.json` → `content/morocco/areamaps/`

Region spec: [regions-morocco.json](../area-maps/regions-morocco.json). Marrakech and the High Atlas, Fes and Meknes, the north, the Sahara and the Atlantic coast. Outlines use Natural Earth’s legacy admin-1 coverage and represent broad travel regions.
The legacy Meknès–Tafilalet region is split north–south, and Marrakech–Tensift is split west–east. These approximate travel boundaries put Meknes with Fes and Essaouira on the Atlantic coast. Unassigned admin-1 areas are left uncoloured. Point identifiers and coordinates are from OpenStreetMap.
Re-check each map's `afterSection` against the reviewed guide, then run
`python3 tools/area_map_preview.py morocco <slug> en de fi --mobile --out /absolute/path/to/preview`.
