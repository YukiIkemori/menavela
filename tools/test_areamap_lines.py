"""Airport-map lines preserve real-stop order and do not crowd the SVG with service names.

The geometries here are synthetic unit-test fixtures, not coordinates for published maps.
"""
import ast
from html import escape
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
import areamap
from routemap import PAD

UI = json.loads((ROOT / 'site' / 'ui.json').read_text())
GEO = {'bbox': [-180, -85, 180, 85], 'land': [], 'water': []}


def airport_map():
    return {
        'city': 'test-airports', 'bbox': [139, 35, 140, 36], 'areas': [],
        'afterSection': 0, 'legend': 'nw',
        'points': [
            {'id': 'airport', 'name': 'Test Airport', 'at': [139.85, 35.85],
             'kind': 'airport', 'label': 'w', 'osm': 'way/1'},
            {'id': 'middle', 'name': 'Middle Station', 'at': [139.6, 35.5],
             'kind': 'station', 'label': 'e', 'osm': 'node/2'},
            {'id': 'city', 'name': 'City Station', 'at': [139.2, 35.2],
             'kind': 'station', 'label': 'e', 'osm': 'node/3'},
        ],
        'lines': [{'mode': 'train', 'via': ['airport', 'middle', 'city'],
                   'name': 'Airport train', 'names': {'de': 'Flughafenzug'}}],
    }


def legacy_map():
    m = airport_map()
    m.pop('lines')
    m['areas'] = []
    for i, (p, color) in enumerate(zip(m['points'], 'abc')):
        x, y = p['at']
        aid = 'area-' + p['id']
        m['areas'].append({'id': aid, 'name': 'Area ' + p['id'], 'color': color,
                           'shape': [[x - .04, y - .04], [x + .04, y - .04], [x, y + .04]]})
        p['area'] = aid
    return m


