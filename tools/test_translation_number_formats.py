"""Original cited titles retain their spelling; translated prose gets local numbers."""
import unittest
from translation_numbers import convert_entry


class SourceTitleFormats(unittest.TestCase):
    def test_original_title_is_preserved(self):
        title = 'Lumbini records tourist arrival of 1.17 million in 2024'
        self.assertEqual(convert_entry('de', 'sources[6].label', title, title), title)

    def test_source_support_prose_still_gets_local_numbers(self):
        text = '1.17 million arrivals'
        self.assertEqual(convert_entry('de', 'sources[6].supports', text, text),
                         '1,17 million arrivals')

    def test_translated_descriptive_label_gets_local_numbers(self):
        self.assertEqual(convert_entry('de', 'sources[6].label', '1.17 Millionen Ankünfte',
                                       '1.17 million arrivals'), '1,17 Millionen Ankünfte')


class ClockTimes(unittest.TestCase):
    def test_english_clock_times_stay_times(self):
        en = 'Matara at 06.05 AM, the daily 05.45 Yal Devi, open 17.00 to 18.00, 120.74 km'
        de = 'Matara um 06.05 Uhr, der tägliche 05.45 Yal Devi, geöffnet 17.00 bis 18.00, 120.74 km'
        self.assertEqual(convert_entry('de', 'sections[0].paragraphs[0]', de, en),
                         'Matara um 06.05 Uhr, der tägliche 05.45 Yal Devi, geöffnet 17.00 bis 18.00, 120,74 km')


if __name__ == '__main__':
    unittest.main()
