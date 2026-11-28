"""Real source-note ambiguities must preserve each separate numeric fact."""
import unittest

from translation_check import nums, text_checks


class ContextRegressionTests(unittest.TestCase):
    def test_separate_measurements_and_identifiers(self):
        for source, target, changed in [
            ('Exit 2, 203 m', 'výstup 2 stanice, 203 m', 'výstup 2 stanice, 204 m'),
            ('founded in 660, 330 m', 'založen roku 660, 330 m', 'založen roku 660, 331 m'),
            ('14:20, 659 km', '14:20 Uhr, 659 km', '14:20 Uhr, 660 km'),
            ('factor 15, 600 km', 'Faktor 15, 600 km', 'Faktor 15, 601 km'),
            ('journey 02 h 30, 112 km', 'Fahrzeit 02 Std. 30, 112 km', 'Fahrzeit 02 Std. 30, 113 km'),
            ('average journey 02 h 30, 112 km', 'Fahrtdauer 02 Std. 30 Min., 112 km',
             'Fahrtdauer 02 Std. 30 Min., 113 km'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(text_checks('de', source, target, strict=True)[0], [])
                self.assertTrue(text_checks('de', source, changed, strict=True)[0])

    def test_fare_list_and_grouped_train_fare(self):
        source = 'CNY 790 to 988, 421 to 506'
        target = 'CNY 790 a 988, 421 a 506'
        self.assertEqual(nums(source), nums(target))
        self.assertEqual(text_checks('es', source, target, strict=True)[0], [])
        for changed in ['CNY 790 a 989, 421 a 506', 'CNY 790 a 988 a 506']:
            self.assertTrue(text_checks('es', source, changed, strict=True)[0])
        self.assertEqual(text_checks('de', 'trains 2,700', 'Züge 2.700', strict=True)[0], [])
        self.assertTrue(text_checks('de', 'trains 2,700', 'Züge 2.701', strict=True)[0])

    def test_grouped_count_after_monument_identifier(self):
        source = 'No. 473, 10,000 pines'
        target = 'č. 473, 10 000 borovic'
        self.assertEqual(nums(source), nums(target, lang='cs'))
        self.assertEqual(text_checks('cs', source, target, strict=True)[0], [])
        self.assertTrue(text_checks('cs', source, target.replace('10 000', '10 001'), strict=True)[0])

    def test_native_target_not_reinterpreted_as_english_grouping(self):
        source = '09:30 for Hosapete, 379 km'
        target = 'klo 09:30, 379 km'
        self.assertEqual(text_checks('fi', source, target, strict=True)[0], [])
        self.assertTrue(text_checks('fi', source, target.replace('379', '378'), strict=True)[0])

    def test_kazakhstan_spaced_amounts_keep_their_values(self):
        for source, target, wrong in [
            ('Lower Kolsai at 1, 818 m', 'Unterer Kolsai auf 1.818 m',
             'Unterer Kolsai auf 1.819 m'),
            ('KZT 6, 000 one way, 10, 000 return', 'KZT 6.000 einfach, 10.000 zurück',
             'KZT 6.000 einfach, 10.001 zurück'),
            ('KZT 16, 723–25, 228 (No. 9) and 16, 723–25, 228 (No. 10)',
             'KZT 16.723–25.228 (Nr. 9) und 16.723–25.228 (Nr. 10)',
             'KZT 16.723–25.228 (Nr. 9) und 16.724–25.228 (Nr. 10)'),
            ('KZT 31, 262–59, 302, including 1 Nov 59, 302',
             'KZT 31.262–59.302, darunter am 1. Nov 59.302',
             'KZT 31.262–59.302, darunter am 1. Nov 59.303'),
        ]:
            with self.subTest(source=source):
                self.assertEqual(text_checks('de', source, target, strict=True)[0], [])
                self.assertTrue(text_checks('de', source, wrong, strict=True)[0])

    def test_each_duplicate_number_is_required(self):
        source = 'Exit 2, 203 m; Exit 2, 203 m'
        self.assertEqual(text_checks('de', source, 'Ausgang 2, 203 m; Ausgang 2, 203 m', strict=True)[0], [])
        self.assertTrue(text_checks('de', source, 'Ausgang 2, 203 m', strict=True)[0])

    def test_calendar_day_and_pass_day_are_distinct(self):
        self.assertEqual(text_checks('cs', "Lunar New Year's Day 6 February",
                                     'Den lunárního nového roku 6. února', strict=True)[0], [])
        self.assertEqual(text_checks('cs', 'Pass day 6 to Hiroshima',
                                     'Den passu 6 do Hirošimy', strict=True)[0], [])
        self.assertTrue(text_checks('cs', 'Pass day 6 to Hiroshima',
                                    'Den passu 7 do Hirošimy', strict=True)[0])

    def test_swedish_numeric_ordinals_keep_minute_interval(self):
        for source, target in [('Every 5 to 7 minutes', 'Var 5:e till 7:e minut'),
                               ('Every 5–7 minutes', 'Var 5:e–7:e minut'),
                               ('Every 5-7 minutes', 'Var 5:e-7:e minut')]:
            with self.subTest(target=target):
                self.assertEqual(text_checks('sv', source, target, strict=True)[0], [])
                self.assertTrue(text_checks('sv', source, target.replace('7:e', '8:e'), strict=True)[0])
        self.assertTrue(text_checks('sv', 'Every 5–7 minutes, every 5–7 minutes',
                                    'Var 5:e–7:e minut', strict=True)[0])

    def test_hours_minutes_before_rupee_fare(self):
        # "hours 12" must not read as the rupee abbreviation "rs 12".
        from translation_currency import currency_issues
        source = '3 hours 12 minutes to 4 hours 22 minutes end to end. The seat is LKR 1,400.'
        target = '3 Stunden 12 Minuten bis 4 Stunden 22 Minuten. Der Sitzplatz kostet LKR 1.400.'
        self.assertEqual(currency_issues('de', source, target), [])
        self.assertTrue(currency_issues('de', source, target.replace('1.400', '1.500')))

if __name__ == '__main__':
    unittest.main()
