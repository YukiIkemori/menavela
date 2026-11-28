"""Stay22 deep links, booking components and body dates (review of 2 November 2026, items 4, 6 and 10).
Links are checked by construction only: never open or fetch a Stay22 or Viator URL from a test."""
import importlib.util
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_generate_booking', ROOT / 'site' / 'generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)


def query(url):
    return {k: v[0] for k, v in parse_qs(urlparse(url).query).items()}


class Stay22Links(unittest.TestCase):

    def test_named_hotel_link_dates(self):
        url = generate.stay22_url('de', 'japan', 'kyoto', 'hotel', '1 Example St, Kyoto, Japan', 0, hotelname='Hotel X',
                                  link='https://example.com/hotel-x', checkin='2026-12-01', checkout='2026-12-04', placement='answer')
        self.assertTrue(url.startswith('https://www.stay22.com/allez/booking?'))
        q = query(url)
        self.assertEqual(q['hotelname'], 'Hotel X')
        self.assertEqual(q['link'], 'https://example.com/hotel-x')
        self.assertEqual((q['checkin'], q['checkout']), ('2026-12-01', '2026-12-04'))
        self.assertEqual(q['campaign'], 'de_japan_kyoto_hotel_0_answer')
        self.assertNotIn('-', q['campaign'])   # Stay22 splits campaign values on hyphens

    def test_bad_date_fails(self):
        with self.assertRaises(ValueError):
            generate.stay22_url('en', 'japan', 'kyoto', 'hotel', 'Kyoto', checkin='1 Dec 2026')

    def test_flight_link_unchanged(self):
        q = query(generate.stay22_url('en', 'japan', 'kyoto', 'flight', 'Osaka, Japan', 0, 'KIX'))
        self.assertEqual((q['category'], q['toiata']), ('flight', 'KIX'))

    def test_hotel_button_nights(self):
        base = {'name': 'Hotel X', 'address': '1 Example St, Kyoto, Japan', 'hotel': True, 'nights': 3}
        html = generate.hotel_button('en', 'japan', 'kyoto-3-days', base, 0, 'Compare stays')
        self.assertIn('data-stay-nights="3"', html)
        self.assertIn('rel="sponsored noopener"', html)
        self.assertIn('hotelname=Hotel+X', html)
        fixed = dict(base, checkin='2026-12-01', checkout='2026-12-04')
        self.assertNotIn('data-stay-nights', generate.hotel_button('en', 'japan', 'x', fixed, 0, 'Compare stays'))

    def test_area_base_has_no_hotelname(self):
        html = generate.hotel_button('en', 'japan', 'kyoto', {'name': 'Gion', 'address': 'Gion, Kyoto, Japan'}, 0, 'Compare')
        self.assertNotIn('hotelname', html)


class AnswerBooking(unittest.TestCase):

    def test_allowed_kinds(self):
        self.assertTrue(generate.answer_booking_allowed({'slug': 'kyoto', 'kind': 'destination'}))
        self.assertTrue(generate.answer_booking_allowed({'slug': 'where-to-stay-kyoto', 'kind': 'planning'}))
        self.assertTrue(generate.answer_booking_allowed({'slug': 'japan-trip-cost', 'kind': 'planning'}))
        self.assertFalse(generate.answer_booking_allowed({'slug': 'entry-japan', 'kind': 'planning'}))

    def test_first_base_is_first_hotel(self):
        a = {'hotelBases': [{'name': 'Gion', 'address': 'Gion', 'hotels': [{'name': 'H1', 'address': 'a', 'band': 'budget'}]}]}
        self.assertEqual(generate.first_base(a)['name'], 'H1')

    def test_button_disclosed(self):
        a = {'slug': 'kyoto', 'kind': 'destination', 'answerBooking': True,
             'hotelBases': [{'name': 'Gion', 'address': 'Gion, Kyoto, Japan'}]}
        html = generate.answer_booking('en', 'japan', a)
        self.assertIn(generate.UI['en']['advertising'], html)
        self.assertIn(generate.UI['en']['quickPicks'], html)
        self.assertNotIn('class="disclosure"', html)   # the disclosure sentence is in the footer of every page
        self.assertEqual(html.count('stay22.com/allez/'), 1)
        self.assertEqual(generate.answer_booking('en', 'japan', dict(a, slug='entry-japan', kind='planning')), '')

    def test_on_by_default_and_opt_out(self):
        a = {'slug': 'kyoto', 'kind': 'destination', 'hotelBases': [{'name': 'Gion', 'address': 'Gion, Kyoto, Japan'}]}
        self.assertIn('stay22.com/allez/', generate.answer_booking('en', 'japan', a))
        self.assertEqual(generate.answer_booking('en', 'japan', dict(a, answerBooking=False)), '')


class BodyDates(unittest.TestCase):
    def test_every_language(self):
        for lang in generate.UI:
            out = generate.body_dates('Open from 2026-10-29.', lang)
            self.assertNotIn('2026-10-29', out, lang)

    def test_links_and_urls_untouched(self):
        s = 'See https://example.com/2026-10-29/ and [guide](japan/kyoto).'
        self.assertEqual(generate.body_dates(s, 'fr'), s)


class Labels(unittest.TestCase):
    def test_new_labels_in_every_language(self):
        for lang, u in generate.UI.items():
            self.assertEqual(set(u['hotelBands']), set(generate.HOTEL_BANDS), lang)
            self.assertIn('{date}', u['sectionChecked'], lang)
            for key in generate.TRIP_NEEDS + ('title', 'disclosure'):
                self.assertTrue(u['tripNeeds'][key], (lang, key))



class RenderedComponents(unittest.TestCase):
    def render(self, slug, change):
        import copy
        data = generate.load_country('japan')
        article = copy.deepcopy(data['bySlug'][slug])
        change(article)
        generate.article_page('en', data, generate.merge(article, {}, 'en'))
        return generate.PAGES[f'/en/japan/{slug}/']



if __name__ == '__main__':
    unittest.main()
