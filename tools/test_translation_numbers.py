"""Numeric checks accept native notation without forgiving changed values."""
from collections import Counter
import unittest
import translation_check as checker
import translation_numbers as formatter


class NativeNumberTests(unittest.TestCase):
    def test_single_roman_centuries(self):
        for text in ('Ve siècle', 'V secolo', 'siglo V', 'século V',
                     'secolul al V-lea', 'V wieku', 'V. század',
                     'V århundre', 'V århundradet', 'V århundredet'):
            with self.subTest(text=text):
                self.assertEqual(checker.nums(text), Counter({5: 1}))
        self.assertEqual(checker.nums('Xe siècle'), Counter({10: 1}))
        self.assertEqual(checker.nums('I century'), Counter({1: 1}))

    def test_existing_roman_centuries_are_counted_once(self):
        self.assertEqual(checker.nums('XV secolo, XVI siècle, XVII century'),
                         Counter({15: 1, 16: 1, 17: 1}))

    def test_compatibility_digits_keep_their_value(self):
        self.assertEqual(checker.nums('952,63 km²'), checker.nums('952.63 km2'))
        self.assertEqual(checker.nums('１２ km³'), checker.nums('12 km3'))
        self.assertEqual(checker.nums('１２ km³'), Counter({12: 1}))

    def test_group_spaces_do_not_merge_adjacent_measurements(self):
        for space in ('\u00a0', '\u202f', '\u2009'):
            with self.subTest(space=space):
                self.assertEqual(checker.nums('¥2' + space + '100 160 cm'),
                                 Counter({2100: 1, 160: 1}))

    def test_vulgar_fraction_does_not_create_spurious_digits(self):
        self.assertEqual(checker.nums('1½ hours'), Counter({1: 1}))

    def test_unit_exponents_are_not_extra_quantities(self):
        for text in ('19 m²', '19 m2', '19 mp', '19 square metres'):
            with self.subTest(text=text):
                self.assertEqual(checker.nums(text), Counter({19: 1}))
        self.assertEqual(checker.missing_numbers(checker.nums('19 m²'),
                                                checker.nums('20 mp')), [19])

    def test_ordinary_letters_are_not_roman_numbers(self):
        self.assertEqual(checker.nums('I went to King V. Use 12 V; v století.'),
                         Counter({12: 1}))

    def test_wrong_values_still_fail(self):
        self.assertEqual(checker.missing_numbers(checker.nums('5th century'),
                                                checker.nums('VI secolo')), [5])
        self.assertEqual(checker.missing_numbers(checker.nums('952.63 km2'),
                                                checker.nums('953,63 km²')), [952])


class IdentifierFormattingTests(unittest.TestCase):
    def test_named_product_versions_stay_literal(self):
        for lang in formatter.DOT | formatter.SPACE | formatter.PLAIN4:
            text = 'Air Suvidha 2.0 and YouBike 2.0 cost EUR 2.50.'
            out = formatter.convert(lang, text, text)
            self.assertIn('Air Suvidha 2.0', out)
            self.assertIn('YouBike 2.0', out)
            self.assertIn('EUR 2,50', out)

    def test_event_names_clause_numbers_and_clock_ranges_stay_literal(self):
        en = 'The Jeju 4.3 Peace Park; the carrier\u2019s conditions (1.16); lunch 12.00-3.00 pm, rooms USD 35.20.'
        out = formatter.convert('fr', 'Le Jeju 4.3 Peace Park ; conditions (1.16) ; déjeuner 12.00-3.00, chambres USD 35.20.', en)
        self.assertIn('Jeju 4.3', out)
        self.assertIn('(1.16)', out)
        self.assertIn('12.00-3.00', out)
        self.assertIn('USD 35,20', out)
        en = 'Bands 21.01-28.00 km cost RM3.40; open 09.00–21.00.'
        out = formatter.convert('ro', 'Benzile 21.01-28.00 km costă RM3.40; deschis 09.00–21.00.', en)
        self.assertIn('21,01-28,00 km', out)
        self.assertIn('09.00–21.00', out)

    def test_same_value_as_fare_still_converts(self):
        en = 'Jeju road 5.16 costs USD 5.16.'
        self.assertEqual(formatter.convert('de', 'Die Straße 5.16 kostet USD 5.16.', en),
                         'Die Straße 5.16 kostet USD 5,16.')
        en = 'Hanoi Metro Line 3.1 costs USD 3.1.'
        self.assertEqual(formatter.convert('fr', 'La ligne 3.1 coûte USD 3.1.', en),
                         'La ligne 3.1 coûte USD 3,1.')

    def test_native_suffix_identifiers(self):
        en = 'Take Hanoi Metro Line 3.1 or Jeju 5.16 Road.'
        self.assertEqual(formatter.convert('hu', 'A 3.1-es metróvonal és az 5.16-os út.', en),
                         'A 3.1-es metróvonal és az 5.16-os út.')
        self.assertEqual(formatter.convert('fi', 'Metrolinja 3.1 ja 5.16-tie.', en),
                         'Metrolinja 3.1 ja 5.16-tie.')

    def test_coordinated_lines_and_native_road_suffixes(self):
        en = 'Use Hanoi lines 2A and 3.1, and Jeju 5.16 Road.'
        for lang, text in [('fr', 'Les lignes 2A et 3.1.'), ('de', 'Die Linien 2A und 3.1.'),
                           ('fi', 'Hanoin linjoilla 2A ja 3.1.'), ('hu', 'A 3.1 jelű vonalán.')]:
            self.assertEqual(formatter.convert(lang, text, en), text)
        for lang, text in [('de', 'Die 5.16-Straße.'), ('da', '5.16-vejen.'),
                           ('no', '5.16-veien.'), ('sv', '5.16-vägen.'),
                           ('it', 'La strada 5.16.'), ('nl', 'De 5.16-weg.')]:
            self.assertEqual(formatter.convert(lang, text, en), text)

    def test_exception_requires_matching_source_identifier(self):
        self.assertEqual(formatter.convert('de', 'Linie 3.1', 'A 3.1 km walk.'), 'Linie 3,1')
        self.assertEqual(formatter.convert('de', 'YouBike 3.0', 'YouBike 2.0 and a 3.0 km walk.'),
                         'YouBike 3,0')

    def test_existing_thousands_and_decimal_formatting(self):
        self.assertEqual(formatter.convert('de', 'EUR 1,050.50', 'EUR 1,050.50'), 'EUR 1.050,50')
        self.assertEqual(formatter.convert('fi', 'EUR 1,050.50', 'EUR 1,050.50'), 'EUR 1\u00a0050,50')

    def test_literal_local_notation_explanation_is_not_a_decimal(self):
        en = 'A menu that says 50.000 means fifty thousand rupiah, not fifty.'
        text = 'Auf der Karte bedeutet 50.000 fünfzigtausend Rupiah.'
        self.assertEqual(formatter.convert('de', text, en), text)


if __name__ == '__main__':
    unittest.main()
