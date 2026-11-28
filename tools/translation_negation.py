"""Warning-only lexical check for possibly dropped negation or limitation.

``negation_issues(lang, english, translated)`` returns messages for human review.
An empty result is not proof of equivalent meaning: one target cue can mask a
different missing condition, and idiomatic rewrites may contain none of our cues.
No translation, content edits, network access, or acceptance decision occurs here.
Locale expressions and their scope are visible in translation_negation.json.
"""

import json
from functools import lru_cache
from pathlib import Path
import re
import unicodedata


CONFIG = Path(__file__).with_suffix('.json')
_APOSTROPHES = str.maketrans({c: "'" for c in '\u2018\u2019\u201b\u02bc\uff07'})
_SOURCE = re.compile(
    r"\b(?:not|never|without|except|only|unless|cannot|no(?!\.\s*\d))\b|n't\b"
)
# Protect dots before splitting, including every dot inside dotted abbreviations.
# Suppressing an ambiguous boundary is preferable to inventing sentence pairs.
_ABBREVIATIONS = re.compile(
    r'(?<!\w)(?:e\.g|i\.e|a\.m|p\.m|am|pm|no|nos|nr|dr|mr|mrs|ms|st|'
    r'vs|etc|approx|fig|inc|ltd|jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\.'
    r'(?!\w)'
)
_MONTHS = (
    r'january|february|march|april|may|june|july|august|september|october|november|december|'
    r'januar|februar|märz|mai|juni|juli|oktober|dezember|'
    r'janvier|février|mars|avril|juin|juillet|août|septembre|octobre|novembre|décembre|'
    r'gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|dicembre|'
    r'enero|febrero|abril|mayo|junio|julio|septiembre|octubre|noviembre|diciembre|'
    r'janeiro|fevereiro|março|maio|junho|julho|setembro|outubro|novembro|dezembro|'
    r'leden|ledna|únor|února|březen|března|duben|dubna|květen|května|červen|června|'
    r'červenec|července|srpen|srpna|září|říjen|října|listopad|listopadu|prosinec|prosince|'
    r'januari|februari|maart|augustus|augusti|marts|maj|'
    r'január|február|március|április|május|június|július|augusztus|szeptember|október|'
    r'ianuarie|februarie|martie|aprilie|iunie|iulie|septembrie|octombrie|noiembrie|decembrie|'
    r'stycznia|lutego|marca|kwietnia|maja|czerwca|lipca|sierpnia|września|października|'
    r'listopada|grudnia|tammikuu\w*|helmikuu\w*|maaliskuu\w*|'
    r'huhtikuu\w*|toukokuu\w*|kesäkuu\w*|heinäkuu\w*|elokuu\w*|syyskuu\w*|'
    r'lokakuu\w*|marraskuu\w*|joulukuu\w*|'
    r'jan\.?|feb\.?|mar\.?|apr\.?|jun\.?|jul\.?|aug\.?|sep\.?|sept\.?|oct\.?|nov\.?|dec\.?'
)
_DATE_DOT = re.compile(r'(?<=\d)\.(?=\s*(?:\d|(?:' + _MONTHS + r')\b))')
_BOUNDARY = re.compile(r'''[.!?]+["'”’»\)\]]*(?:\s+|$)''')


def _normalise(text):
    return unicodedata.normalize('NFC', text).translate(_APOSTROPHES).casefold()


def _sentences(text):
    """Conservative sentence chunks, preserving decimals, dates and abbreviations."""
    protected = _ABBREVIATIONS.sub(lambda m: m[0].replace('.', '\ue000'), text)
    protected = _DATE_DOT.sub('\ue000', protected)
    # Periods in decimal/time/date components must not create extra chunks.
    protected = re.sub(r'(?<=\d)\.(?=\d)', '\ue000', protected)
    parts, start = [], 0
    for boundary in _BOUNDARY.finditer(protected):
        chunk = protected[start:boundary.end()].strip()
        if chunk:
            parts.append(chunk.replace('\ue000', '.'))
        start = boundary.end()
    if protected[start:].strip():
        parts.append(protected[start:].strip().replace('\ue000', '.'))
    return parts


@lru_cache(maxsize=1)
def _configuration():
    data = json.loads(CONFIG.read_text(encoding='utf-8'))
    if data.get('version') != 1:
        raise ValueError('unsupported negation pattern version')
    return data


@lru_cache(maxsize=1)
def _locale_patterns():
    return {
        lang: [re.compile(pattern) for pattern in entry['patterns']]
        for lang, entry in _configuration()['locales'].items()
    }


@lru_cache(maxsize=1)
def _source_ignores():
    return [re.compile(entry['pattern']) for entry in _configuration().get('source_ignore', [])]


def negation_issues(lang, english, translated):
    """Return review warnings, never blocking errors or suggested replacements.

    With equal sentence counts, inspect matching sentence positions. Otherwise
    compare the whole string because sentence rewrites defeat naive alignment.
    Unsupported locales have no lexical coverage and return no warnings.
    """
    source, target = _normalise(english), _normalise(translated)
    if not _SOURCE.search(source):
        return []
    try:
        patterns = _locale_patterns().get(lang)
        # Exact documented proper names may contain a non-English word "no".
        # Remove only those named phrases; real conditions elsewhere still count.
        for pattern in _source_ignores():
            source = pattern.sub(' ', source)
    except (OSError, ValueError, KeyError, TypeError, re.error) as error:
        # Configuration trouble must remain advisory to a caller's gate too.
        return [f'negation check unavailable; review manually ({error})']
    if patterns is None:
        return []
    if not _SOURCE.search(source):
        return []
    source_parts, target_parts = _sentences(source), _sentences(target)
    aligned = len(source_parts) == len(target_parts)
    comparisons = zip(source_parts, target_parts) if aligned else [(source, target)]
    warnings = []
    for index, (left, right) in enumerate(comparisons, 1):
        markers = list(dict.fromkeys(match[0] for match in _SOURCE.finditer(left)))
        if markers and not any(pattern.search(right) for pattern in patterns):
            scope = f'sentence {index}' if aligned else 'whole string (sentence counts differ)'
            warnings.append(
                f'negation/limitation: possible drop in {scope}: English '
                f'{", ".join(repr(marker) for marker in markers)}; no recognised {lang} cue; '
                'review meaning manually'
            )
    return warnings
