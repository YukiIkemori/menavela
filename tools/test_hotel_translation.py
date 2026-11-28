"""Named hotels inside a stay-guide area (hotelBases[i].hotels[j]): note and rate are translatable, the rest stays English."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'site'))
import content_paths  # noqa: E402

SPEC = importlib.util.spec_from_file_location('menavela_generate_hotels', ROOT / 'site' / 'generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)

EN = {'slug': 'where-to-stay-x', 'modifiedAt': '2026-11-02', 'title': 'T', 'hotelBases': [
    {'name': 'Area', 'note': 'area note', 'address': 'Area, City', 'hotels': [
        {'name': 'Hotel One', 'address': '1 Road', 'band': 'budget', 'note': 'n1', 'rate': 'From USD 50'},
        {'name': 'Hotel Two', 'address': '2 Road', 'band': 'mid', 'note': 'n2', 'rate': 'From USD 90'}]}]}


class HotelPaths(unittest.TestCase):
    def test_entries_list_note_and_rate_only(self):
        paths = dict(content_paths.scalar_entries(EN))
        self.assertEqual(paths['hotelBases[0].hotels[1].rate'], 'From USD 90')
        self.assertEqual(paths['hotelBases[0].hotels[0].note'], 'n1')
        self.assertNotIn('hotelBases[0].hotels[0].name', paths)
        self.assertNotIn('hotelBases[0].hotels[0].address', paths)

    def test_skeleton_keeps_old_translation_and_fills_english(self):
        old = {'hotelBases': [{'name': 'Gebiet', 'hotels': [{'note': 'Notiz 1'}]}]}
        out = content_paths.translated_skeleton(EN, old, {})
        self.assertEqual(out['hotelBases'][0]['hotels'], [{'note': 'Notiz 1', 'rate': 'From USD 50'},
                                                          {'note': 'n2', 'rate': 'From USD 90'}])

    def test_merge_takes_note_and_rate_keeps_facts(self):
        tr = {'hotelBases': [{'name': 'Gebiet', 'note': 'Gebietsnotiz', 'hotels': [
            {'note': 'Notiz 1', 'rate': 'Ab 50 USD'}, {'note': 'Notiz 2', 'rate': 'Ab 90 USD'}]}]}
        a = generate.merge(EN, tr, 'de')
        hotel = a['hotelBases'][0]['hotels'][0]
        self.assertEqual((hotel['note'], hotel['rate']), ('Notiz 1', 'Ab 50 USD'))
        self.assertEqual((hotel['name'], hotel['address'], hotel['band']), ('Hotel One', '1 Road', 'budget'))
        self.assertEqual(EN['hotelBases'][0]['hotels'][0]['note'], 'n1')

    def test_merge_rejects_wrong_hotel_count(self):
        tr = {'hotelBases': [{'name': 'Gebiet', 'hotels': [{'note': 'Notiz 1'}]}]}
        with self.assertRaises(ValueError):
            generate.merge(EN, tr, 'de')


if __name__ == '__main__':
    unittest.main()
