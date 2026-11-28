"""Focused generator localization regressions; renders in memory without a build."""
import copy
import html
import importlib.util
import json
import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_generate_i18n', ROOT / 'site' / 'generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)
import translation_check  # noqa: E402


class Images(HTMLParser):
    def __init__(self, markup):
        super().__init__()
        self.alts = []
        self.feed(markup)

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.alts.append(dict(attrs).get('alt'))


class GermanBodyDates(unittest.TestCase):
    def test_valid_dates_and_bold_are_localized(self):
        self.assertEqual(generate.text('Geprüft **2026-10-24**; ab 2024-02-29.', 'de'),
                         'Geprüft <strong>24. Oktober 2026</strong>; ab 29. Februar 2024.')

    def test_invalid_dates_and_non_date_identifiers_stay_literal(self):
        value = '2025-02-29 1900-02-29 2026-13-01 0000-01-01 ID2026-10-24 2026-10-24T09:00'
        self.assertEqual(generate.text(value, 'de'), value)

    def test_url_paths_queries_fragments_and_relative_paths_are_preserved(self):
        urls = ['https://example.org/2026-10-24?q=2026-11-01#2026-12-01',
                'http://example.org/2026-10-24', '//example.org/2026-10-24',
                'www.example.org/2026-10-24', 'ftp://example.org/2026-10-24',
                'mailto:person-2026-10-24@example.org', 'docs/2026-10-24/report']
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(generate.text(f'{url} Termin 2026-10-24.', 'de'),
                                 f'{html.escape(url)} Termin 24. Oktober 2026.')

    def test_link_labels_change_but_targets_and_order_do_not(self):
        value = '[2026-10-24](japan/2026-10-24) und [Plan](taiwan/taipei)'
        self.assertEqual(generate.text(value, 'de'),
                         '<a href="/de/japan/2026-10-24/">24. Oktober 2026</a> und '
                         '<a href="/de/taiwan/taipei/">Plan</a>')
        external = '[2026-10-24](https://example.org/2026-10-24?q=2026-11-01)'
        self.assertEqual(generate.text(external, 'de'),
                         '[24. Oktober 2026](https://example.org/2026-10-24?q=2026-11-01)')

    def test_every_language_formats_body_dates(self):
        # review of 2 November 2026 (item 6): body dates are formatted in every language, links stay untouched
        value = '2026-10-24 **2024-02-29** [Plan](japan/2026-10-24) & <text>'
        for lang in generate.LANGS:
            with self.subTest(lang=lang):
                self.assertEqual(generate.text(value, lang),
                                 f'{generate.e(generate.fmt_date(lang, "2026-10-24"))} <strong>{generate.e(generate.fmt_date(lang, "2024-02-29"))}</strong> '
                                 f'<a href="/{lang}/japan/2026-10-24/">Plan</a> &amp; &lt;text&gt;')


class PolishDecades(unittest.TestCase):
    def test_matching_decade_words_compare_with_the_exact_english_decade(self):
        for decade, word in [('1930', 'trzydziestych'), ('1970', 'siedemdziesiątych')]:
            with self.subTest(decade=decade):
                english = f'From the {decade}s, with 15 hotels.'
                native = f'Od lat {word} XX wieku, z 15 hotelami.'
                compared = translation_check.number_comparison_text('pl', english, native)
                self.assertEqual(translation_check.nums(english), translation_check.nums(compared))

    def test_both_decades_retain_their_numeric_values(self):
        english = 'From the 1930s to the 1970s.'
        native = 'Od lat trzydziestych XX wieku do lat siedemdziesiątych XX wieku.'
        compared = translation_check.number_comparison_text('pl', english, native)
        self.assertEqual(translation_check.nums(compared), translation_check.nums(english))

    def test_wrong_decade_century_plain_year_or_token_is_not_normalized(self):
        cases = [('1930s', 'lat siedemdziesiątych XX wieku'),
                 ('1970s', 'lat trzydziestych XX wieku'),
                 ('1930s', 'lat trzydziestych XIX wieku'),
                 ('1970s', 'lat siedemdziesiątych XXI wieku'),
                 ('1930', 'lat trzydziestych XX wieku'),
                 ('1970', 'lat siedemdziesiątych XX wieku'),
                 ('11930s', 'lat trzydziestych XX wieku'),
                 ('1930s2', 'lat trzydziestych XX wieku')]
        for english, native in cases:
            with self.subTest(english=english, native=native):
                compared = translation_check.number_comparison_text('pl', english, native)
                self.assertEqual(compared, native)
                self.assertTrue(translation_check.missing_numbers(
                    translation_check.nums(english), translation_check.nums(compared)))

    def test_other_languages_and_other_numbers_keep_existing_comparison(self):
        native = 'lat trzydziestych XX wieku, 25'
        for lang in ['de', 'cs', 'hu', 'en']:
            self.assertEqual(translation_check.number_comparison_text(lang, '1930s, 24', native), native)
        compared = translation_check.number_comparison_text('pl', '1930s, 24', native)
        self.assertIn(24, translation_check.missing_numbers(
            translation_check.nums('1930s, 24'), translation_check.nums(compared)))


