"""Czech day-six and product-identifier comparisons retain factual checks."""
import unittest

from translation_check import text_checks
from translation_currency import currency_issues


class CzechContextChecks(unittest.TestCase):
    def test_product_identifier_does_not_become_price(self):
        source = 'Combi-2, KZT 14,000; KZT 7,000 or KZT 12,000.'
        target = 'Combi-2, KZT 14 000; KZT 7 000 nebo KZT 12 000.'
        self.assertEqual(text_checks('cs', source, target, strict=True)[0], [])
        for bad in (target.replace('14 000', '14 001'), target.replace('KZT 14 000', ''),
                    target.replace('KZT 14 000', 'USD 14 000'), target.replace('Combi-2', 'Combi-3'),
                    target.replace('KZT 7 000', 'KZT 14 000')):
            with self.subTest(target=bad):
                self.assertTrue(text_checks('cs', source, bad, strict=True)[0])
        self.assertTrue(currency_issues('cs', source + ' KZT 14,000.', target))
        self.assertEqual(currency_issues('fr', 'FRL16-1, USD 30', 'FRL16-1, USD 30'), [])
        self.assertEqual(currency_issues('cs', 'KZT 2–14,000', 'KZT 2–14 000'), [])
        self.assertTrue(currency_issues('cs', 'KZT 2–14,000', 'KZT 14 000'))
        self.assertTrue(currency_issues('cs', 'KZT 2–14,000', 'KZT 3–14 000'))

    def test_sixth_day_requires_correct_unit_and_occurrence(self):
        source = 'Lunch on day 6 and dinner on day 6; KZT 600.'
        target = 'Oběd šestého dne a večeře šestého dne; KZT 600.'
        for valid in (target, target.replace('šestého dne', '6. dne', 1),
                      target.replace('šestého dne', 'den 6')):
            self.assertEqual(text_checks('cs', source, valid, strict=True)[0], [])
        for bad in (target.replace('šestého dne', 'sedmého dne', 1),
                    target.replace('šestého dne', 'šesté noci', 1),
                    target.replace('šestého dne', 'šestého týdne', 1),
                    target.replace(' a večeře šestého dne', ''),
                    target.replace('KZT 600', 'USD 600'), target.replace('KZT 600', 'KZT 601')):
            with self.subTest(target=bad):
                self.assertTrue(text_checks('cs', source, bad, strict=True)[0])
        self.assertTrue(text_checks('cs', 'Night 6; KZT 600.', 'šestého dne; KZT 600.', strict=True)[0])
        self.assertTrue(text_checks('cs', 'Day 6; KZT 600.', 'šestého dne; KZT 600.', strict=True)[0] == [])
        self.assertTrue(text_checks('cs', 'Day 6; KZT 600.', 'Sedmého dne; KZT 600.', strict=True)[0])
        self.assertTrue(text_checks('cs', 'Day 6–7; KZT 600.', 'šestého dne; KZT 600.', strict=True)[0])
        self.assertTrue(text_checks('cs', 'Day 6; KZT 600.', 'den 6–7; KZT 600.', strict=True)[0])


if __name__ == '__main__':
    unittest.main()
