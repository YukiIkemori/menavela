"""Numeric equality for Indian source amounts without hiding wrong amounts."""
from collections import Counter
import unittest

from translation_check import nums, missing_numbers


class IndianGroupingTests(unittest.TestCase):
    def test_local_amount_formats(self):
        for text in ['INR 108,000', 'INR 108.000', 'INR 108\u00a0000', 'INR 108000']:
            self.assertEqual(nums('INR 1,08,000'), nums(text))

    def test_larger_groups_and_decimals(self):
        self.assertEqual(nums('INR 12,34,567.50'), Counter({1234567: 1, 50: 1}))
        self.assertEqual(nums('INR 1,23,45,678'), Counter({12345678: 1}))

    def test_changed_amount_is_still_missing(self):
        self.assertEqual(missing_numbers(nums('INR 1,08,000'), nums('INR 108001')), [108000])

    def test_repeated_amount_count_is_preserved(self):
        self.assertEqual(nums('INR 1,08,000; INR 1,08,000.'), Counter({108000: 2}))

    def test_non_grouping_dates_and_identifiers(self):
        self.assertEqual(nums('1,08,2026'), Counter({1: 1, 8: 1, 2026: 1}))
        self.assertEqual(nums('Air Suvidha 2.0; AD 2.1; 09:30'),
                         Counter({2: 2, 0: 1, 1: 1, 9: 1, 30: 1}))

    def test_western_and_malformed_groups(self):
        self.assertEqual(nums('1,000,000'), Counter({1000000: 1}))
        self.assertNotEqual(nums('1,08,00'), Counter({108000: 1}))


if __name__ == '__main__':
    unittest.main()
