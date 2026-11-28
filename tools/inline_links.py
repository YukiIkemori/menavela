"""Inline links: [anchor text](country/slug) inside body text. Shared by generate.py and the tools. No CLI except --baseline.

Syntax: `[anchor text](japan/where-to-stay-kyoto)` in a paragraph, bullet, FAQ answer, answer box, intro,
cta, food text, hotel note, offer `fit` or airport `onward`. generate.py renders it as a link to the same
guide in the page's own language (`/de/japan/where-to-stay-kyoto/`). Never in a heading or title field.
Only targets matching `country/slug` are links; any other `[..](..)` (external URL, #anchor, /path) stays
literal text and validate.py fails on it. Translations keep the target, the number and the order of links
and translate only the anchor text.

Legacy: before this feature some published Taiwan, Thailand and South Korea strings already contain literal
markdown with external URLs or `/lang/country/slug/` paths. They are listed by hash in
`tools/inline_links_legacy.json` (made with `python3 tools/inline_links.py --baseline`) and tolerated by
validate.py only while unchanged; any new or edited string with invalid markup is an error.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r'\[([^\[\]]*)\]\(([^()]*)\)')      # any link markup, valid or not
TARGET_RE = re.compile(r'^[a-z0-9-]+/[a-z0-9-]+$')       # country/slug
STRAY_RE = re.compile(r'\]\(')                           # "](" left over after removing well-formed markup
# Fields rendered through generate.text(): the only places a link may appear.
BODY_PATH = re.compile(r'^(?:intro|answer|cta|airport\.(?:onward|alternative\.note)'
                       r'|sections\[\d+\]\.(?:paragraphs|bullets)\[\d+\]'
                       r'|faqs\[\d+\]\.a'
                       r'|food\[\d+\]\.(?:description|whereToLook|mealPlan|caution)'
                       r'|hotelBases\[\d+\]\.note'
                       r'|offers\[\d+\]\.fit)$')
LEGACY_FILE = Path(__file__).resolve().parent / 'inline_links_legacy.json'


def is_valid_target(target):
    return bool(TARGET_RE.match(target))


def find_links(s):
    """[(anchor, target)] for every [..](..) in s, valid or not, in order."""
    return LINK_RE.findall(s)


def targets(s, only_valid=False):
    """Link targets of s in order. only_valid=True keeps just the country/slug ones."""
    return [t for _, t in find_links(s) if not only_valid or is_valid_target(t)]


def strip_links(s):
    """s with every [anchor](target) reduced to its anchor text."""
    return LINK_RE.sub(lambda m: m.group(1), s)


def strip_valid_links(s):
    """As strip_links, but only for country/slug targets (literal legacy markup is left as it is)."""
    return LINK_RE.sub(lambda m: m.group(1) if is_valid_target(m.group(2)) else m.group(0), s)


def invalid_markup(s):
    """Problems in s that stop it being a clean link: non-country/slug targets and malformed leftovers."""
    out = [f'target "{t}" is not country/slug' for _, t in find_links(s) if not is_valid_target(t)]
    if STRAY_RE.search(LINK_RE.sub('', s)):
        out.append('malformed link markup "]("')
    return out


def is_body_path(path):
    return bool(BODY_PATH.match(path))


def walk_strings(o, path=''):
    """(path, string) for every string in a JSON value; paths look like `sections[2].paragraphs[1]`."""
    if isinstance(o, str):
        yield path, o
    elif isinstance(o, dict):
        for k, v in o.items():
            yield from walk_strings(v, f'{path}.{k}' if path else k)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_strings(v, f'{path}[{i}]')


def string_hash(s):
    return hashlib.sha1(s.encode()).hexdigest()[:16]


def load_legacy():
    try:
        return set(json.loads(LEGACY_FILE.read_text())['strings'])
    except (OSError, ValueError, KeyError):
        return set()


def baseline():
    """Record every content string that has invalid markup today (run once; do not re-run to silence new errors)."""
    root = Path(__file__).resolve().parents[1] / 'content'
    found = set()
    for f in sorted(root.glob('*/*/*.json')):
        for path, s in walk_strings(json.loads(f.read_text())):
            if not path.startswith('review') and invalid_markup(s):
                found.add(string_hash(s))
    LEGACY_FILE.write_text(json.dumps({'about': __doc__.split('Legacy:')[1].split('\n\n')[0].strip().replace('\n', ' '),
                                       'strings': sorted(found)}, indent=1) + '\n')
    print(f'{len(found)} legacy strings -> {LEGACY_FILE.name}')


if __name__ == '__main__':
    if sys.argv[1:] == ['--baseline']:
        baseline()
    else:
        sys.exit(__doc__)