class PhotoCopy(unittest.TestCase):
    def test_all_front_images_cards_and_preview_alts_use_the_page_language(self):
        self.assertEqual(set(generate.PHOTO_COPY), set(generate.LANGS))
        for lang, row in generate.PHOTO_COPY.items():
            self.assertEqual(set(row['captions']), set(generate.IMAGES))
            with self.subTest(lang=lang):
                # Country-card photos are decorative; the adjacent country link is the label.
                # Front-page heroes and OG previews below still require localized photo alt text.
                cards = generate.cards(lang)
                self.assertEqual(Images(cards).alts, [''] * len(generate.PUBLIC_SLUGS))
                for country in generate.PUBLIC_SLUGS:
                    name = generate.LANGS[lang]['countries'][generate.SLUGS.index(country)]
                    self.assertIn(f'href="/{lang}/{country}/">{html.escape(name)}</a>', cards)
            for country, caption in row['captions'].items():
                with self.subTest(lang=lang, country=country):
                    markup = generate.front_image(country, lang)
                    self.assertEqual(Images(markup).alts, [caption])
                    self.assertIn(f'<figcaption>{html.escape(caption)}</figcaption>', markup)
                    preview = generate.front_og(country, lang)
                    if preview:
                        self.assertEqual(preview['alt'], caption)


    def test_article_photo_overlays_still_take_priority(self):
        data = {'photos': {'photo': {'alt': 'English alt', 'caption': 'English caption'}}}
        overlay = {'photoText': {'photo': {'alt': 'Deutscher Alternativtext', 'caption': 'Deutsche Bildzeile'}}}
        photo = generate.photo_text(data, 'photo', overlay)
        self.assertEqual(photo['alt'], 'Deutscher Alternativtext')
        self.assertEqual(photo['caption'], 'Deutsche Bildzeile')
        self.assertEqual(data['photos']['photo']['alt'], 'English alt')


class OffersPlacement(unittest.TestCase):
    def render(self, sections, lang='en', short=False):
        data = generate.load_country('japan')
        english = copy.deepcopy(data['bySlug']['japan-7-days'])
        for offer, section in zip(english['offers'], sections):
            offer.pop('section', None)
            if section is not None:
                offer['section'] = section
        overlay = json.loads((ROOT / 'content/japan' / lang / 'japan-7-days.json').read_text()) if lang != 'en' else {}
        # A translation cannot override the English placement metadata.
        for offer in overlay.get('offers', []):
            offer['section'] = 0
        article = generate.merge(english, overlay, lang)
        if short:
            article['sections'] = article['sections'][:1]
        generate.article_page(lang, data, article)
        markup = generate.PAGES[f'/{lang}/japan/japan-7-days/']
        boxes = re.findall(r'<aside class="offers-box" id="([^"]+)" data-pagefind-ignore>(.*?)</aside>', markup, re.S)
        return article, markup, boxes


if __name__ == '__main__':
    unittest.main()
