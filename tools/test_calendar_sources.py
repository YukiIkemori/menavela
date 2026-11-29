"""Calendar rows, source-only bibliography and CSV export, rendered in memory."""
import copy
import csv
import html
import importlib.util
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_calendar_sources', ROOT / 'site/generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)
import validate


def source(url='https://events.example.gov/holidays?year=2027&lang=en', title='Official holidays', checked='2026-10-21'):
    return {'url': url, 'label': {lang: f'{lang}: {title}' for lang in generate.LANGS}, 'checkedOn': checked}


def calendar():
    a = source()
    b = source('http://llf.or.kr/eng/', 'Festival dates', '2026-10-28')
    row = {'country': 'japan', 'start': '2027-01-01', 'end': '2027-01-01', 'status': 'confirmed',
           'busy': False, 'where': ['*'], 'name': {lang: f'{lang}: First event' for lang in generate.LANGS}}
    rows = [{**copy.deepcopy(row), 'id': 'first', 'source': a},
            {**copy.deepcopy(row), 'id': 'second', 'start': '2027-01-02', 'end': '2027-01-02',
             'name': {lang: f'{lang}: Second event' for lang in generate.LANGS}, 'source': [a, b]}]
    cal = copy.deepcopy(generate.CAL)
    cal['rows'] = rows
    cal['langs'] = {lang: {**cal['langs'][lang], 'colSource': 'Quelle' if lang == 'de' else 'Source',
                           'sourcesIntro': 'Sources used for the events above.'} for lang in ('en', 'de')}
    return cal


def countries():
    guide = {'slug': 'festivals-and-events-japan', 'name': 'Country calendar',
             'sources': [{'url': 'https://irrelevant.example.org/sim', 'label': 'Unrelated SIM card',
                          'checkedOn': '2026-10-30'}]}
    return {'japan': {'bySlug': {guide['slug']: guide},
                      'byLang': {lang: {guide['slug']: guide} for lang in ('en', 'de')}}}


class CalendarSourceRendering(unittest.TestCase):


    def render(self, lang):
        with patch.object(generate, 'CAL', calendar()), patch.object(generate, 'COUNTRIES', countries()), \
             patch.object(generate, 'PUBLIC_SLUGS', ['japan']), patch.object(generate, 'UI_LANGS', ['en', 'de']), \
             patch.object(generate, 'PAGES', {}), patch.object(generate, 'INDEXABLE', {}):
            generate.calendar_page(lang)
            return generate.PAGES[f'/{lang}/{generate.CAL["path"]}/']




    def test_a_missing_source_translation_excludes_that_calendar_language(self):
        cal = calendar()
        del cal['rows'][0]['source']['label']['de']
        with patch.object(generate, 'CAL', cal), patch.object(generate, 'UI_LANGS', ['en', 'de']):
            self.assertEqual(generate.cal_langs(), ['en'])


class CalendarSourceValidation(unittest.TestCase):
    def test_object_and_list_sources_allow_https_and_existing_http_pages(self):
        for row in calendar()['rows']:
            self.assertEqual(validate.calendar_source_errors(row), [])

    def test_missing_empty_and_non_object_sources_fail(self):
        self.assertTrue(validate.calendar_source_errors({}))
        for value in (None, [], {}, '', 42, [None], ['https://events.example.gov/']):
            with self.subTest(value=value):
                self.assertTrue(validate.calendar_source_errors({'source': value}))

    def test_bad_urls_and_non_iso_or_impossible_check_dates_fail(self):
        for url in (None, '', '/relative', 'ftp://events.example.gov/', 'javascript:alert(1)',
                    'https://', 'https://[bad', 'https://events.example.gov/\n'):
            with self.subTest(url=url):
                item = source(); item['url'] = url
                self.assertIn('source[0]: bad URL', validate.calendar_source_errors({'source': item}))
        for checked in (None, '', '20261028', '2026-02-30', '2026-1-01', '2026-10-28T00:00:00Z'):
            with self.subTest(checked=checked):
                item = source(); item['checkedOn'] = checked
                self.assertIn('source[0]: bad checkedOn', validate.calendar_source_errors({'source': item}))

    def test_labels_must_contain_written_text_in_all_fifteen_languages(self):
        for value in ('English label', None, {}, {lang: ' ' for lang in validate.LANGS}):
            item = source(); item['label'] = value
            self.assertTrue(validate.calendar_source_errors({'source': item}))
        for lang in validate.LANGS:
            with self.subTest(lang=lang):
                item = source(); del item['label'][lang]
                self.assertIn('source[0]: labels must be written in all 15 languages',
                              validate.calendar_source_errors({'source': item}))

    def test_calendar_gate_reports_the_row_id_for_missing_sources(self):
        cal = calendar()
        cal['rows'][0].pop('source')
        published = {'japan/festivals-and-events-japan': {}}
        with patch.object(validate, 'CAL', cal), patch.object(validate, 'PUBLIC_COUNTRIES', {'japan'}), \
             patch.object(validate, 'errors', []), patch.object(validate, 'check_entry', return_value=[]):
            validate.check_calendar(published)
            self.assertIn('calendar first: missing or empty source', validate.errors)


