"""Tests for tools/freshness.py date reading and tools/freshness_issues.py notice weeks."""
import sys
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import freshness  # noqa: E402
import freshness_issues  # noqa: E402


class EndOfYear(unittest.TestCase):
    def test_end_of_year_is_a_deadline(self):
        found = list(freshness.scan_text('a temporary scheme that runs until the end of 2026; no extension'))
        self.assertEqual([(k, d) for k, d, *_ in found], [('deadline', date(2026, 12, 31))])

    def test_end_of_month(self):
        found = list(freshness.scan_text('valid until the end of February 2027.'))
        self.assertEqual([(k, d) for k, d, *_ in found], [('deadline', date(2027, 2, 28))])

    def test_plain_dates_unchanged(self):
        found = list(freshness.scan_text('until 31 December 2026, checked on 2026-10-28'))
        self.assertEqual([(k, d) for k, d, *_ in found], [('deadline', date(2026, 12, 31)), ('check', date(2026, 10, 28))])


class Notices(unittest.TestCase):
    def report(self, today, *dates):
        return {'today': today, 'items': [{'country': 'x', 'slug': 'y', 'category': 'soon', 'kind': 'deadline', 'date': d,
                                           'path': 'answer', 'text': 't'} for d in dates]}

    def test_weeks(self):
        titles = [t for t, _ in freshness_issues.issues_from_report(self.report('2026-11-30', '2026-12-03', '2026-12-31', '2027-01-04'))]
        self.assertEqual(titles, ['Freshness: dated facts in the week of 2026-11-30 (7-day notice)',
                                  'Freshness: dated facts in the week of 2026-12-28 (30-day notice)'])

    def test_every_date_gets_both_notices(self):
        seen = set()
        for today in ('2026-11-30', '2026-12-07', '2026-12-14', '2026-12-21', '2026-12-28'):
            seen |= {t for t, _ in freshness_issues.issues_from_report(self.report(today, '2026-12-31'))}
        self.assertEqual(len(seen), 2)


if __name__ == '__main__':
    unittest.main()
