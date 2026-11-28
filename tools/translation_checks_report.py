"""Measure currency/date/negation candidates without editing translation content.

Run from the repository root:
  python3 tools/translation_checks_report.py \
    --json .work/translation-checks/report/full.json \
    --markdown docs/precheck/translation-checks-2026-10-31.md

The default scope is every guide for which BOTH source and overlay are published,
plus the entry table, calendar and comparison copy checked by site_translation_checks.
Full strings stay in ignored scratch JSON; one compact Markdown record lists every
hit with excerpts. The Markdown writer refuses to exceed the 2 MB docs limit.
"""

import argparse
from collections import Counter
from datetime import date
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from translation_check import LANGS, pairs  # noqa: E402

RULES = ('currency', 'date', 'negation')
MAX_MARKDOWN_BYTES = 2_000_000
# This baseline intentionally requires verbatim English ISO dates. It does not
# recognize local date spellings, which the normalized date checker accepts.
ISO_DATE = re.compile(r'(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)')
ISO_DATE_FORM = re.compile(r'(?<!\w)[12]\d{3}-(?:0[1-9]|1[012])'
                           r'(?:-(?:0[1-9]|[12]\d|3[01]))?(?![\w-])')


def published_pairs(root=ROOT, langs=None):
    """Yield (file, language, path, English, translation) in stable order."""
    langs = sorted(LANGS if langs is None else langs)
    for source in sorted((root / 'content').glob('*/en/*.json')):
        en = json.loads(source.read_text(encoding='utf-8'))
        if en.get('review', {}).get('status') != 'published':
            continue
        for lang in langs:
            overlay = source.parent.parent / lang / source.name
            if not overlay.is_file():
                continue
            tr = json.loads(overlay.read_text(encoding='utf-8'))
            if tr.get('review', {}).get('status') != 'published':
                continue
            for path, english, translation in pairs(en, tr):
                yield overlay.relative_to(root).as_posix(), lang, path, english, translation


def all_pairs(root=ROOT, langs=None):
    """Include published article overlays and the generated site's shared copy."""
    from site_translation_checks import site_pairs

    yield from published_pairs(root, langs)
    selected = set(LANGS if langs is None else langs)
    site_files = {'entry table': 'entry-table.json', 'calendar': 'calendar.json',
                  'compare': 'compare.json'}
    for lang, path, english, translation in site_pairs(root / 'site'):
        if lang not in selected:
            continue
        prefix = next((prefix for prefix in site_files if path.startswith(prefix + ' ')), None)
        if prefix is None:
            raise ValueError(f'unknown site pair source: {path}')
        yield 'site/' + site_files[prefix], lang, path, english, translation


def naive_date_missing(english, translation):
    """English ISO dates absent verbatim; intentionally ignores local formats."""
    return sorted(set(ISO_DATE.findall(english)) - set(ISO_DATE.findall(translation)))