A, B = generate.SLUGS[0], generate.SLUGS[1]   # A is public in these tests, B hidden


def english_only_calendar():
    """One row each for A and B, written in English only (rows prepared before the translations)."""
    year = generate.CAL['year']
    def row(country, rid):
        return {'id': rid, 'country': country, 'start': f'{year}-03-05', 'end': f'{year}-03-07', 'status': 'confirmed', 'busy': False,
                'where': ['Somewhere'], 'name': {'en': f'Event of {rid}'},
                'source': {'url': 'https://events.example.gov/', 'label': {'en': 'Official dates'}, 'checkedOn': '2026-11-20'}}
    cal = copy.deepcopy(generate.CAL)
    cal['rows'] = [row(A, 'row-a'), row(B, 'row-b')]
    cal['langs'] = {lang: cal['langs'][lang] for lang in ('en', 'de')}
    return cal


def two_countries():
    out = {}
    for c in (A, B):
        guide = {'slug': f'festivals-and-events-{c}', 'name': 'Country calendar', 'sources': []}
        out[c] = {'slug': c, 'bySlug': {guide['slug']: guide}, 'byLang': {'en': {guide['slug']: guide}}}
    return out


class HiddenCountryRows(unittest.TestCase):
    """Rows of hidden countries are prepared ahead of launch and must stay off every built page."""

    def test_csv_and_page_list_public_countries_only(self):
        with patch.object(generate, 'CAL', english_only_calendar()), patch.object(generate, 'COUNTRIES', two_countries()), \
             patch.object(generate, 'PUBLIC_SLUGS', [A]), patch.object(generate, 'DISPLAY_SLUGS', [A]), patch.object(generate, 'UI_LANGS', ['en']), \
             patch.object(generate, 'PAGES', {}), patch.object(generate, 'INDEXABLE', {}):
            rows = list(csv.reader(io.StringIO(generate.calendar_csv())))
            self.assertEqual([r[1] for r in rows[1:]], ['Event of row-a'])
            generate.calendar_page('en')
            page = generate.PAGES[f'/en/{generate.CAL["path"]}/']
        self.assertIn('Event of row-a', page)
        self.assertNotIn('Event of row-b', page)
        self.assertNotIn(f'/en/{B}/', page)
        self.assertNotIn(f'data-country="{B}"', page)

    def test_no_public_country_means_an_empty_csv(self):
        with patch.object(generate, 'CAL', english_only_calendar()), patch.object(generate, 'PUBLIC_SLUGS', []):
            self.assertEqual(len(generate.calendar_csv().splitlines()), 1)

    def test_no_event_markup_for_a_name_that_is_not_translated(self):
        cal = english_only_calendar()
        row = cal['rows'][0]
        row['start'], row['end'] = '2099-03-05', '2099-03-07'
        with patch.object(generate, 'CAL', cal), patch.object(generate, 'EVENT_ROWS', ['row-a']), \
             patch.object(generate, 'COUNTRIES', two_countries()):
            self.assertIsNone(generate.event_jsonld('de', row, 'https://example.org/de/x/'))
            row['name']['de'] = ''
            self.assertIsNone(generate.event_jsonld('de', row, 'https://example.org/de/x/'))
            ev = generate.event_jsonld('en', row, 'https://example.org/en/x/')
            self.assertEqual((ev['@type'], ev['name'], ev['startDate']), ('Event', 'Event of row-a', '2099-03-05'))
            row['start'], row['end'] = '2099-03', '2099-03'   # month precision: never an Event
            self.assertIsNone(generate.event_jsonld('en', row, 'https://example.org/en/x/'))

    def test_a_language_missing_one_name_gets_no_calendar_page(self):
        cal = english_only_calendar()
        for r in cal['rows']:
            r['name']['de'] = 'Fest'; r['source']['label']['de'] = 'Termine'
        del cal['rows'][1]['name']['de']   # the hidden country's row counts too
        with patch.object(generate, 'CAL', cal), patch.object(generate, 'UI_LANGS', ['en', 'de']):
            self.assertEqual(generate.cal_langs(), ['en'])


