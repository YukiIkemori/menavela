"""Itinerary navigation follows explicit visits, preserving transport map markers."""
import ast
import copy
import json
import re
from pathlib import Path
import sys
import unittest

from itinerary_stops import itinerary_stop_errors, itinerary_stop_targets
from itinerary_stops_report import collect, destination_rows

ROOT = Path(__file__).resolve().parents[1]


def generator_index(countries):
    # Run the actual generator entry point without building pages or loading global data.
    tree = ast.parse((ROOT / 'site' / 'generate.py').read_text())
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'itinerary_index')
    scope = {'COUNTRIES': countries, 'itinerary_stop_targets': itinerary_stop_targets}
    exec(compile(ast.Module(body=[node], type_ignores=[]), 'generate.py', 'exec'), scope)
    return scope['itinerary_index']()


def guide(slug, status='published', kind='destination'):
    return {'slug': slug, 'review': {'status': status}, 'kind': kind}


class ItineraryStopsTests(unittest.TestCase):
    def test_jeju_airport_advice_never_becomes_a_seoul_stop(self):
        korea = guide('south-korea-5-days', kind='itineraries')
        korea.update(stops=['seoul', 'suwon'], sections=[{'paragraphs': [
            'USIM cards are sold at [Jeju](south-korea/jeju) airport.']}])
        actual_jeju = guide('south-korea-14-days', kind='itineraries')
        countries = {'south-korea': {'articles': [korea, actual_jeju],
                     'routemaps': {'south-korea-14-days': {'stops': [{'guide': 'jeju'}]}}}}
        index = generator_index(countries)
        self.assertEqual(index[('south-korea', 'jeju')], [('south-korea', 'south-korea-14-days')])
        self.assertIn(('south-korea', 'south-korea-5-days'), index[('south-korea', 'suwon')])
        self.assertEqual(itinerary_stop_targets({'sections': korea['sections']}), [])

    def test_transfer_ref_is_excluded_without_changing_transport_data(self):
        route = {'stops': [{'id': 'taipei', 'guide': 'taipei', 'at': [121.5, 25]}],
                 'via': [{'id': 'wuri', 'guide': 'taichung', 'at': [120.6, 24.1], 'indexGuide': False},
                         {'id': 'outing', 'guide': 'jiufen', 'at': [121.8, 25.1]}],
                 'legs': [{'mode': 'train', 'path': ['taipei', 'wuri']}]}
        before = copy.deepcopy(route)
        self.assertEqual(itinerary_stop_targets({}, route), ['taipei', 'jiufen'])
        self.assertEqual(route, before)
        self.assertEqual(route['legs'][0]['path'], ['taipei', 'wuri'])
        index = generator_index({'taiwan': {'articles': [guide('week', kind='itineraries')],
                                           'routemaps': {'week': route}}})
        self.assertNotIn(('taiwan', 'taichung'), index)
        self.assertIn(('taiwan', 'jiufen'), index)


    def test_missing_metadata_and_bad_explicit_targets_are_rejected(self):
        itinerary = guide('week', kind='itineraries')
        published = {'test/city': guide('city'), 'other/city': guide('city'),
                     'test/draft': guide('draft', status='drafted'),
                     'test/planning': guide('planning', kind='planning')}
        self.assertTrue(itinerary_stop_errors('test', itinerary, None, published))
        for stops in ([], 'city', ['missing'], ['draft'], ['planning'], [42], ['city', 'test/city'], ['week']):
            with self.subTest(stops=stops):
                self.assertTrue(itinerary_stop_errors('test', {**itinerary, 'stops': stops}, None, published))
        self.assertEqual(itinerary_stop_errors('test', {**itinerary, 'stops': ['city', 'other/city']}, None, published), [])

    def test_drafted_visited_map_label_does_not_gain_persistent_exclusion(self):
        route = {'stops': [{'id': 'udawalawe', 'guide': 'udawalawe'}]}
        itinerary = guide('sri-lanka-14-days', kind='itineraries')
        self.assertEqual(itinerary_stop_errors('sri-lanka', itinerary, route, {}), [])
        self.assertEqual(itinerary_stop_targets(itinerary, route), ['udawalawe'])
        self.assertNotIn('indexGuide', route['stops'][0])
        bad = {'stops': route['stops'], 'via': [{'guide': 'city', 'indexGuide': 'false'}]}
        self.assertTrue(itinerary_stop_errors('sri-lanka', itinerary, bad, {}))




    def test_destination_report_matches_rendered_index_and_related_lists(self):
        published = {'test/city': {**guide('city'), 'related': [
            'missing', 'same-trip', 'other/cross-related', 'hidden/related-trip',
            'planning-a', 'planning-b', 'other/seventh-trip']},
            'test/capped': guide('capped'), 'hidden/city': guide('city')}
        for key in ('test/same-trip', 'test/local-index', 'other/cross-related',
                    'other/cross-index', 'other/seventh-trip', 'hidden/related-trip',
                    'hidden/index-only', 'hidden/own-trip'):
            published[key] = guide(key.split('/')[1], kind='itineraries')
        for slug in ('planning-a', 'planning-b'):
            published[f'test/{slug}'] = guide(slug, kind='planning')
        itineraries = [{'itinerary': key, 'indexTargets': ['test/city']}
                       for key in published if published[key].get('kind') == 'itineraries']
        itineraries.append({'itinerary': 'other/unavailable', 'indexTargets': ['test/city']})
        itineraries.append({'itinerary': 'hidden/own-trip', 'indexTargets': ['hidden/city']})
        for i in range(6):
            key = f'test/cap-{i}'
            published[key] = guide(f'cap-{i}', kind='itineraries')
            itineraries.append({'itinerary': key, 'indexTargets': ['test/capped']})
        rows = {row['destination']: row for row in destination_rows(
            published, itineraries, {'test': 'public', 'other': 'public', 'hidden': 'hidden'})}
        self.assertEqual(rows['test/city']['shownIndexItineraries'],
                         ['test/local-index', 'other/cross-index', 'other/seventh-trip'])
        self.assertEqual(rows['test/city']['displayedRelatedItineraries'],
                         ['test/same-trip', 'other/cross-related', 'hidden/related-trip', 'other/seventh-trip'])
        # Related cards have no separate public-country guard; index links do. A live
        # seventh raw ref can appear in both lists when an earlier related ref is missing.
        self.assertNotIn('hidden/index-only', rows['test/city']['shownIndexItineraries'])
        self.assertEqual(rows['hidden/city']['shownIndexItineraries'], ['hidden/own-trip'])
        self.assertEqual(rows['test/capped']['shownIndexItineraries'],
                         ['test/cap-0', 'test/cap-1', 'test/cap-2', 'test/cap-3'])
        # Compare the index report directly with the existing navigation renderer.
        countries = {country: {'slug': country, 'byLang': {'en': {}}}
                     for country in ('test', 'other', 'hidden')}
        for key, article in published.items():
            country, slug = key.split('/')
            countries[country]['byLang']['en'][slug] = {**article, 'name': key}
        candidates = sorted((tuple(row['itinerary'].split('/')) for row in itineraries
                             if 'test/city' in row['indexTargets']),
                            key=lambda ref: (ref[0] != 'test', ref))
        tree = ast.parse((ROOT / 'site/generate.py').read_text())
        node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'itinerary_links')
        scope = {'COUNTRIES': countries, 'ITINERARIES': {('test', 'city'): candidates},
                 'PUBLIC_SLUGS': ['test', 'other'], 'UI': {'en': {'itineraryLinks': 'Trips'}}, 'e': str}
        exec(compile(ast.Module(body=[node], type_ignores=[]), 'generate.py', 'exec'), scope)
        html = scope['itinerary_links']('en', countries['test'], published['test/city'])
        self.assertEqual(re.findall(r'href="/en/([^" ]+)/"', html), rows['test/city']['shownIndexItineraries'])


if __name__ == '__main__':
    unittest.main()
