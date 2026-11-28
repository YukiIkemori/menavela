"""Finnish quote dates and numbered routes must not hide monetary claims."""
import unittest

from translation_check import text_checks
from translation_currency import currency_issues
from translation_dates import date_issues, date_tokens


class FinnishContextTests(unittest.TestCase):
    def test_grouped_price_range_before_a_month_keeps_both_endpoints(self):
        source = 'A berth cost KZT 16,700 to 25,200 for November and early December 2026 dates.'
        target = 'Makuupaikka maksoi KZT 16\u00a0700–25\u00a0200 marraskuun ja joulukuun alun 2026 päiville.'
        self.assertEqual(text_checks('fi', source, target, strict=True)[0], [])
        for changed in (target.replace('16\u00a0700', '16\u00a0701'),
                        target.replace('25\u00a0200', '25\u00a0201'),
                        target.replace('–25\u00a0200', ''),
                        target.replace('KZT', 'USD'),
                        target.replace('2026', '2027'),
                        target.replace('joulukuun', 'tammikuun')):
            with self.subTest(target=changed):
                self.assertTrue(text_checks('fi', source, changed, strict=True)[0])

    def test_month_context_cannot_merge_duplicate_prices_or_lose_a_range(self):
        source = 'KZT 16,700 to 25,200; another KZT 25,200 for November 2026.'
        target = 'KZT 16\u00a0700–25\u00a0200; vielä KZT 25\u00a0200 marraskuun 2026 päiville.'
        self.assertEqual(currency_issues('fi', source, target), [])
        for changed in (target.replace('; vielä KZT 25\u00a0200', ''),
                        target.replace('–25\u00a0200', ''),
                        target.replace('vielä KZT', 'vielä USD')):
            with self.subTest(target=changed):
                self.assertTrue(currency_issues('fi', source, changed))
        # The day of a real date does not extend a preceding price list.
        self.assertEqual(currency_issues('fi', 'KZT 120 on 25 November 2026.',
                                        'KZT 120, 25. marraskuuta 2026.'), [])

    def test_numbered_bus_does_not_become_money_or_replace_its_fare(self):
        source = 'Airport bus No. 92 at KZT 120 a ride; taxis from KZT 400.'
        target = 'Lentoaseman bussi nro 92, KZT 120 matkalta; taksit alkaen KZT 400.'
        self.assertEqual(text_checks('fi', source, target, strict=True)[0], [])
        self.assertEqual(currency_issues('fi', source, target.replace('KZT 120', '120 KZT')), [])
        for changed in (target.replace('nro 92', 'nro 93'),
                        target.replace('KZT 120', 'KZT 121'),
                        target.replace('KZT 400', 'KZT 401'),
                        target.replace('KZT 120', 'USD 120'),
                        target.replace(', KZT 120', ''),
                        target.replace('nro 92, KZT 120', 'nro 120, KZT')):
            with self.subTest(target=changed):
                self.assertTrue(text_checks('fi', source, changed, strict=True)[0])
        self.assertTrue(currency_issues('fi', source + ' Another KZT 120.', target))
        self.assertEqual(currency_issues('fi', 'KZT 92 to 120', 'KZT 92–120'), [])
        self.assertTrue(currency_issues('fi', 'KZT 92 to 120', 'KZT 120'))
        self.assertTrue(currency_issues('fi', 'KZT 92 to 120', 'KZT 93–120'))

    def test_genitive_early_month_date_keeps_month_year_and_multiplicity(self):
        source = 'November and early December 2026 dates; read 1 November 2026.'
        target = 'Marraskuun ja joulukuun alun 2026 päiville; luettu 1. marraskuuta 2026.'
        self.assertEqual(date_tokens('fi', target),
                         [(2026, 11, None), (2026, 12, None), (2026, 11, 1)])
        self.assertEqual(date_issues('fi', source, target), [])
        for changed in (target.replace('joulukuun', 'tammikuun'),
                        target.replace('alun 2026', 'alun 2027'),
                        target.replace('1. marraskuuta', '2. marraskuuta'),
                        target.replace('joulukuun alun 2026', 'joulukuun varauksen 2026')):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('fi', source, changed))
        self.assertTrue(date_issues('fi', source + ' December 2026.', target))

    def test_existing_reduced_month_compound_still_keeps_both_months(self):
        source = 'November and December 2026 dates.'
        target = 'Marras- ja joulukuun 2026 päiville.'
        self.assertEqual(date_issues('fi', source, target), [])
        for changed in (target.replace('Marras-', 'Loka-'),
                        target.replace('joulukuun', 'tammikuun'),
                        target.replace('2026', '2027')):
            with self.subTest(target=changed):
                self.assertTrue(date_issues('fi', source, changed))

    def test_colon_inflected_price_ranges_retain_values_codes_and_counts(self):
        source = 'KZT 31,300 to 59,300 from Almaty and KZT 29,900 to 57,700 from Astana.'
        target = 'KZT 31\u00a0300:sta 59\u00a0300:aan Almatysta ja KZT 29\u00a0900:sta 57\u00a0700:aan Astanasta.'
        self.assertEqual(text_checks('fi', source, target, strict=True)[0], [])
        for changed in (target.replace('31\u00a0300', '31\u00a0301'),
                        target.replace('59\u00a0300', '59\u00a0301'),
                        target.replace('57\u00a0700', '57\u00a0701'),
                        target.replace(' 59\u00a0300:aan', ''),
                        target.replace('KZT 29', 'USD 29'),
                        target.replace(':sta', ':n')):
            with self.subTest(target=changed):
                self.assertTrue(text_checks('fi', source, changed, strict=True)[0])
        self.assertTrue(currency_issues('fi', source + ' KZT 59,300.', target))
        # A genuine date following a price still cannot become an endpoint.
        self.assertEqual(currency_issues('fi', 'KZT 120 on 25 November.',
                                        'KZT 120:sta 25. marraskuuta.'), [])

    def test_month_date_before_colon_keeps_its_day_without_inventing_a_year(self):
        source = ('Departures on 20 November and 5 December 2026, checked on 1 November before departure: '
                  'Almaty 19:05, Tashkent 12:58.')
        target = ('Lähdöt 20. marraskuuta ja 5. joulukuuta 2026, tarkistettiin '
                  '1. marraskuuta: Almaty 19:05, Taškent 12:58.')
        self.assertEqual(date_tokens('fi', target),
                         [(2026, 11, 20), (2026, 12, 5), (None, 11, 1)])
        self.assertEqual(text_checks('fi', source, target, strict=True)[0], [])
        for changed in (target.replace('1. marraskuuta:', '2. marraskuuta:'),
                        target.replace('1. marraskuuta:', '1. joulukuuta:'),
                        target.replace('1. marraskuuta:', ''),
                        target.replace('2026', '2027')):
            with self.subTest(target=changed):
                self.assertTrue(text_checks('fi', source, changed, strict=True)[0])
        # Explicit English year precision remains mandatory.
        self.assertTrue(date_issues('fi', 'Checked on 1 November 2026.',
                                    'Tarkistettiin 1. marraskuuta: Almaty 19:05.'))
        self.assertEqual(date_tokens('fi', 'Avoinna klo 1:30–12:58.'), [])


if __name__ == '__main__':
    unittest.main()
