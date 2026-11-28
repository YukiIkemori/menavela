import unittest

import translation_currency as t


class RouteAndRangeTest(unittest.TestCase):
    def test_route_number_before_price_is_not_an_amount(self):
        self.assertEqual(t.currency_issues('fr', '(route 202, AED 80.75)', '(ligne 202, AED 80,75)'), [])

    def test_list_of_price_ranges_is_not_joined(self):
        self.assertEqual(t.currency_issues('pt', 'TRY 200–400, 400–600, 600–800',
                                           'TRY 200–400, 400–600, 600–800'), [])


if __name__ == '__main__':
    unittest.main()
