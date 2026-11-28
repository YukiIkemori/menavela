"""Compare translated site copy with English at the same JSON path.

The tables contain both prose and language-neutral data. Only copy, entry-rule
cells and calendar event names are checked; source URLs and table metadata are
not translation pairs.
"""
import json
import re
from pathlib import Path

from translation_check import text_checks


SITE = Path(__file__).resolve().parents[1] / 'site'
NON_TEXT_KEYS = frozenset({
    'id', 'ids', 'url', 'urls', 'href', 'src', 'path', 'slug', 'guide',
    'address', 'addresses', 'checkedOn', 'modifiedAt', 'start', 'end',
    'year', 'count',
})


def _strings(english, translated, path=''):
    """Walk English copy, using the identical path in the target language."""
    if isinstance(english, str):
        if not english.strip() or re.match(r'^(?:https?://|mailto:|/)', english):
            return
        if not re.search(r'[^\W\d_]', re.sub(r'\{[^}]*\}', '', english)):
            return
        yield path, english, translated if isinstance(translated, str) else ''
    elif isinstance(english, dict):
        target = translated if isinstance(translated, dict) else {}
        for key, value in english.items():
            if key not in NON_TEXT_KEYS:
                yield from _strings(value, target.get(key), f'{path}.{key}' if path else key)
    elif isinstance(english, list):
        target = translated if isinstance(translated, list) else []
        for i, value in enumerate(english):
            yield from _strings(value, target[i] if i < len(target) else None, f'{path}[{i}]')


def _localized(copy, prefix):
    if not isinstance(copy, dict) or 'en' not in copy:
        return
    for lang, translated in copy.items():
        if lang == 'en':
            continue
        for path, english, text in _strings(copy['en'], translated):
            yield lang, f'{prefix} {lang} {path}'.rstrip(), english, text


def _compare_copy(data, path=''):
    """Compare copy has both direct language maps and `tripCosts.langs`."""
    if not isinstance(data, dict):
        return
    if 'en' in data:
        yield from _localized(data, f'compare {path}'.rstrip())
        return
    for key, value in data.items():
        if key in ('rows', 'note') or key in NON_TEXT_KEYS:
            continue
        label = f'{path}.{key}' if path else key
        if key == 'langs':
            yield from _localized(value, f'compare {path}'.rstrip())
        else:
            yield from _compare_copy(value, label)


def site_pairs(site_dir=SITE):
    """Yield (language, label, English, translation) for published site copy."""
    site_dir = Path(site_dir)
    for filename, prefix in (('entry-table.json', 'entry table'), ('calendar.json', 'calendar')):
        data = json.loads((site_dir / filename).read_text())
        yield from _localized(data.get('langs'), prefix)
        for i, row in enumerate(data.get('rows', [])):
            if filename == 'entry-table.json':
                identity = row.get('country', i)
                fields = ('visa', 'before', 'passport')
            else:
                identity = row.get('id', i)
                fields = ('name',)
            for field in fields:
                copy = row.get(field)
                if not isinstance(copy, dict) or not isinstance(copy.get('en'), str):
                    continue
                for lang, text in copy.items():
                    if lang != 'en' and isinstance(text, str):
                        yield lang, f'{prefix} {lang} {identity}.{field}', copy['en'], text
    yield from _compare_copy(json.loads((site_dir / 'compare.json').read_text()))


def site_checks(site_dir=SITE, *, published=True, strict=None):
    """Return errors and rollout warnings using the shared text rules."""
    errors, warnings = [], []
    for lang, label, english, translated in site_pairs(site_dir):
        errs, warns = text_checks(lang, english, translated, label=label, published=published, strict=strict)
        errors.extend(errs)
        warnings.extend(warns)
    return errors, warnings
