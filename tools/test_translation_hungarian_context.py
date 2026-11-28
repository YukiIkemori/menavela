"""Hungarian seasonal dates, room capacities and shared date days."""
import unittest

from translation_check import text_checks
from translation_currency import currency_issues
from translation_dates import date_issues, date_tokens


class HungarianContextChecks(unittest.TestCase):
    def test_winter_season_requires_named_months_and_both_years(self):
        source = 'November–February 2024/25 rate is KZT 73,100.'
        target = '2024. november és 2025. február közötti díj KZT 73 100.'
        self.assertEqual(text_checks('hu', source, target, strict=True)[0], [])
        for bad in (target.replace('2025.', '2024.'), target.replace('február', 'március'),
                    target.replace('73 100', '73 200')):
            with self.subTest(bad=bad):
                self.assertTrue(text_checks('hu', source, bad, strict=True)[0])
        for text in ('KZT 2024/25', 'phone 2024/25', 'code 2024/25',
                     'March–October 2024/25', 'November–February 2024/26'):
            self.assertNotIn((2025, 2, None), date_tokens('en', text))

    def test_capacity_does_not_hide_prices(self):
        source = 'Basic KZT 29,100 rooms3–6; Standard KZT 33,400 rooms3–5; Comfort KZT 48,400 rooms2–3.'
        target = 'Basic KZT 29 100, 3–6 fős szobák; Standard KZT 33 400, 3–5 fős szobák; Comfort KZT 48 400, 2–3 fős szobák.'
        self.assertEqual(text_checks('hu', source, target, strict=True)[0], [])
        for bad in (target.replace('3–6', '3–7'), target.replace('29 100', '29 101'),
                    target.replace('KZT 33 400', 'USD 33 400')):
            self.assertTrue(text_checks('hu', source, bad, strict=True)[0])
        self.assertFalse(currency_issues('hu', 'KZT 3–6 per person', 'KZT 3–6 főnként'))
        self.assertTrue(currency_issues('hu', 'KZT 3–6 per person', 'KZT 3–7 főnként'))

    def test_shared_month_preserves_each_day_and_clause(self):
        source = 'In 2026, 21 and 22 March fell at a weekend and days off moved to 24 and 25 March.'
        target = '2026-ban március 21-e és 22-e hétvégére esett, így március 24-ére és 25-ére kerültek.'
        self.assertEqual(date_issues('hu', source, target), [])
        self.assertEqual(date_issues('hu', '27 October 2026: rates.', '2026. október 27-re: árfolyamok.'), [])
        for bad in (target.replace('22-e', '23-a'), target.replace('25-ére', '26-ára'),
                    target.replace('március 24', 'április 24'),
                    target.replace('25-ére', '24-ére'), target.replace('2026-ban', '2027-ben'),
                    target.replace('és 22-e', '. Máskor 22-e'),
                    target.replace('21-e', '21-xyz'),
                    target.replace('22-e', '22-xyz')):
            with self.subTest(bad=bad):
                self.assertTrue(text_checks('hu', source, bad, strict=True)[0])


if __name__ == '__main__':
    unittest.main()
