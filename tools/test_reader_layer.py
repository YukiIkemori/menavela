"""Reader layer (review item 6, 2026-11-02): own ministry in the official box, the entry 'yours' line and the budget
line under all-in totals, rendered from site/readers.json and site/entry-table.json without a build."""
import importlib.util
import json
import re
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_reader_layer', ROOT / 'site/generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)

READERS = generate.READERS
LANGS = [l for l in generate.UI_LANGS if l != 'en']
ENTRY_GUIDE = {r['country']: r['guide'] for r in generate.ENTRY['rows']}


def guide(slug, answer='Answer.', **kw):
    return {'slug': slug, 'answer': answer, 'modifiedAt': '2026-11-02', 'review': {'factCheckedOn': '2026-11-02'}, **kw}


def hrefs(html):
    return re.findall(r'href="([^"]+)"', html)


class Data(unittest.TestCase):
    def test_every_language_has_its_strings_and_passports(self):
        for l in LANGS:
            r, ui = READERS['langs'][l], READERS['ui'][l]
            self.assertTrue(r['passports'] and r['airport']['iata'] and r['currency'], l)
            for k in ('yoursLabel', 'sources', 'budgetFlight'):
                self.assertIn(k, ui, (l, k))
            if r['currency'] != 'EUR':
                self.assertIn('budgetHome', ui, l)
                self.assertIn(r['currency'], READERS['ecb']['perEur'], l)
            if l not in ('de', 'fr'):
                self.assertIn('own', ui, l)
                self.assertIn('ownList', ui, l)

    def test_every_entry_row_has_a_dated_line_per_language(self):
        for row in generate.ENTRY['rows']:
            for l in LANGS:
                y = row['yours'][l]
                self.assertTrue(y['text'].strip(), (row['country'], l))
                date.fromisoformat(y['checkedOn'])
                self.assertNotRegex(y['text'], r'\d (January|February|March|April|May|June|July|August|September|October|November|December) \d{4}',
                                    (row['country'], l))

    def test_unverified_ministry_pages_link_the_country_list(self):
        for l in LANGS:
            m = READERS['langs'][l]['ministry']
            for c in m.get('unverified', []):
                self.assertEqual(m['pages'][c], m['list'], (l, c))


class Budget(unittest.TestCase):
    def countries(self, en):
        return {'vietnam': {'bySlug': {en['slug']: en}}}

    def test_home_currency_at_the_ecb_rate(self):
        en = guide('vietnam-trip-cost', 'A return flight from London adds about GBP 800-1,000 per person.',
                   costSummary={'days': 7, 'months': [[4, 4]], 'currency': 'VND', 'midPerPerson': 17500000, 'eurRate': 28046})
        with patch.object(generate, 'COUNTRIES', self.countries(en)):
            cs = generate.reader_budget('cs', 'vietnam', en)
            de = generate.reader_budget('de', 'vietnam', en)
            self.assertEqual(generate.reader_budget('en', 'vietnam', en), '')
        # 17,500,000 / 28,046 = EUR 623.97 -> EUR 620; 620 x 24.351 = 15,097.6 -> CZK 15,100
        self.assertIn('EUR 620', cs)
        self.assertIn('CZK 15 100', cs)
        self.assertIn('24,351', cs)
        self.assertIn('PRG', cs)
        self.assertNotIn('CZK', de)
        self.assertIn('FRA', de)
        self.assertNotRegex(cs + de, r'(GBP|EUR) \d[\d\s .,]*[-–]')   # no new flight price

    def test_flight_line_without_cost_summary(self):
        en = guide('sapa', 'All in, before your London return flight, the trip costs about VND 9 million.')
        with patch.object(generate, 'COUNTRIES', self.countries(en)):
            ro = generate.reader_budget('ro', 'vietnam', en)
        self.assertIn('OTP', ro)
        self.assertNotIn('RON', ro)

    def test_nothing_without_a_total(self):
        en = guide('hanoi', 'Hanoi is the capital.')
        with patch.object(generate, 'COUNTRIES', self.countries(en)):
            self.assertEqual(generate.reader_budget('sv', 'vietnam', en), '')


if __name__ == '__main__':
    unittest.main()
