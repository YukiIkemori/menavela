"""Price and link classification used by tools/maintenance.py."""
import unittest
from datetime import date

import linkcheck
import prices


class PriceTests(unittest.TestCase):
    def test_amounts_are_normalised(self):
        self.assertEqual(prices.amounts('THB 1,200 or about USD 30; 450 baht'), {'1200', '30', '450'})
        self.assertEqual(prices.amounts('¥3,000 and NT$1,350'), {'3000', '1350'})
        self.assertEqual(prices.amounts('2,565 metres from 08:00'), set())

    def test_table_with_currency_header(self):
        t = ('| Level | 7 days, about UZS | Note |\n| --- | ---: | --- |\n'
             '| Budget | 6,400,000 | 3 nights |\n| Mid | 8,500,000 | 4 nights |')
        self.assertEqual(prices.amounts(t), {'6400000', '8500000'})

    def test_old_list_year(self):
        m = prices.OLD_YEAR.search('the boat uses the district’s 2018 price as a comparison')
        self.assertEqual(next(y for y in m.groups() if y), '2018')
        self.assertIsNone(prices.OLD_YEAR.search('Timur began it in 1380 for THB 100'))


class LinkTests(unittest.TestCase):

    def test_classify(self):
        c = linkcheck.classify
        self.assertEqual(c('https://a.org/x', 404, 'https://a.org/x')['status'], 'broken')
        self.assertEqual(c('https://a.org/x', 403, 'https://a.org/x')['status'], 'blocked')
        self.assertEqual(c('https://a.org/x/y', 200, 'https://a.org/')['status'], 'moved')
        self.assertEqual(c('https://a.org/', 200, 'https://a.org/')['status'], 'ok')
        v = 'https://www.viator.com/tours/Bangkok/Walk/d343-110534P563'
        self.assertEqual(c(v, 200, v)['status'], 'ok')
        self.assertEqual(c(v, 200, 'https://www.viator.com/Bangkok/d343-ttd')['status'], 'broken')


if __name__ == '__main__':
    unittest.main()
