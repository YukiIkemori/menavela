"""Source-note grouping must not hide changed money, dates or list members."""
from collections import Counter
import unittest

from translation_check import nums, text_checks
from translation_currency import currency_issues
from translation_dates import date_issues, date_tokens


class SpacedGroupingTests(unittest.TestCase):
    def test_source_amounts_with_spaced_comma_groups(self):
        for source, target in [
            ('USD 10, 000', 'USD 10.000'),
            ('KZT 29, 100', 'KZT 29.100'),
            ('KZT 16, 723–25, 228', 'KZT 16.723–25.228'),
            ('KZT 710/3, 550', 'KZT 710/3.550'),
            ('KZT 1, 000, 000', 'KZT 1.000.000'),
            ('10, 000 USD', '10.000 USD'),
            ('economy rangeKZT 29, 910–57, 650', 'Economy-Spanne KZT 29.910–57.650'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(nums(source, True), nums(target, True))
                self.assertEqual(currency_issues('de', source, target), [])
                self.assertEqual(text_checks('de', source, target, strict=True)[0], [])
                self.assertTrue(currency_issues('de', source, target + ' / KZT 20'))

    def test_list_of_price_ranges_is_not_one_grouped_amount(self):
        source = 'restaurants mostly TRY 200–400, 400–600 and 400–1,000'
        target = 'restaurants meestal TRY 200–400, 400–600 en 400–1.000'
        self.assertEqual(nums(source, True), Counter({400: 3, 200: 1, 600: 1, 1000: 1}))
        self.assertEqual(nums(source, True), nums(target, True))
        self.assertEqual(currency_issues('nl', source, target), [])

    def test_local_measurement_and_room_rate_context(self):
        for source, target in [
            ('Elevation 2, 260 m.', 'Höhe 2.260 m.'),
            ('Lower lake 1, 818 m.', 'Unterer See 1.818 m.'),
            ('Index 4, 325 tenge.', 'Index 4.325 Tenge.'),
            ('Standard 44, 000 single/51, 000 double per day.',
             'Standard 44.000 bei Einzel-/51.000 bei Doppelbelegung pro Tag.'),
            ('Premium Deluxe from 85, 000 per day.', 'Premium Deluxe ab 85.000 pro Tag.'),
            ('About 2, 000 visitors on weekdays and up to 6, 000 at weekends.',
             'Etwa 2.000 Besucher werktags und bis zu 6.000 am Wochenende.'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(nums(source, True), nums(target, True))

    def test_changed_amounts_and_currencies_still_fail(self):
        for source, corrupt in [
            ('USD 10, 000', 'USD 10.001'),
            ('USD 10, 000', 'EUR 10.000'),
            ('KZT 16, 723–25, 228', 'KZT 16.723–25.229'),
            ('KZT 16, 723–25, 228', 'KZT 16.723'),
            ('KZT 710/3, 550', 'KZT 710/3.551'),
        ]:
            with self.subTest(source=source, corrupt=corrupt):
                self.assertTrue(text_checks('de', source, corrupt, strict=True)[0])

    def test_date_year_and_area_do_not_merge(self):
        source = '23 February 2004,127,050 ha'
        target = '23. Februar 2004; 127.050 ha'
        self.assertEqual(nums(source, True), Counter({23: 1, 2004: 1, 127050: 1}))
        self.assertEqual(text_checks('de', source, target, strict=True)[0], [])
        self.assertTrue(text_checks('de', source, target.replace('2004', '2005'), strict=True)[0])
        self.assertTrue(text_checks('de', source, target.replace('127.050', '127.051'), strict=True)[0])
        self.assertEqual(currency_issues('de', 'USD 10 on ' + source, 'USD 10 am ' + target), [])

    def test_explicit_identifier_lists_remain_two_numbers(self):
        for source in ['buses 3,109', 'buses 3, 109', 'routes 3,109', 'ages 3,109']:
            with self.subTest(source=source):
                self.assertEqual(nums(source), Counter({3: 1, 109: 1}))
                self.assertTrue(text_checks('de', source, '3.109', strict=True)[0])

    def test_distinct_prices_keep_their_owners_and_multiplicity(self):
        for source in ['USD 10 + USD 500', 'USD 10, USD 500']:
            with self.subTest(source=source):
                self.assertEqual(currency_issues('de', source, 'USD 10 und USD 500'), [])
                self.assertTrue(currency_issues('de', source, 'USD 10.500'))
                self.assertTrue(currency_issues('de', source, 'USD 10 und EUR 500'))

    def test_three_price_list_and_portion_after_price_are_separate(self):
        source = 'LKR 850, 450 and 220 rupees.'
        self.assertEqual(nums(source), Counter({850: 1, 450: 1, 220: 1}))
        self.assertEqual(currency_issues('de', source, 'LKR 850, 450 und 220.'), [])
        self.assertEqual(text_checks('de', source, 'LKR 850, 450 und 220.', strict=True)[0], [])
        self.assertTrue(currency_issues('de', source, 'LKR 850.450 und 220.'))
        source = 'gyuru lagman 350 g KZT 3, 100, 500 g KZT 3, 400'
        target = 'Gyuru-Lagman 350 g KZT 3.100, 500 g KZT 3.400'
        self.assertEqual(text_checks('de', source, target, strict=True)[0], [])
        self.assertTrue(text_checks('de', source, target.replace('500 g', '501 g'), strict=True)[0])
        self.assertTrue(text_checks('de', source, target.replace('3.100', '3.101'), strict=True)[0])

    def test_price_and_separate_quantity_or_duration_do_not_join(self):
        for unit, target_unit in [('GB', 'GB'), ('kg', 'kg'), ('days', 'Tage'),
                                  ('hours', 'Stunden'), ('years', 'Jahre')]:
            source = 'USD 50, 100 ' + unit
            target = 'USD 50, 100 ' + target_unit
            with self.subTest(unit=unit):
                self.assertEqual(nums(source), Counter({50: 1, 100: 1}))
                self.assertEqual(currency_issues('de', source, target), [])
                self.assertTrue(currency_issues('de', source, target.replace('USD 50', 'USD 100')))


class NativeContextTests(unittest.TestCase):
    def test_repeated_prefix_codes_keep_separate_plus_amounts(self):
        source = 'KZT 1,298 + KZT 433; KZT 3,028 + KZT 216; KZT 3,028 + KZT 260.'
        for lang, target in [('es', 'KZT 1.298 + KZT 433; KZT 3.028 + KZT 216; KZT 3.028 + KZT 260.'),
                             ('de', 'KZT 1.298 + KZT 433; KZT 3.028 + KZT 216; KZT 3.028 + KZT 260.'),
                             ('fr', 'KZT 1 298 + KZT 433; KZT 3 028 + KZT 216; KZT 3 028 + KZT 260.')]:
            with self.subTest(lang=lang):
                self.assertEqual(currency_issues(lang, source, target), [])
                self.assertTrue(currency_issues(lang, source, target.replace('KZT 433', 'KZT 434')))
                self.assertTrue(currency_issues(lang, source, target.replace('KZT 433', 'KZT 1.298')))
                self.assertTrue(currency_issues(lang, source, target.replace('KZT 433', 'USD 433')))
                self.assertTrue(currency_issues(lang, source, target.replace(' + KZT 433', '')))
        self.assertEqual(currency_issues('es', 'USD 10 + USD 500', '10 USD + 500 USD'), [])
        self.assertEqual(currency_issues('es', 'USD 10 + USD 500', 'USD 10 + USD 500'), [])
        self.assertTrue(currency_issues('es', 'USD 10 + USD 500', 'USD 10.500'))

    def test_spanish_day_and_bus_route_before_currency(self):
        for source, target, identifier in [
            ('Dinner on day 6 at KZT 3,000/7,500/10,000 each.',
             'Cena el día 6 a KZT 3.000/7.500/10.000 por persona.', '6'),
            ('Airport bus No. 92 at KZT 120 a ride.',
             'Autobús del aeropuerto n.º 92 a KZT 120 por trayecto.', '92'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(text_checks('es', source, target, strict=True)[0], [])
                self.assertTrue(text_checks('es', source, target.replace(identifier, str(int(identifier) + 1), 1), strict=True)[0])
                self.assertTrue(text_checks('es', source, target.replace('KZT', 'USD'), strict=True)[0])
                self.assertTrue(text_checks('es', source, target.replace('KZT ', 'KZT 1'), strict=True)[0])
        self.assertEqual(currency_issues('es', 'KZT 92–120', 'KZT 92 a KZT 120'), [])
        self.assertTrue(currency_issues('es', 'KZT 92–120', 'KZT 120'))
        self.assertTrue(currency_issues('es', 'KZT 92–120', 'KZT 93 a KZT 120'))

    def test_italian_day_and_bus_route_before_currency(self):
        for source, target, identifier in [
            ('Dinner on day 6 at KZT 3,000/7,500/10,000 each.',
             'Cena il giorno 6 a KZT 3.000/7.500/10.000 a persona.', '6'),
            ('Airport bus No. 92 at KZT 120 a ride.',
             'Autobus aeroportuale n. 92 a KZT 120 a corsa.', '92'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(text_checks('it', source, target, strict=True)[0], [])
                for wrong in (target.replace(identifier, str(int(identifier) + 1), 1),
                              target.replace('KZT', 'USD'),
                              target.replace('KZT ', 'KZT 1')):
                    self.assertTrue(text_checks('it', source, wrong, strict=True)[0])
        self.assertEqual(currency_issues('it', 'KZT 92–120', 'KZT 92 a KZT 120'), [])
        self.assertTrue(currency_issues('it', 'KZT 92–120', 'KZT 120'))
        self.assertTrue(currency_issues('it', 'KZT 92–120', 'KZT 93 a KZT 120'))

    def test_portuguese_itinerary_day_before_currency(self):
        source = 'Including dinner back in Almaty on day 6 at KZT 3,000/7,500/10,000 each.'
        target = ('Incluindo o jantar de regresso a Almaty no dia 6 '
                  'a KZT 3 000/7 500/10 000 por pessoa.')
        self.assertEqual(text_checks('pt', source, target, strict=True)[0], [])
        for corrupt in [target.replace('dia 6', 'dia 7'),
                        target.replace('3 000', '3 001'),
                        target.replace('7 500', '7 501'),
                        target.replace('10 000', '10 001'),
                        target.replace('/7 500', ''),
                        target.replace('KZT', 'USD')]:
            with self.subTest(corrupt=corrupt):
                self.assertTrue(text_checks('pt', source, corrupt, strict=True)[0])
        self.assertEqual(currency_issues('pt', 'KZT 6–3,000', 'KZT 6 a KZT 3 000'), [])
        for corrupt in ['KZT 3 000', 'KZT 7 a KZT 3 000',
                        'KZT 6 a KZT 3 001', 'USD 6 a KZT 3 000']:
            with self.subTest(corrupt=corrupt):
                self.assertTrue(currency_issues('pt', 'KZT 6–3,000', corrupt))

    def test_french_space_grouped_price_enumeration(self):
        source = 'About KZT 224,000, 316,000 or 479,000 each.'
        target = 'Environ KZT 224 000, 316 000 ou 479 000 chacun.'
        self.assertEqual(nums(target, True), Counter({224000: 1, 316000: 1, 479000: 1}))
        self.assertEqual(text_checks('fr', source, target, strict=True)[0], [])
        for corrupt in [target.replace('316 000', '317 000'),
                        target.replace('KZT', 'USD'),
                        target.replace(', 316 000', '')]:
            with self.subTest(corrupt=corrupt):
                self.assertTrue(text_checks('fr', source, corrupt, strict=True)[0])

    def test_french_day_and_route_identifiers_before_currency(self):
        for source, target, identifier in [
            ('Dinner on day 6 at KZT 3,000/7,500/10,000 each.',
             'Dîner au jour 6 à KZT 3 000/7 500/10 000 chacun.', '6'),
            ('Airport bus No. 92 at KZT 120 a ride.',
             'Bus d’aéroport n° 92 à KZT 120 le trajet.', '92'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(text_checks('fr', source, target, strict=True)[0], [])
                self.assertTrue(text_checks('fr', source, target.replace(identifier, str(int(identifier) + 1), 1), strict=True)[0])
                self.assertTrue(text_checks('fr', source, target.replace('KZT', 'USD'), strict=True)[0])
                self.assertTrue(text_checks('fr', source, target.replace('KZT ', 'KZT 1'), strict=True)[0])
        # Real monetary ranges sharing the same French preposition retain
        # both endpoints; identifier guards cannot exempt ordinary prices.
        self.assertEqual(currency_issues('fr', 'KZT 92–120', 'KZT 92 à KZT 120'), [])
        self.assertTrue(currency_issues('fr', 'KZT 92–120', 'KZT 120'))

    def test_german_an_is_a_preposition_after_a_price(self):
        source = 'GBP 558–1,304 across sample dates; £550–1,300 for planning.'
        target = 'GBP 558–1.304 an Beispielterminen; £550–1.300 zur Planung.'
        self.assertEqual(currency_issues('de', source, target), [])
        self.assertTrue(currency_issues('de', source, target.replace('1.304', '1.305')))
        self.assertTrue(currency_issues('de', source, target.replace('–1.304', '')))

    def test_french_an_and_native_year_units_still_stop_price_lists(self):
        for lang, target in [('fr', 'USD 50, 1 an'), ('fr', 'USD 50, 2 ans'),
                             ('de', 'USD 50, 1 Jahr'), ('de', 'USD 50, 2 Jahre')]:
            with self.subTest(lang=lang, target=target):
                self.assertEqual(currency_issues(lang, 'USD 50', target), [])
                self.assertTrue(currency_issues(lang, 'USD 50', target.replace('50', '51')))

    def test_german_month_date_compound_keeps_full_scope(self):
        source = 'Lowest quote per November 2026 date; read 1 November 2026.'
        target = 'Niedrigstes Angebot je Novemberdatum 2026; gelesen am 1. November 2026.'
        self.assertEqual(date_tokens('de', target), [(2026, 11, None), (2026, 11, 1)])
        self.assertEqual(date_issues('de', source, target), [])
        self.assertTrue(date_issues('de', source, target.replace('Novemberdatum', 'Dezemberdatum')))
        self.assertTrue(date_issues('de', source, target.replace('datum 2026', 'datum 2027')))
        self.assertTrue(date_issues('de', source, target.replace('Novemberdatum', 'Novemberstraße')))


if __name__ == '__main__':
    unittest.main()