def measure(rows, checks, prepare_text=lambda value: value, progress=None):
    """Evaluate a row iterable; checks map rule names to (lang,en,tr)->messages.

    Cache duplicate prose between guide/UI uses. Rule-specific source parsing is
    cached inside the rule modules, so an English string is parsed once rather
    than once for each of its 14 overlays.
    """
    hits = []
    scanned = Counter()
    files = set()
    baseline = Counter()
    baseline_overlap = Counter()
    baseline_date_counts = Counter()
    iso_target_baseline = Counter()
    iso_target_overlap = Counter()

    @lru_cache(maxsize=131072)
    def prepared(value):
        return prepare_text(value)

    @lru_cache(maxsize=32768)
    def checked(lang, english, translation):
        return tuple((rule, tuple(checks[rule](lang, english, translation))) for rule in RULES)

    @lru_cache(maxsize=32768)
    def iso_only_target_check(lang, english, translation):
        # Same source normalization and matching as the actual date check,
        # deliberately hiding every non-ISO target date spelling.
        return bool(checks['date'](lang, english, ' '.join(ISO_DATE_FORM.findall(translation))))

    for scanned_count, (file, lang, path, english, translation) in enumerate(rows, 1):
        if progress and scanned_count % 50_000 == 0:
            progress(scanned_count)
        scanned[lang] += 1
        files.add((file, lang))
        a, b = prepared(english), prepared(translation)
        missing_dates = naive_date_missing(a, b)
        if missing_dates:
            baseline[lang] += 1
            baseline_date_counts.update(missing_dates)
        iso_only_hit = iso_only_target_check(lang, a, b)
        if iso_only_hit:
            iso_target_baseline[lang] += 1
        for rule, messages in checked(lang, a, b):
            if not messages:
                continue
            if rule == 'date' and missing_dates:
                baseline_overlap[lang] += 1
            if rule == 'date' and iso_only_hit:
                iso_target_overlap[lang] += 1
            hits.append({'file': file, 'lang': lang, 'path': path, 'rule': rule,
                         'english': english, 'translation': translation,
                         'messages': list(messages)})
    hits.sort(key=lambda hit: (hit['lang'], hit['rule'], hit['file'], hit['path']))
    counts = {lang: {rule: 0 for rule in RULES} for lang in sorted(scanned)}
    for hit in hits:
        counts[hit['lang']][hit['rule']] += 1
    guide_files = {file for file, lang in files if file.startswith('content/')}
    guide_sources = {(Path(file).parts[1], Path(file).name) for file in guide_files}
    return {'schemaVersion': 1,
            'scope': 'published English + published article overlays; site entry-table/calendar/compare copy',
            'languages': sorted(scanned), 'files': len(files),
            'publishedEnglishGuides': len(guide_sources), 'publishedOverlays': len(guide_files),
            'scannedPairs': sum(scanned.values()), 'scannedByLanguage': dict(sorted(scanned.items())),
            'hitCounts': counts,
            'uniqueHitStrings': len({(h['file'], h['lang'], h['path']) for h in hits}),
            'isoOnlyTargetDateBaseline': {
                'definition': 'same normalized English dates and matching as actual date checker, but target parser sees only YYYY-MM[-DD] spellings',
                'strings': sum(iso_target_baseline.values()),
                'byLanguage': {lang: iso_target_baseline[lang] for lang in sorted(scanned)},
                'alsoNormalizedDateHit': sum(iso_target_overlap.values()),
                'notFlaggedAfterNormalization': sum(iso_target_baseline.values()) - sum(iso_target_overlap.values())},
            'naiveIsoDateBaseline': {
                'definition': 'strings with at least one English YYYY-MM-DD date missing verbatim in translation, after link/URL exclusion',
                'strings': sum(baseline.values()),
                'byLanguage': {lang: baseline[lang] for lang in sorted(scanned)},
                'byDate': dict(sorted(baseline_date_counts.items())),
                'alsoNormalizedDateHit': sum(baseline_overlap.values()),
                'notFlaggedAfterNormalization': sum(baseline.values()) - sum(baseline_overlap.values())},
            'hits': hits}


def excerpt(value, limit=130):
    value = ' '.join(value.split())
    return value if len(value) <= limit else value[:limit - 1].rstrip() + '…'


def source_identity(hit):
    """A shared English source/path, with the target language removed."""
    file, path, lang = hit['file'], hit['path'], hit['lang']
    if file.startswith('content/'):
        parts = list(Path(file).parts)
        parts[2] = 'en'
        file = '/'.join(parts)
    else:
        path = path.replace(' ' + lang + ' ', ' [lang] ', 1)
    return file, path


def quoted_excerpt(value, limit):
    # Escaping keeps truncated Markdown emphasis/links from changing the report.
    value = re.sub(r'([\\`*_\[\]<>])', r'\\\1', excerpt(value, limit))
    return '“' + value + '”'


