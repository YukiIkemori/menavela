"""Regression checks for province splits and the three staged Morocco maps."""
import ast
import itertools
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
from areamap import inside

try:
    from shapely.geometry import Polygon, box
    from shapely.ops import unary_union
except ImportError:
    Polygon = None

MAPS = ROOT / 'docs' / 'research' / 'morocco-staged' / 'areamaps'
EXPECTED = {
    'meknes': 'fes-and-meknes',
    'fes': 'fes-and-meknes',
    'merzouga': 'the-sahara',
    'essaouira': 'atlantic-coast',
    'marrakech': 'marrakech-and-the-high-atlas',
}


def morocco_maps():
    for slug in ('first-trip-morocco', 'best-time-morocco', 'where-to-stay-morocco'):
        yield slug, json.loads((MAPS / f'{slug}.json').read_text())


def rings(area):
    return [area['shape'], *area.get('more', [])]


class StagedMoroccoMapsTests(unittest.TestCase):
    def test_markers_are_in_the_intended_colored_region(self):
        for slug, data in morocco_maps():
            with self.subTest(guide=slug):
                points = {p['id']: p for p in data['points']}
                for point_id, expected in EXPECTED.items():
                    self.assertEqual(points[point_id]['area'], expected)
                for point in points.values():
                    colors = [area['id'] for area in data['areas']
                              if any(inside(point['at'], ring) for ring in rings(area))]
                    self.assertEqual(colors, [point['area']], point['id'])

    @unittest.skipIf(Polygon is None, 'Shapely is required for geometry checks')
    def test_rendered_region_polygons_do_not_overlap(self):
        for slug, data in morocco_maps():
            with self.subTest(guide=slug):
                shapes = {a['id']: unary_union([Polygon(r) for r in rings(a)]) for a in data['areas']}
                for (left, a), (right, b) in itertools.combinations(shapes.items(), 2):
                    self.assertEqual(a.intersection(b).area, 0, (left, right))


@unittest.skipIf(Polygon is None, 'Shapely is required for geometry checks')
class ProvinceClaimsTests(unittest.TestCase):
    def test_clip_partitions_the_province_shape_and_rejects_overlap(self):
        # Load the pure helper without invoking the builder's CLI or reading its OSM cache.
        path = ROOT / 'tools' / 'area_map_build.py'
        tree = ast.parse(path.read_text())
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'province_claims')
        scope = {'sbox': box}
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), 'exec'), scope)
        claims = scope['province_claims']

        province = Polygon([(0, 0), (4, 0), (2, 4), (0, 3)])
        areas = [
            {'id': 'left', 'provinces': ['AA-01'], 'clip': {'AA-01': [0, 0, 2, 4]}},
            {'id': 'right', 'provinces': ['AA-01'], 'clip': {'AA-01': [2, 0, 4, 4]}},
        ]
        result = claims({'AA-01': province}, areas)
        left, right = (result[a['id']]['AA-01'] for a in areas)
        self.assertTrue(left.union(right).equals(province))
        self.assertEqual(left.intersection(right).area, 0)
        self.assertTrue(left.equals(province.intersection(box(0, 0, 2, 4))))
        areas[1]['clip']['AA-01'] = [1, 0, 4, 4]
        with self.assertRaisesRegex(ValueError, 'overlapping claims'):
            claims({'AA-01': province}, areas)
