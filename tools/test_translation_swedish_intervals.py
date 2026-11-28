"""Count and unit-bound native Swedish ordinal interval comparisons."""
import unittest
from translation_check import text_checks


class SwedishMinuteIntervalChecks(unittest.TestCase):
    def test_native_ordinal_interval_matches_exact_source_unit(self):
        for source in ['Every 5 to 7 minutes; KZT 200.', 'Every 5–7 minutes; KZT 200.',
                       'Every 5-7 minutes; KZT 200.']:
            target = 'Var femte till sjunde minut; KZT 200.'
            self.assertEqual(text_checks('sv', source, target, strict=True)[0], [])
            for wrong in [target.replace('sjunde', 'sjätte'), target.replace('femte', 'fjärde'),
                          target.replace('minut', 'dag'), target.replace('minut', 'timme'),
                          'Var 5–6:e minut; KZT 200.', 'Var 5–7:e dag; KZT 200.',
                          'Taxin tar 5–7 minuter; KZT 200.']:
                self.assertTrue(text_checks('sv', source, wrong, strict=True)[0])

    def test_duplicate_and_mixed_representations_require_each_occurrence(self):
        source = 'A every 5–7 minutes, B every 5 to 7 minutes; KZT 400 and KZT 600.'
        for target in ['A var femte till sjunde minut, B var femte till sjunde minut; KZT 400 och KZT 600.',
                       'A var femte till sjunde minut, B var 5–7 minut; KZT 400 och KZT 600.',
                       'A var 5–7 minuter, B var 5–7 minuter; KZT 400 och KZT 600.',
                       'A var 5–7:e minut, B var femte till sjunde minut; KZT 400 och KZT 600.',
                       'A var 5–7:a minut, B var femte till sjunde minut; KZT 400 och KZT 600.']:
            self.assertEqual(text_checks('sv', source, target, strict=True)[0], [])
        # 400/600 must not trigger unrelated century allowances for 5/7.
        for wrong in ['A var femte till sjunde minut; KZT 400 och KZT 600.',
                      'A var femte till sjätte minut, B var femte till sjunde minut; KZT 400 och KZT 600.']:
            errors = text_checks('sv', source, wrong, strict=True)[0]
            self.assertTrue(any('minute interval missing' in e for e in errors), errors)

    def test_prices_days_and_nearby_money_remain_separate_facts(self):
        source = 'Every 5–7 minutes; price KZT 5–7; travel on day 5.'
        target = 'Var femte till sjunde minut; pris KZT 5–7; resdag 5.'
        self.assertEqual(text_checks('sv', source, target, strict=True)[0], [])
        for wrong in [target.replace('KZT 5–7', 'KZT 5–8'), target.replace('KZT', 'USD'),
                      target.replace('resdag 5', 'resdag 6'), target.replace('pris KZT 5–7; ', '')]:
            self.assertTrue(text_checks('sv', source, wrong, strict=True)[0])
        self.assertTrue(text_checks('sv', 'On day 5–7; KZT 200.',
                                    'Var femte till sjunde minut; KZT 200.', strict=True)[0])
        self.assertTrue(text_checks('sv', 'Every 5–7 minutes; KZT 400 and KZT 600.',
                                    'Var femte till sjunde dag; KZT 400 och KZT 600.', strict=True)[0])


if __name__ == '__main__':
    unittest.main()
