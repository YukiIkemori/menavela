"""Exact native representations of legacy numeric facts, without number waivers."""
import unittest

from translation_check import text_checks
from translation_dates import date_issues
from translation_currency import currency_issues


class NativeQuantityChecks(unittest.TestCase):
    def test_german_ages_are_source_and_occurrence_bound(self):
        source = 'A 12-year-old and a 6-year-old; entry JPY 500.'
        target = 'Ein zwölfjähriges und ein sechsjähriges Kind; Eintritt JPY 500.'
        self.assert_numbers_present('de', source, target)
        for wrong in (target.replace('zwölfjähriges', 'elfjähriges'),
                      target.replace('sechsjähriges', 'siebenjähriges'),
                      target.replace('500', '501')):
            self.assert_missing('de', source, wrong)
        self.assert_missing('de', 'A 12-year-old and a 12-year-old.', 'Ein zwölfjähriges Kind.')
        self.assert_missing('de', 'Bus 12.', 'Ein zwölfjähriges Kind.')

    def test_german_around_clock_requires_24_7_occurrences(self):
        self.assert_numbers_present('de', 'Support 24/7; 24 hours.',
                                    'Hilfe rund um die Uhr; 24 Stunden.')
        self.assert_missing('de', 'Support 24/7 and 24/7.', 'Hilfe rund um die Uhr.')
        self.assert_missing('de', 'Support 24/7; 24 hours.', 'Hilfe rund um die Uhr; 25 Stunden.')
        self.assert_missing('de', 'Open 24 hours and 7 days.', 'Rund um die Uhr.')

    def test_german_price_and_plan_boundaries(self):
        source = '5 yen rounded down; ¥1,000. HVN7 VND 120,000 (7 days); HVN15 VND 160,000 (15 days).'
        target = '5 Yen abgerundet; ¥1.000. HVN7 VND 120.000 (7 Tage); HVN15 VND 160.000 (15 Tage).'
        self.assertEqual(currency_issues('de', source, target), [])
        self.assert_numbers_present('de', source, target)
        for wrong in (target.replace('120.000', '121.000'), target.replace('VND', 'USD', 1),
                      target.replace('5 Yen', '6 Yen')):
            self.assertTrue(currency_issues('de', source, wrong))
        for wrong in (target.replace('15 Tage', '16 Tage'), target.replace('HVN7', 'HVN8'),
                      target.replace('HVN15 VND 160.000 (15 Tage)', '')):
            self.assertTrue(text_checks('de', source, wrong, strict=True)[0])
        self.assertTrue(text_checks('de', 'HVN7 and HVN7, 7 days.', 'HVN7, 7 Tage.', strict=True)[0])

    def test_compact_currency_codes_remain_attached_to_prices(self):
        for code, amount, wrong in [('USD', '50', '51'), ('JPY', '7000', '7001'),
                                    ('KGS', '500', '501')]:
            source = f'{code}{amount} and {code}{amount}.'
            self.assertEqual(currency_issues('de', source, source), [])
            self.assertFalse(text_checks('de', source, source, strict=True)[0])
            for target in (f'{code}{wrong} and {code}{amount}.', f'{code}{amount}.',
                           f'EUR{amount} and {code}{amount}.'):
                self.assertTrue(currency_issues('de', source, target), (source, target))
                self.assertTrue(text_checks('de', source, target, strict=True)[0], (source, target))
        source = 'HVN50 VND 120,000 (50 days).'
        target = 'HVN50 VND 120.000 (50 Tage).'
        self.assertEqual(currency_issues('de', source, target), [])
        self.assertFalse(text_checks('de', source, target, strict=True)[0])
        for wrong in (target.replace('HVN50', 'HVN51'), target.replace('HVN50 ', ''),
                      target.replace('120.000', '121.000')):
            self.assertTrue(text_checks('de', source, wrong, strict=True)[0])

    def assert_numbers_present(self, lang, source, target):
        errors, _ = text_checks(lang, source, target, published=True)
        self.assertFalse(any('numbers missing' in e for e in errors), errors)

    def assert_missing(self, lang, source, target):
        errors, _ = text_checks(lang, source, target, published=True)
        self.assertTrue(any('numbers missing' in e for e in errors), errors)

    def test_french_whole_hour_clock_keeps_zero_minutes(self):
        source = 'Depart 20:20, then 1:20 a.m.; arrive at **18:00** after 24 hours.'
        target = 'Départ à 20 h 20, puis 1 h 20 du matin ; arrivée à **18 h** après 24 heures.'
        self.assert_numbers_present('fr', source, target)
        for wrong in (target.replace('18 h', '19 h'), target.replace('18 h', '18 h 30'),
                      target.replace('24 heures', '25 heures'), target.replace('20 h 20', '20 h 21')):
            self.assert_missing('fr', source, wrong)
        self.assert_missing('fr', 'At 18:00, price EUR 0.', 'À 18 h, prix EUR 1.')
        self.assert_missing('fr', 'At 18:00 and 18:00.', 'À 18 h.')
        self.assert_missing('fr', 'At 18:05.', 'À 18 h.')

    def test_exact_iso_date_survives_unrelated_range_warning(self):
        source = ('Checked 2026-10-31. From 25 March to 24 April. '
                  'In 2026 reservations 10:00–16:00; entry 09:00–10:00.')
        for lang, date in [('de', '31. Oktober 2026'), ('it', '31 ottobre 2026'),
                           ('nl', '31 oktober 2026'), ('pl', '31 października 2026'),
                           ('sv', '31 oktober 2026')]:
            target = f'{date}. 25.03.–24.04. 2026: 10:00–16:00; 09:00–10:00.'
            with self.subTest(lang=lang):
                self.assert_numbers_present(lang, source, target)
                self.assert_missing(lang, source, target.replace('31', '30', 1))
                self.assert_missing(lang, source, target.replace('10:00', '11:00'))
        # A sentence boundary leaves this yearless range as a separate date
        # warning. It must not veto the independently exact October date.
        range_source = ('Checked 2026-10-31, open from 25 March to 24 April. '
                        'In 2026 reservations 10:00–16:00; entry 09:00–10:00.')
        range_target = ('31. Oktober 2026. Vom 25. März bis 24. April geöffnet. '
                        '2026: 10:00–16:00; 09:00–10:00.')
        self.assertTrue(date_issues('de', range_source, range_target))
        self.assert_numbers_present('de', range_source, range_target)
        for wrong in (range_target.replace('Oktober', 'November'),
                      range_target.replace('31.', '30.', 1),
                      range_target.replace('2026', '2025', 1)):
            self.assert_missing('de', range_source, wrong)
        self.assert_missing('de', 'Checked 2026-10-31, admission EUR 10.',
                            'Stand 31. Oktober 2026, Eintritt EUR 11.')
        self.assert_missing('de', 'Checked 2026-10-31, admission EUR 10.',
                            'Stand 31.10.2026, Eintritt EUR 11.')

    def test_spelled_fifth_day_requires_matching_day(self):
        source = 'On day 5 visit the 11 m statue; admission JPY 500.'
        target = 'Piątego dnia zobacz posąg o wysokości 11 m; wstęp JPY 500.'
        self.assert_numbers_present('pl', source, target)
        self.assert_missing('pl', source, target.replace('Piątego', 'Szóstego'))
        self.assert_missing('pl', source, target.replace('500', '501'))
        self.assert_missing('pl', source.replace('day 5', 'bus 5'), target)
        self.assert_missing('pl', 'Day 5 and day 5.', 'Piątego dnia.')

    def test_spelled_second_night_requires_matching_night(self):
        for lang, target, wrong in [('cs', '100 m; druhou noc v Ao Nang.', 'třetí'),
                                    ('pl', '100 m; drugą noc w Ao Nang.', 'trzecią')]:
            source = 'Walk 100 m and sleep in Ao Nang for night 2.'
            self.assert_numbers_present(lang, source, target)
            self.assert_missing(lang, source, target.replace('druhou' if lang == 'cs' else 'drugą', wrong))
            self.assert_missing(lang, source.replace('night 2', 'bus 2'), target)
        # The former century shortcut must not return.
        self.assert_missing('cs', 'KGS 100, 2 hours.', 'KGS 100, 3 hodiny.')

    def test_six_minutes_are_unit_bound_and_value_exact(self):
        for lang, target, wrong in [('de', 'Terminal 1 sechs Minuten nach Terminal 2; KRW 500.', 'sieben'),
                                    ('pt', 'Terminal 1 seis minutos depois do Terminal 2; KRW 500.', 'sete')]:
            source = 'Terminal 1, 6 minutes after Terminal 2; KRW 500.'
            self.assert_numbers_present(lang, source, target)
            word = 'sechs' if lang == 'de' else 'seis'
            self.assert_missing(lang, source, target.replace(word, wrong))
            self.assert_missing(lang, source, target.replace('500', '501'))
            self.assert_missing(lang, source.replace('6 minutes', '6 hours'), target)
            self.assert_missing(lang, '6 minutes and 6 minutes.', target)

    def test_decimal_hours_match_exact_french_hours_and_minutes(self):
        source = 'Allow 2.5 hours return, 400 steps; admission TWD 300.'
        target = 'Prévoyez 2 h 30 aller-retour, 400 marches ; entrée TWD 300.'
        self.assert_numbers_present('fr', source, target)
        for wrong in (target.replace('2 h 30', '2 h 31'), target.replace('2 h 30', '3 h 30'),
                      target.replace('400', '401'), target.replace('300', '301')):
            self.assert_missing('fr', source, wrong)
        self.assert_missing('fr', '3.5 hours.', '2 h 90.')
        self.assert_missing('fr', 'A 2.5 m wall.', 'Un mur de 2 h 30.')
        self.assert_missing('fr', '2.5 hours and 2.5 hours.', '2 h 30.')
        self.assert_missing('fr', '2.5 hours; EUR 5.', '2 h 30 ; EUR 6.')

    def test_mixed_french_duration_forms_preserve_each_occurrence(self):
        source = 'A takes 3 h 15 min to 3 h 30 min; B takes 3 to 3.5 hours; EUR 30.'
        target = 'A prend 3 h 15 min à 3 h 30 min ; B prend 3 à 3,5 heures ; EUR 30.'
        self.assert_numbers_present('fr', source, target)
        for wrong in (target.replace('3,5 heures', '3,6 heures'),
                      target.replace('3 à 3,5 heures', '3 heures'),
                      target.replace(' à 3 h 30 min', ''),
                      target.replace('3 h 30 min', '3 h 31 min'),
                      target.replace('3 h 15 min', '3 h 16 min'),
                      target.replace('EUR 30', 'EUR 31')):
            self.assert_missing('fr', source, wrong)
        # One native H/M is reserved for the explicit source H/M, and a
        # second equal occurrence can represent the separate decimal fact.
        self.assert_numbers_present('fr', '3 h 30 min and 3.5 hours.', '3 h 30 et 3 h 30.')
        self.assert_missing('fr', '3 h 30 min and 3.5 hours.', '3 h 30.')
        self.assert_missing('fr', '3 h 30 min and 3.5 hours.', '3,5 heures.')
        self.assert_numbers_present('fr', '3.5 hours and 3.5 hours.', '3,5 heures et 3 h 30.')
        self.assert_missing('fr', '3.5 hours and 3.5 hours.', '3,5 heures.')
        # Clock minutes are also real occurrences, not a supply of decimals.
        self.assert_numbers_present('fr', 'At 03:30; allow 3.5 hours.', 'À 03 h 30 ; prévoir 3 h 30.')
        self.assert_numbers_present('fr', 'At 03:30; allow 3.5 hours.', 'À 03 h 30 ; prévoir 3,5 heures.')
        self.assert_numbers_present('fr', 'At 03:30; allow 3.5 hours.', 'À 03:30 ; prévoir 3 h 30.')
        self.assert_numbers_present('fr', '3 h 30 min and 3.5 hours.', '3 heures 30 minutes et 3 h 30.')
        self.assert_missing('fr', 'At 03:30; allow 3.5 hours.', 'À 03:31 ; prévoir 3 h 30.')
        self.assert_missing('fr', 'At 03:30; allow 3.5 hours.', 'À 03 h 31 ; prévoir 3,5 heures.')
        self.assert_missing('fr', 'At 03:30; allow 3.5 hours.', 'À 03 h 30.')
        self.assert_missing('fr', 'KGS 100; 2 hours.', 'KGS 100 ; 3 heures.')


if __name__ == '__main__':
    unittest.main()
