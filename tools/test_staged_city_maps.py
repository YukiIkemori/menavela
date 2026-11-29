"""Checks for translated navigation labels on the nine staged city maps."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
LANGS = set('de fr it es sv nl da no fi pl pt cs hu ro'.split())
MAPS = {
    'uae': ['abu-dhabi'],
    'oman': ['muscat'],
    'jordan': ['amman'],
    'egypt': ['cairo', 'luxor'],
    'morocco': ['fes', 'marrakech'],
    'turkey': ['cappadocia', 'istanbul'],
}
REQUIRED = {
    'amman': {'jett-terminal', 'king-abdullah-mosque', 'nymphaeum'},
    'cappadocia': {'turasan-winery', 'uchisar-castle'},
    'fes': {'fes-el-bali', 'fes-el-jdid', 'al-qarawiyyin-mosque', 'chouara-tannery', 'ibn-danan-synagogue'},
    'istanbul': {'taksim-square'},
    'luxor': {'east-bank-ferry', 'west-bank-ferry', 'karnak-temple', 'luxor-railway-station'},
    'marrakech': {'jemaa-el-fnaa', 'el-badi-palace', 'ben-youssef-madrasa', 'mouassine-museum',
                  'jardin-majorelle', 'marrakech-railway-station'},
    'muscat': {'mutrah-souq', 'mutrah-fort', 'al-alam-palace', 'al-mirani-fort',
               'royal-opera-house-muscat', 'qurum-beach', 'muscat-international-airport'},
}


class StagedCityMapsTests(unittest.TestCase):
    def test_localized_labels_are_complete_and_copied_to_staged_maps(self):
        research = ROOT / 'docs' / 'research'
        for country, slugs in MAPS.items():
            for slug in slugs:
                with self.subTest(guide=slug):
                    spec = json.loads((research / 'area-maps' / f'{slug}.json').read_text())
                    staged = json.loads((research / f'{country}-staged' / 'areamaps' / f'{slug}.json').read_text())
                    for group in ('areas', 'points'):
                        expected = {row['id']: row.get('names', {}) for row in spec[group]}
                        self.assertEqual(expected, {row['id']: row.get('names', {}) for row in staged[group]})
                    localized = set()
                    for row in staged['areas'] + staged['points']:
                        if 'names' in row:
                            self.assertTrue(all(row['names'].get(lang, '').strip() for lang in LANGS), row['id'])
                            if any(row['names'][lang] != row['name'] for lang in LANGS):
                                localized.add(row['id'])
                    self.assertLessEqual(REQUIRED.get(slug, set()), localized)
