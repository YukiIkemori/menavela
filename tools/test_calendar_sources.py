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


if __name__ == '__main__':
    unittest.main()
