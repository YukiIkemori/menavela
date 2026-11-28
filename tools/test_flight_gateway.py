"""Arrival gateway rendering and its translated nested metadata, without a build."""
import copy
import html
import importlib.util
import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_flight_gateway', ROOT / 'site/generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)
import content_paths
import inline_links
import translation_check
import validate


DEFAULT_AIRPORT = {'iata': 'HKG', 'name': 'Hong Kong International Airport',
                   'address': 'Hong Kong Airport', 'onward': 'Take the train.'}
GATEWAY_AIRPORT = {'mode': 'gateway', 'iata': 'HAN', 'name': 'Noi Bai & Airport',
                   'address': 'Noi Bai Airport, Hanoi', 'onward': 'Stay in Hanoi, then take the bus.',
                   'alternative': {'iata': 'HPH', 'name': 'Cat Bi <Airport>',
                                   'address': 'Cat Bi Airport, Hai Phong',
                                   'note': 'Read the **local** [Hanoi guide](vietnam/hanoi).'}}
# Captured from the unchanged renderer before adding gateway mode.
DEFAULT_ARRIVAL = (
    '<aside class="booking-box" id="arrival" data-pagefind-ignore><p class="kicker">Advertising · affiliate links · Stay22</p>'
    '<h2>Plan your arrival before booking</h2><p>Hong Kong International Airport (HKG) is the usual arrival '
    'airport for this trip. Compare the whole journey, including connections and the onward transfer; '
    'this does not imply a direct flight from your home airport.</p><p>Take the train.</p>'
    '<div class="booking-actions"><a class="button" '
    'href="https://www.stay22.com/allez/expedia?aid=mononippon&amp;address=Hong+Kong+Airport&amp;lang=en'
    '&amp;campaign=en_hong_kong_hong_kong_5_days_flight_0_contextual&amp;category=flight&amp;toiata=HKG" '
    'target="_blank" rel="sponsored noopener">Flights: Hong Kong International Airport (HKG) ↗'
    '<span class="sr-only"> — opens in a new tab</span></a></div><p class="small">Choose your own '
    'departure airport and dates on the booking site. Check baggage, arrival time and the final transfer '
    'before paying.</p></aside>')




class AirportSchemaTests(unittest.TestCase):
    def test_existing_gateway_and_exit_only_metadata_are_valid(self):
        self.assertEqual(validate.airport_errors(DEFAULT_AIRPORT), [])
        self.assertEqual(validate.airport_errors(GATEWAY_AIRPORT), [])
        airport = copy.deepcopy(GATEWAY_AIRPORT)
        airport.pop('alternative')
        self.assertEqual(validate.airport_errors(airport), [])
        self.assertEqual(validate.airport_errors({}, migrated=True), [])

    def test_invalid_modes_and_incomplete_alternatives_fail_without_crashing(self):
        for mode in ('airport', '', None, False):
            with self.subTest(mode=mode):
                self.assertIn('bad airport mode', validate.airport_errors({**DEFAULT_AIRPORT, 'mode': mode}))
        for key in ('iata', 'name', 'address', 'note'):
            for value in ('', None, [], 42):
                with self.subTest(key=key, value=value):
                    airport = copy.deepcopy(GATEWAY_AIRPORT)
                    airport['alternative'][key] = value
                    self.assertIn('incomplete airport alternative', validate.airport_errors(airport))
        for alt in (None, [], 'HPH', {}, {'iata': 'hph'}):
            self.assertIn('incomplete airport alternative',
                          validate.airport_errors({**GATEWAY_AIRPORT, 'alternative': alt}))
        airport = copy.deepcopy(GATEWAY_AIRPORT)
        airport.pop('mode')
        self.assertIn('airport alternative requires gateway mode', validate.airport_errors(airport))


if __name__ == '__main__':
    unittest.main()