def render_markdown(report, report_date, excerpt_chars=32):
    """Return the complete bounded review record; never silently omit hits."""
    totals = Counter({rule: sum(row[rule] for row in report['hitCounts'].values()) for rule in RULES})
    baseline = report['naiveIsoDateBaseline']
    target_baseline = report['isoOnlyTargetDateBaseline']
    lines = [f'# Translation checker measurement — {report_date}', '',
             f"Source content commit: `{report.get('sourceCommit', 'unknown')}`. "
             f"Scanned {report['scannedPairs']:,} English/translation string pairs in "
             f"{report['files']:,} language/file combinations. "
             f"Articles: {report['publishedEnglishGuides']:,} English guides and "
             f"{report['publishedOverlays']:,} published overlays. "
             f"Scope: {report['scope']}.", '',
             'These are mechanical review candidates, not adjudicated translation errors. '
             'Currency and date checks normalize supported local forms. Negation is an advisory '
             'presence heuristic; grammatical rewrites can be valid. Numbers retain their existing '
             'checker. No content or review status was changed.', '',
             f"The baseline that normalizes English dates but reads only ISO dates in translations "
             f"flags {target_baseline['strings']:,} strings. Of those, "
             f"{target_baseline['notFlaggedAfterNormalization']:,} are not flagged after local target "
             f"date normalization; {target_baseline['alsoNormalizedDateHit']:,} remain date candidates. "
             'This is a reduction in mechanical candidates, not a manual false-positive verdict.', '',
             f"A narrower baseline requiring verbatim English YYYY-MM-DD dates flags "
             f"{baseline['strings']:,} strings. Of those, "
             f"{baseline['notFlaggedAfterNormalization']:,} are cleared by local date normalization, "
             f"while {baseline['alsoNormalizedDateHit']:,} remain candidates. This narrower baseline "
             'excludes named English dates, so its count differs from a target-only ISO parser.', '',
             '| Language | Pairs | Currency | Date | Negation | ISO-only target dates |',
             '| --- | ---: | ---: | ---: | ---: | ---: |']
    for lang in report['languages']:
        counts = report['hitCounts'][lang]
        lines.append(f"| {lang} | {report['scannedByLanguage'][lang]} | {counts['currency']} | "
                     f"{counts['date']} | {counts['negation']} | {target_baseline['byLanguage'][lang]} |")
    lines.extend([f"| **Total** | **{report['scannedPairs']}** | **{totals['currency']}** | "
                  f"**{totals['date']}** | **{totals['negation']}** | **{target_baseline['strings']}** |", '',
                  f"{len(report['hits']):,} rule hits across {report['uniqueHitStrings']:,} unique strings. "
                  f"Every rule hit follows; excerpts are at most {excerpt_chars} characters. "
                  'A string can appear under more than one rule. Full strings and messages are in the '
                  'reproducible scratch JSON, which is not committed.', '',
                  'Reproduce the final measurements from the repository root:', '', '```sh',
                  'python3 tools/translation_checks_report.py \\',
                  '  --json .work/translation-checks/report/full.json \\',
                  f'  --markdown docs/precheck/translation-checks-{report_date}.md \\',
                  f'  --date {report_date}', '```', ''])
    if report.get('initialHitCounts'):
        lines.extend(['## Initial and final checker candidates', '',
                      'Initial counts were measured before the locale parser refinements. '
                      'The final column uses the current implementation; these are candidate counts, '
                      'not counts of content fixes. The historical initial counts are retained here; '
                      'the reproduction command recomputes the final measurements.', '',
                      '| Language | Currency initial/final | Date initial/final | Negation initial/final |',
                      '| --- | ---: | ---: | ---: |'])
        for lang in report['languages']:
            before, after = report['initialHitCounts'][lang], report['hitCounts'][lang]
            lines.append('| ' + lang + ' | ' + ' | '.join(
                f"{before[rule]}/{after[rule]}" for rule in RULES) + ' |')
        initial_totals = {rule: sum(row[rule] for row in report['initialHitCounts'].values())
                          for rule in RULES}
        lines.append('| **Total** | ' + ' | '.join(
            f"**{initial_totals[rule]}/{totals[rule]}**" for rule in RULES) + ' |')
        lines.append('')
    lines.extend(['## Every final hit', '',
                  'C = currency, D = date, N = advisory negation/limitation. '
                  'Each source file and JSON path appears once with its English excerpt. '
                  'Each language line is its translation excerpt and all rules that flagged it. '
                  'For article overlays, replace `/en/` in the heading with the language code '
                  'to find the target file. Site labels use `[lang]` for that line’s language. '
                  'Excerpts are locators; use the exact file/path for complete prose. '
                  'No hit is omitted; full messages remain in scratch JSON.', ''])
    grouped = {}
    for hit in report['hits']:
        source_file, source_path = source_identity(hit)
        key = (source_file, source_path, hit['english'])
        targets = grouped.setdefault(key, {})
        target = targets.setdefault((hit['lang'], hit['translation']), set())
        target.add(hit['rule'])
    current_file = None
    letters = {'currency': 'C', 'date': 'D', 'negation': 'N'}
    for (source_file, source_path, english), targets in sorted(grouped.items()):
        if source_file != current_file:
            lines.extend([f'### `{source_file}`', ''])
            current_file = source_file
        lines.extend([f'`{source_path}` · EN: {quoted_excerpt(english, excerpt_chars)}', ''])
        for (lang, translated), rules in sorted(targets.items()):
            flags = ''.join(letters[rule] for rule in RULES if rule in rules)
            lines.append(f'- {lang} {flags}: {quoted_excerpt(translated, excerpt_chars)}')
        lines.append('')
    return '\n'.join(lines) + '\n'


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, required=True, help='full ignored scratch JSON')
    parser.add_argument('--markdown', type=Path, help='one compact summary with every hit')
    parser.add_argument('--date', default=date.today().isoformat())
    parser.add_argument('--excerpt-chars', type=int, default=32)
    parser.add_argument('--baseline', type=Path, help='prior summary JSON for before/after counts')
    args = parser.parse_args(argv)
    if args.excerpt_chars < 20:
        parser.error('--excerpt-chars must be at least 20')
    scratch = (ROOT / '.work').resolve()
    json_path = args.json.resolve()
    if not json_path.is_relative_to(scratch):
        parser.error('--json must be inside ignored .work/')
    # Lazy imports make the reporting helpers independently usable in fixtures.
    from translation_check import comparison_text
    from translation_currency import currency_issues
    from translation_dates import date_issues
    from translation_negation import negation_issues
    checks = {'currency': currency_issues, 'date': date_issues, 'negation': negation_issues}
    report = measure(all_pairs(), checks, comparison_text,
                     lambda count: print(f'Scanned {count:,} pairs', file=sys.stderr, flush=True))
    report['sourceCommit'] = subprocess.check_output(
        ['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    report['reportDate'] = args.date
    if args.baseline:
        initial = json.loads(args.baseline.read_text(encoding='utf-8'))
        report['initialHitCounts'] = initial['hitCounts']
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    if args.markdown:
        for excerpt_chars in sorted({args.excerpt_chars, 24, 20}, reverse=True):
            if excerpt_chars > args.excerpt_chars:
                continue
            markdown = render_markdown(report, args.date, excerpt_chars)
            size = len(markdown.encode('utf-8'))
            if size <= MAX_MARKDOWN_BYTES:
                break
        if size > MAX_MARKDOWN_BYTES:
            parser.exit(2, f'Markdown would be {size:,} bytes (limit {MAX_MARKDOWN_BYTES:,}); '
                        f'not written. Full JSON is at {json_path}.\n')
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(markdown, encoding='utf-8')
    print(json.dumps({key: value for key, value in report.items() if key != 'hits'},
                     ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
