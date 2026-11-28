"""Budget comparisons use guide data and fail closed when a published row is missing."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from theme_data import cost_row, cost_summary_errors, theme_match
import validate


def guide():
    return {'slug': 'sample-trip-cost', 'duration': '7 days, 6 nights',
            'costSummary': {'days': 7, 'months': [[4, 5], [9, 10]], 'currency': 'USD',
                            'midPerPerson': 700, 'eurRate': 1.25,
                            'rateSource': 'https://example.org/official-rate', 'rateCheckedOn': '2026-10-30'}}


class CostSummaryTests(unittest.TestCase):
    def test_theme_uses_its_match_rules(self):
        theme = {'match': {'suffix': '-trip-cost'}}
        self.assertTrue(theme_match(theme, guide()))
        self.assertFalse(theme_match(theme, {'slug': 'budget-japan'}))

    def test_local_units_per_euro_and_guide_duration(self):
        self.assertEqual(cost_summary_errors(guide()), [])
        self.assertEqual(cost_row('sample', guide())['eurDay'], 80)
        a = guide(); a['costSummary']['midPerPerson'] = 1400
        self.assertEqual(cost_row('sample', a)['eurDay'], 160)

    def test_rounding_to_five_is_half_up(self):
        a = guide(); a['costSummary'].update(currency='EUR', eurRate=1, midPerPerson=717.5)
        self.assertEqual(cost_row('sample', a)['eurDay'], 105)

    def test_missing_or_malformed_figures_do_not_silently_drop_a_country(self):
        for key, value in [('days', 8), ('days', True), ('months', [[0, 13]]),
                           ('months', [[10, 4]]), ('eurRate', 0), ('eurRate', float('nan')),
                           ('midPerPerson', -1), ('currency', 'usd'), ('rateSource', ''),
                           ('rateSource', []), ('rateSource', 'https://['), ('currency', None),
                           ('rateCheckedOn', '2026-02-30')]:
            with self.subTest(key=key, value=value):
                a = guide(); a['costSummary'][key] = value
                self.assertTrue(cost_summary_errors(a))
                with self.assertRaises(ValueError): cost_row('sample', a)
        self.assertEqual(cost_summary_errors({'duration': '7 days'}), ['missing costSummary'])
        a = guide(); a['duration'] = None
        self.assertIn('costSummary.days differs from duration', cost_summary_errors(a))

    def test_cross_rate_sources_and_unspecified_months_are_supported(self):
        a = guide(); a['costSummary'].update(months=[], rateSource=['https://example.org/rate-a', 'https://example.org/rate-b'])
        self.assertEqual(cost_summary_errors(a), [])

    def test_mid_figure_must_match_the_short_answer(self):
        a = guide(); a['answer'] = 'About **USD 400 on a budget**, **USD 700 mid-range** or USD 1,300 in comfort.'
        self.assertEqual(cost_summary_errors(a), [])
        a['costSummary']['midPerPerson'] = 699
        self.assertTrue(any('midPerPerson' in m for m in cost_summary_errors(a)))
        a = guide(); a['costSummary'].update(midPerPerson=12600000)
        a['answer'] = 'About **IDR 8.1 million on a budget**, **IDR 12.6 million mid-range** or more.'
        self.assertEqual(cost_summary_errors(a), [])
        a['answer'] = 'About **JPY 1,270,000 mid-range**.'; a['costSummary']['midPerPerson'] = 270000
        self.assertTrue(cost_summary_errors(a))


class BudgetPageTests(unittest.TestCase):
    def check_page(self, table, cards, article=None):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for lang in ('en', 'de'):
                p = root / lang / 'costs' / 'index.html'; p.parent.mkdir(parents=True)
                link = lambda slug, cls: f'<a{cls} href="/{lang}/sample/{slug}/">Sample</a>'
                p.write_text('<section class="budget-compare">' + ''.join(link(s, '') for s in table) + '</section>'
                             + ''.join(link(s, ' class="guide-card"') for s in cards))
            with patch.object(validate, 'DIST', root), patch.object(validate, 'errors', []), \
                 patch.object(validate, 'PUBLIC_COUNTRIES', {'sample'}), \
                 patch.object(validate, 'THEMES', {'themes': [{'id': 'budget', 'path': 'costs', 'match': {'suffix': '-trip-cost'}}]}):
                validate.check_costs({'sample/sample-trip-cost': article or guide()}, {'de': ['sample/sample-trip-cost']})
                return list(validate.errors)

    def test_every_live_guide_has_a_table_row_in_each_language(self):
        self.assertEqual(self.check_page(['sample-trip-cost'], ['sample-trip-cost']), [])

    def test_missing_or_duplicate_table_rows_fail(self):
        for rows in ([], ['sample-trip-cost', 'sample-trip-cost'], ['wrong-trip-cost']):
            with self.subTest(rows=rows):
                self.assertTrue(any('table differs' in e for e in self.check_page(rows, ['sample-trip-cost'])))

    def test_guide_list_disagreement_and_missing_summary_fail(self):
        self.assertTrue(any('guide list disagree' in e for e in self.check_page(['sample-trip-cost'], [])))
        a = guide(); a.pop('costSummary')
        self.assertTrue(any('missing costSummary' in e for e in self.check_page(['sample-trip-cost'], ['sample-trip-cost'], a)))


if __name__ == '__main__':
    unittest.main()
