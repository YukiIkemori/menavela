"""The translation-check cache in validate.py must hash every local module translation_check uses."""
import ast, os, sys, tempfile, unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))


def local_imports(module, seen=None):
    seen = set() if seen is None else seen
    tree = ast.parse((TOOLS / f'{module}.py').read_text())
    for node in ast.walk(tree):
        names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
        for name in names:
            root = name.split('.')[0]
            if (TOOLS / f'{root}.py').exists() and root not in seen:
                seen.add(root)
                local_imports(root, seen)
    return seen


class CheckerFilesTest(unittest.TestCase):
    def test_hash_covers_translation_check_imports(self):
        import validate
        hashed = {f.name for f in validate.checker_files()}
        for module in local_imports('translation_check') | {'translation_check'}:
            self.assertIn(f'{module}.py', hashed, f'{module}.py feeds translation_check but is not in checker_files()')



if __name__ == '__main__':
    unittest.main()
