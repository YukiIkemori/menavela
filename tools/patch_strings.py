"""Apply reviewed string fixes to content JSON safely (all checks first; on any problem nothing is written).
Each command below checks AND writes the files in one run; there is no separate apply step.

  python3 tools/patch_strings.py list FIXES.json [--allow-numbers]
      FIXES.json = [{"file": "content/<country>/<lang>/<slug>.json", "path": "sections[2].paragraphs[1]",
                     "old": exact current text, "new": corrected text, "evidence": "..."(optional)}]
      Checks the current text still equals "old", the **bold** count is unchanged and no number is lost.
      --allow-numbers: accept changed numbers (English fact fixes, or a translation number that was wrong).
      --allow-links: accept a change in the inline links [anchor](country/slug) of a string (number, targets or
      order). Without it the old and new text must have the same links, as they must have the same **bold**
      count; use it only to add, move or remove a link, in the English string and in all 14 translations.
      Numbers are compared on the anchor text only, never on a link target.

  python3 tools/patch_strings.py packet IN.json OUT.json
      IN.json  = [{"file", "path", "text", "en"(optional)}]   (written by translation_qa.py --build)
      OUT.json = {"FILE#PATH": new text}                       (only the strings you changed)
      With "en" (retranslation): every English number must appear, bold count and links as in English, not left in
      English, not much shorter than the English (--allow-short to accept a complete short one),
      description 50-170 chars, title <= 80. Without "en" (register fix): numbers and bold as before.

Copy "old" programmatically (json.load the file), never by hand. Writes are serialised by .work/patch.lock,
so several agents can patch at the same time; if "current text differs", someone else changed it: re-read.
"""
import fcntl
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_paths import ROOT, get_path, set_path  # noqa: E402
from inline_links import strip_valid_links, targets  # noqa: E402
from translation_check import missing_numbers, nums, without_named_ordinals  # noqa: E402
from translation_qa import FACTOR, SHORT  # noqa: E402


def missing_vs_english(en, new):
    best = None
    for end_punct in (False, True):  # as translation_check: "¥1,000," joins only with end_punct
        miss = missing_numbers(nums(without_named_ordinals(en), end_punct), nums(new, end_punct))
        if best is None or len(miss) < len(best):
            best = miss
    return best


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in ('list', 'packet'):
        sys.exit(__doc__)
    mode = sys.argv[1]
    allow_numbers = '--allow-numbers' in sys.argv
    allow_short = '--allow-short' in sys.argv
    allow_links = '--allow-links' in sys.argv
    errs, patches = [], []
    if mode == 'packet':
        src = {f"{x['file']}#{x['path']}": x for x in json.loads(Path(sys.argv[2]).read_text())}
        for k, new in json.loads(Path(sys.argv[3]).read_text()).items():
            if k not in src:
                errs.append(f'{k}: id not in packet'); continue
            x = src[k]
            patches.append({'file': x['file'], 'path': x['path'], 'old': x['text'], 'new': new, 'en': x.get('en')})
    else:
        patches = json.loads(Path(sys.argv[2]).read_text())
    (ROOT / '.work').mkdir(exist_ok=True)
    lock = open(ROOT / '.work' / 'patch.lock', 'w')
    fcntl.flock(lock, fcntl.LOCK_EX)
    files = {}
    for x in patches:
        f, p, old, new, en = x['file'], x['path'], x['old'], x['new'], x.get('en')
        key = f'{f}#{p}'
        if f not in files:
            text = (ROOT / f).read_text()
            files[f] = (json.loads(text), text)
        if get_path(files[f][0], p, None) != old:
            errs.append(f'{key}: current text differs from "old" (someone changed it); re-read and redo'); continue
        if not isinstance(new, str) or not new.strip():
            errs.append(f'{key}: empty'); continue
        if en:
            if new == en and len(en) > 25:
                errs.append(f'{key}: identical to English')
            if en.count('**') != new.count('**'):
                errs.append(f'{key}: bold {new.count("**")} vs English {en.count("**")}')
            if not allow_links and targets(en, only_valid=True) != targets(new, only_valid=True):
                errs.append(f'{key}: links {targets(new, only_valid=True)} vs English {targets(en, only_valid=True)} (same targets, count and order)')
            en_s, new_s = strip_valid_links(en), strip_valid_links(new)   # numbers and length: anchor text only
            miss = missing_vs_english(en_s, new_s)
            if miss:
                errs.append(f'{key}: numbers missing vs English {miss}')
            lang = Path(f).parent.name
            if len(en_s) >= 60 and len(new_s) < SHORT * FACTOR.get(lang, 1.0) * len(en_s) and not allow_short:
                errs.append(f'{key}: {len(new_s)} chars for {len(en_s)} English: still compressed? (--allow-short if complete)')
            if p == 'description' and not 50 <= len(new) <= 170:
                errs.append(f'{key}: description {len(new)} chars (50-170)')
            if p == 'title' and len(new) > 80:
                errs.append(f'{key}: title {len(new)} chars (max 80)')
        else:
            if old.count('**') != new.count('**'):
                errs.append(f'{key}: bold markers {old.count("**")} -> {new.count("**")}')
            if not allow_links and targets(old, only_valid=True) != targets(new, only_valid=True):
                errs.append(f'{key}: links {targets(old, only_valid=True)} -> {targets(new, only_valid=True)} (use --allow-links to add, move or remove a link)')
            old_s, new_s = strip_valid_links(old), strip_valid_links(new)
            lost = min((set(nums(old_s, e)) - set(nums(new_s, e)) for e in (False, True)), key=len)  # "¥1,420," as in nums()
            if not allow_numbers and lost:
                errs.append(f'{key}: numbers lost {sorted(lost)}')
        set_path(files[f][0], p, new)
    if errs:
        print(f'{len(errs)} problems, nothing written')
        print('\n'.join(errs[:60]))
        sys.exit(1)
    for f, (data, text) in files.items():
        ind = 1 if text.startswith('{\n "') else 2
        (ROOT / f).write_text(json.dumps(data, ensure_ascii=False, indent=ind) + '\n')
    print(f'OK: {len(patches)} strings in {len(files)} files')


if __name__ == '__main__':
    main()
