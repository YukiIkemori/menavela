"""The founder's travel note (experience.text / experience.alt) is a translatable slot: translation_batch.py apply
rebuilds an overlay from translated_skeleton(), which used to drop the block (2026-11-29, six overlays per language)."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import content_paths  # noqa: E402

EN = {'slug': 'aswan', 'modifiedAt': '2026-11-29', 'title': 'T', 'experience': {
    'section': 2, 'visited': '2010-02', 'text': 'I arrived on the sleeper train.', 'alt': 'The obelisk in its quarry',
    'photo': {'id': 'aswan-note', 'width': 1200, 'height': 900}}}


class ExperiencePaths(unittest.TestCase):
    def test_entries_list_text_and_alt_only(self):
        paths = dict(content_paths.scalar_entries(EN))
        self.assertEqual(paths['experience.text'], 'I arrived on the sleeper train.')
        self.assertEqual(paths['experience.alt'], 'The obelisk in its quarry')
        self.assertFalse([p for p in paths if p.startswith('experience.') and p not in ('experience.text', 'experience.alt')])

    def test_skeleton_keeps_old_translation_and_fills_english(self):
        old = {'experience': {'text': 'Ich kam mit dem Schlafwagenzug an.'}}
        out = content_paths.translated_skeleton(EN, old, {})
        self.assertEqual(out['experience'], {'text': 'Ich kam mit dem Schlafwagenzug an.', 'alt': 'The obelisk in its quarry'})

    def test_skeleton_slot_can_be_set_by_path(self):
        out = content_paths.translated_skeleton(EN, {}, {})
        self.assertEqual(content_paths.get_path(out, 'experience.alt', None), 'The obelisk in its quarry')
        content_paths.set_path(out, 'experience.alt', 'Der Obelisk im Steinbruch')
        self.assertEqual(out['experience']['alt'], 'Der Obelisk im Steinbruch')

    def test_no_block_without_an_english_note(self):
        self.assertNotIn('experience', content_paths.translated_skeleton({'slug': 'x', 'title': 'T'}, {'experience': {'text': 'alt'}}, {}))


if __name__ == '__main__':
    unittest.main()
