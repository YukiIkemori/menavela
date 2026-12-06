"""Named hotels in the body become disclosed Stay22 links (Yuki, 6 December 2026), without a build."""
import importlib.util
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlparse
import re

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_hotel_links', ROOT / 'site/generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)

GUIDE = {'slug': 'where-to-stay-x', 'hotelBases': [
    {'name': 'Town · Centro', 'address': 'Centro, Town', 'hotels': [
        {'name': 'Casa A', 'address': '1 Main St, Town', 'band': 'budget'},
        {'name': 'Casa A & B Suites', 'address': '2 Main St, Town', 'band': 'mid'}]},
    {'name': 'Official', 'address': 'x', 'officialBookingUrl': 'https://example.org/'},
    {'name': 'Hotel C, Port', 'hotelName': 'Hotel C', 'address': '3 Pier Rd, Port', 'hotel': True}]}


def hrefs(html):
    return re.findall(r'<a class="hotel-link" href="([^"]+)"[^>]*>([^<]+)', html)


class HotelLinks(unittest.TestCase):
    def setUp(self):
        self.hotels = generate.named_hotels(GUIDE)

    def test_named_hotels_indexes_match_the_stay_box(self):
        self.assertEqual([(h['name'], i) for h, i, _ in self.hotels],
                         [('Casa A', 0), ('Casa A & B Suites', 1), ('Hotel C, Port', 1)])

    def test_first_mention_only_longest_name_first(self):
        linked = set()
        html = generate.link_hotel_names('<p>Casa A &amp; B Suites and Casa A.</p>', 'de', 'mexico', GUIDE, self.hotels, linked)
        html += generate.link_hotel_names('<p>Casa A again.</p>', 'de', 'mexico', GUIDE, self.hotels, linked)
        links = hrefs(html)
        self.assertEqual([t for _, t in links], ['Casa A &amp; B Suites', 'Casa A'])
        q = parse_qs(urlparse(links[1][0].replace('&amp;', '&')).query)
        self.assertEqual(q['hotelname'], ['Casa A'])
        self.assertEqual(q['campaign'], ['de_mexico_where_to_stay_x_hotel_0_inline'])
        self.assertIn('rel="sponsored noopener"', html)

    def test_hotel_name_not_display_name_and_no_link_inside_link(self):
        html = generate.link_hotel_names('<p><a href="/en/x/">Hotel C</a> then Hotel C.</p>', 'en', 'mexico', GUIDE, self.hotels, set())
        self.assertTrue(html.startswith('<p><a href="/en/x/">Hotel C</a> then <a class="hotel-link"'))

    def test_inline_link_keeps_itinerary_nights(self):
        guide = {'slug': 'x-7-days', 'hotelBases': [{'name': 'Hotel D', 'address': '4 Rd', 'hotel': True, 'nights': 4}]}
        html = generate.link_hotel_names('<p>Hotel D.</p>', 'en', 'uae', guide, generate.named_hotels(guide), set())
        self.assertIn('data-stay-nights="4"', html)

    def test_word_boundaries(self):
        html = generate.link_hotel_names('<p>Casa Abierta is not Casa A.</p>', 'en', 'mexico', GUIDE, self.hotels, set())
        self.assertEqual([t for _, t in hrefs(html)], ['Casa A'])
        self.assertIn('<p>Casa Abierta is not <a', html)


class BorrowedHotels(unittest.TestCase):
    """site/city-hotels.json: every entry names a district with hotels in an English guide that exists."""
    def test_every_entry_resolves(self):
        import json
        cfg = json.loads((ROOT / 'site/city-hotels.json').read_text())
        for country, guides in cfg.items():
            if country.startswith('_'):
                continue
            for slug, entries in guides.items():
                self.assertTrue((ROOT / 'content' / country / 'en' / f'{slug}.json').exists(), (country, slug))
                for ent in entries:
                    if 'hotels' in ent:   # picked for the guide's own district
                        own = json.loads((ROOT / 'content' / country / 'en' / f'{slug}.json').read_text())
                        self.assertLess(ent['base'], len(own['hotelBases']), (country, slug))
                        self.assertFalse(own['hotelBases'][ent['base']].get('officialBookingUrl'), (country, slug))
                        for h in ent['hotels']:
                            self.assertTrue(h['name'] and h['address'] and h['source'].startswith('https://'), (country, slug, h))
                            self.assertIn(h.get('band', 'mid'), ('budget', 'mid', 'upper'))
                        continue
                    src_country, src_slug = ent['from'].split('/')
                    g = json.loads((ROOT / 'content' / src_country / 'en' / f'{src_slug}.json').read_text())
                    b = next((b for b in g['hotelBases'] if b['name'] == ent['district']), None)
                    self.assertIsNotNone(b, (country, slug, ent))
                    self.assertTrue(b.get('hotels') or b.get('hotel'), (country, slug, ent))


if __name__ == '__main__':
    unittest.main()