class PrelaunchValidation(unittest.TestCase):
    """English-only rows pass only while no country is public."""

    def check(self, cal, public, hidden):
        published = {f'{c}/festivals-and-events-{c}': {} for c in (A, B)}
        with patch.object(validate, 'CAL', cal), patch.object(validate, 'PUBLIC_COUNTRIES', frozenset(public)), \
             patch.object(validate, 'PAGE_COUNTRIES', frozenset(public) | frozenset(hidden)), \
             patch.object(validate, 'errors', []), patch.object(validate, 'check_entry', return_value=[]):
            complete, _ = validate.check_calendar(published)
            return complete, list(validate.errors)

    def test_english_only_rows_pass_before_the_first_public_country(self):
        self.assertEqual(self.check(english_only_calendar(), [], [A, B]), (['en'], []))

    def test_every_language_is_required_once_a_country_is_public(self):
        _, errors = self.check(english_only_calendar(), [A], [B])
        n = len(validate.LANGS)
        self.assertEqual(errors, [f'calendar row-a: source[0]: labels must be written in all {n} languages',
                                  f'calendar row-b: source[0]: labels must be written in all {n} languages'])

    def test_fully_written_rows_of_a_hidden_country_pass_after_launch(self):
        cal = english_only_calendar()
        for r in cal['rows']:
            r['name'] = {lang: 'Name' for lang in validate.LANGS}
            r['source']['label'] = {lang: 'Label' for lang in validate.LANGS}
        self.assertEqual(self.check(cal, [A], [B]), (['en', 'de'], []))

    def test_rows_need_a_public_or_hidden_country_and_english_and_no_half_translation(self):
        _, errors = self.check(english_only_calendar(), [], [A])   # B is neither public nor hidden
        self.assertEqual(errors, [f'calendar row-b: country {B} is not public or hidden'])
        cal = english_only_calendar()
        cal['rows'][0]['name']['de'] = 'Fest'   # one of two names: a half-translated language fails even before launch
        self.assertEqual(self.check(cal, [], [A, B])[1], ["calendar de: incomplete (['row-b'])"])
        cal = english_only_calendar()
        cal['rows'] = [dict(r, name={}) for r in cal['rows']]
        self.assertEqual(self.check(cal, [], [A, B])[1], ["calendar en: incomplete (['row-a', 'row-b'])"])


def entry_table(langs=('en',)):
    cell = lambda: {lang: 'text' for lang in langs}
    copy_en = {'title': 'Entry'}
    return {'rows': [{'country': c, 'guide': f'entry-{c}', 'kind': 'free', 'visa': cell(), 'before': cell(), 'passport': None} for c in (A, B)],
            'langs': {'en': copy_en, 'de': {'title': 'Einreise'}}}


class PrelaunchEntryValidation(unittest.TestCase):
    def check(self, table, public, hidden):
        published = {f'{c}/entry-{c}': {} for c in (A, B)}
        with patch.object(validate, 'ENTRY', table), patch.object(validate, 'PUBLIC_COUNTRIES', frozenset(public)), \
             patch.object(validate, 'PAGE_COUNTRIES', frozenset(public) | frozenset(hidden)), patch.object(validate, 'errors', []):
            return validate.check_entry(published), list(validate.errors)

    def test_english_only_cells_pass_only_before_launch(self):
        self.assertEqual(self.check(entry_table(), [], [A, B]), (['en'], []))
        complete, errors = self.check(entry_table(), [A], [B])
        self.assertEqual(complete, ['en'])
        self.assertEqual(len(errors), 1)
        self.assertTrue(errors[0].startswith('entry table de: incomplete'))
        self.assertEqual(self.check(entry_table(('en', 'de')), [A], [B]), (['en', 'de'], []))

    def test_half_translated_or_missing_english_fails_before_launch(self):
        table = entry_table()
        table['rows'][0]['visa']['de'] = 'Text'
        self.assertTrue(self.check(table, [], [A, B])[1][0].startswith('entry table de: incomplete'))
        table = entry_table(('de',))
        self.assertTrue(self.check(table, [], [A, B])[1][0].startswith('entry table en: incomplete'))

    def test_rows_cover_public_countries_once_and_no_unknown_country(self):
        message = 'entry table: rows must cover every public country once (rows of hidden countries may be prepared)'
        table = entry_table()
        table['rows'] = table['rows'][1:]   # public A has no row
        self.assertIn(message, self.check(table, [A], [B])[1])
        table = entry_table()
        table['rows'].append(dict(table['rows'][0]))   # A twice
        self.assertIn(message, self.check(table, [], [A, B])[1])
        self.assertIn(message, self.check(entry_table(), [A], [])[1])   # B is not a page country


class TwelveGoPlaces(unittest.TestCase):
    def test_every_route_in_twelvego_json_has_both_places_and_a_valid_link(self):
        for item in generate.TWELVEGO['items']:
            for route in item['routes']:
                with self.subTest(guide=item['guide'], route=route):
                    for lang, loc in (('en', 'en'), ('de', 'de'), ('sv', 'en')):
                        self.assertRegex(generate.twelvego_url(route['from'], route['to'], lang),
                                         rf'^https://12go\.asia/{loc}/travel/[a-z-]+/[a-z-]+\?z=')

    def test_an_unknown_place_fails_instead_of_guessing_a_slug(self):
        with self.assertRaises(KeyError):
            generate.twelvego_url('Cairo', 'Atlantis')


if __name__ == '__main__':
    unittest.main()