def helper_function(filename, name):
    """Load a pure serializer without running its CLI or making OSM requests."""
    tree = ast.parse((ROOT / 'tools' / filename).read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
    scope = {'json': json}
    exec(compile(ast.Module(body=[node], type_ignores=[]), filename, 'exec'), scope)
    return scope[name]


class AreaMapLinesTests(unittest.TestCase):
    def setUp(self):
        self.geo = patch.object(areamap, 'city_geo', return_value=GEO)
        self.geo.start()
        self.addCleanup(self.geo.stop)

    def test_lines_can_replace_areas_but_do_not_weaken_legacy_area_check(self):
        self.assertEqual(areamap.check(airport_map(), 1), [])
        self.assertEqual(areamap.check(legacy_map(), 1), [])
        m = airport_map()
        m.pop('lines')
        self.assertTrue(any('needs 2-6 areas' in e for e in areamap.check(m)))
        m['lines'] = []
        self.assertTrue(any('needs 2-6 areas' in e for e in areamap.check(m)))

    def test_city_guide_can_map_two_areas(self):
        m = legacy_map()
        m['areas'] = m['areas'][:2]
        m['points'] = m['points'][:2]
        self.assertEqual(areamap.check(m, 1), [])
        m['areas'] = m['areas'][:1]
        m['points'] = m['points'][:1]
        self.assertTrue(any('needs 2-6 areas' in e for e in areamap.check(m)))

    def test_country_map_can_use_two_regions_but_not_transport_lines(self):
        m = legacy_map()
        m['scale'] = 'country'
        m.pop('city')
        m['areas'] = m['areas'][:2]
        m['points'] = m['points'][:2]
        self.assertEqual(areamap.check(m), [])
        m['lines'] = airport_map()['lines']
        self.assertTrue(any('only supported on city maps' in e for e in areamap.check(m)))

    def test_bad_lines_report_input_errors(self):
        invalid = [
            ({'mode': 'teleport'}, 'mode'),
            ({'via': ['airport', 'missing']}, 'unknown point'),
            ({'via': ['airport']}, 'at least two point ids'),
            ({'via': ['airport', 'airport']}, 'consecutive via points'),
            ({'via': ['airport', {'bad': 'id'}]}, 'at least two point ids'),
            ({'name': ''}, 'no name'),
            ({'names': ['not a dictionary']}, 'names must map'),
        ]
        for change, expected in invalid:
            with self.subTest(change=change):
                m = airport_map()
                m['lines'][0].update(change)
                self.assertTrue(any(expected in e for e in areamap.check(m)))
        m = airport_map()
        m['lines'] = 'invalid'
        self.assertTrue(any('lines must be a list' in e for e in areamap.check(m)))

    def test_line_joins_stops_in_order_using_route_map_stroke(self):
        m = airport_map()
        lay = areamap.layout(m, 'en', UI['en'], lambda *_: None, 'japan')
        frame = lay['frame']
        self.assertEqual(lay['lines'][0][1], [frame.xy(p['at']) for p in m['points']])
        html = areamap.render(m, 'japan', 'en', UI['en'], lambda *_: None)
        d = 'M' + 'L'.join(f'{x:.1f},{y:.1f}' for x, y in lay['lines'][0][1])
        self.assertIn(f'd="{d}" class="am-line"', html)
        self.assertIn(areamap.STROKE['train'], html)
        self.assertNotIn('Q', d)
        self.assertNotIn('C', d)

    def test_translated_service_key_is_below_svg_and_html_escaped(self):
        m = airport_map()
        m['lines'][0]['names']['de'] = 'Zug <Flughafen> & Stadt'
        html = areamap.render(m, 'japan', 'de', UI['de'], lambda *_: None)
        svg, key = html.split('</svg>', 1)
        self.assertNotIn('Zug &lt;Flughafen&gt;', svg)
        self.assertIn('Zug &lt;Flughafen&gt; &amp; Stadt — Zug', key)
        self.assertIn(UI['de']['airportMapCaption'], html)
        self.assertIn(UI['de']['routeMapTitle'] + ': Test Airport', svg)

    def test_many_options_share_compact_mode_legend(self):
        m = airport_map()
        one = areamap.layout(m, 'en', UI['en'], lambda *_: None, 'japan')
        m['lines'] = [dict(m['lines'][0], name='Long airport service ' + str(i)) for i in range(10)]
        ten = areamap.layout(m, 'en', UI['en'], lambda *_: None, 'japan')
        self.assertEqual(one['legend'], ten['legend'])
        self.assertEqual(ten['lineModes'], ['train'])
        html = areamap.render(m, 'japan', 'en', UI['en'], lambda *_: None)
        self.assertEqual(html.count('<li '), 10)

    def test_duplicate_localized_service_keys_do_not_remove_branches(self):
        m = airport_map()
        m['lines'].append({'mode': 'train', 'via': ['airport', 'city'],
                           'name': 'Airport train branch', 'names': {'de': 'Flughafenzug'}})
        html = areamap.render(m, 'japan', 'de', UI['de'], lambda *_: None)
        self.assertEqual(html.count('class="am-line"'), 2)
        self.assertEqual(html.count('<li '), 1)
        english = areamap.render(m, 'japan', 'en', UI['en'], lambda *_: None)
        self.assertEqual(english.count('<li '), 2)

    def test_mode_legend_extent_is_used_for_collision_warnings(self):
        m = airport_map()
        lay = areamap.layout(m, 'en', UI['en'], lambda *_: None, 'japan')
        x, y, w, h, _ = lay['legend']
        f = lay['frame']
        # Put a marker in the bottom route-mode row, not one of the marker-kind rows.
        px, py = x + w / 2, y + h - 10
        m['points'][0]['at'] = [f.box[0] + (px - PAD) / (f.k * f.s),
                                f.box[3] - (py - PAD) / f.s]
        self.assertTrue(any('legend covers airport' in e for e in
                            areamap.overlaps(m, 'en', UI['en'], lambda *_: None)))

    def test_manual_point_label_uses_its_own_collision_box_and_leader(self):
        m = airport_map()
        m['points'][0]['labelAt'] = [139.45, 35.8]
        lay = areamap.layout(m, 'en', UI['en'], lambda *_: None, 'japan')
        lb = next(lb for lb in lay['labels'] if lb.get('id') == 'airport')
        self.assertEqual((lb['x'], lb['y']), lay['frame'].xy(m['points'][0]['labelAt']))
        self.assertEqual(len(lay['leaders']), 1)
        html = areamap.render(m, 'japan', 'en', UI['en'], lambda *_: None)
        self.assertIn('class="am-leader"', html)
        m['points'][0]['labelAt'] = [141, 37]
        self.assertTrue(any('labelAt outside' in e for e in areamap.check(m)))

    def test_existing_and_airport_maps_can_coexist(self):
        data = {'maps': [legacy_map(), airport_map()]}
        self.assertEqual(areamap.check(data, 1), [])
        self.assertEqual(len(areamap.maps_of(data)), 2)
        with patch.object(areamap, 'load', return_value=data['maps']):
            figures = areamap.figures('japan', 'test', 'en', UI['en'], lambda *_: None)
        self.assertEqual(len(figures[0]), 2)
        self.assertNotIn('am-line-key', figures[0][0])
        self.assertIn(escape(UI['en']['areaMapCaption']), figures[0][0])
        self.assertIn('id="area-map-2"', figures[0][1])

    def test_caption_exists_in_all_fifteen_languages(self):
        self.assertEqual(len(UI), 15)
        self.assertTrue(all(u['airportMapCaption'].strip() for u in UI.values()))

    def test_helper_serializers_keep_transport_and_manual_label_fields(self):
        m = airport_map()
        m['points'][0]['labelAt'] = [139.45, 35.8]
        for filename in ['area_map_build.py', 'area_map_labels.py']:
            with self.subTest(filename=filename):
                result = json.loads(helper_function(filename, 'dump')(m))
                self.assertEqual(result['lines'], m['lines'])
                self.assertEqual(result['points'][0]['labelAt'], m['points'][0]['labelAt'])
        rows = helper_function('area_map_build.py', 'point_rows')(m['points'])
        self.assertEqual(rows[0]['labelAt'], m['points'][0]['labelAt'])


if __name__ == '__main__':
    unittest.main()
