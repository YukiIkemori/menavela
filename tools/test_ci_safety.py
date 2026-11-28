"""PR-mode file scoping, English fallback for stale translations, and links to guides that are not live."""
import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'site'))
SPEC = importlib.util.spec_from_file_location('menavela_ci_safety', ROOT / 'site/generate.py')
generate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(generate)
import validate


class ChangedGuides(unittest.TestCase):
    def test_content_only(self):
        self.assertEqual(validate.changed_guides([
            'content/thailand/en/koh-chang.json', 'content/japan/de/kyoto.json',
            'content/japan/photos.json', 'content/japan/routemaps/japan-7-days.json',
            'docs/editions/thailand.md', '.github/workflows/mononippon-redirects.yml']),
            {'thailand/koh-chang', 'japan/kyoto'})

    def test_code_or_ui_change_checks_everything(self):
        for path in ('tools/translation_check.py', 'site/generate.py', 'site/ui.json',
                     '.github/workflows/menavela-pr-check.yml'):
            self.assertIsNone(validate.changed_guides(['content/japan/en/kyoto.json', path]), path)


class LiveLinks(unittest.TestCase):
    def tearDown(self):
        generate.LIVE_LINKS.clear()

    def test_link_to_guide_not_live_is_plain_text(self):
        generate.LIVE_LINKS.update({'de': {'japan/kyoto'}})
        html = generate.text('Siehe [Kyoto](japan/kyoto) und [Ko Chang](thailand/koh-chang).', 'de')
        self.assertIn('<a href="/de/japan/kyoto/">Kyoto</a>', html)
        self.assertIn('und Ko Chang.', html)
        self.assertNotIn('koh-chang', html)


if __name__ == '__main__':
    unittest.main()
