"""Shared theme matching and the trip-cost guides' structured comparison figures.

costSummary.eurRate is units of its currency per EUR, not EUR per unit. The
mid-range total is for one person on the ground; international flights stay out.
"""
from datetime import date
from decimal import Decimal, ROUND_HALF_UP
import math
import re
from urllib.parse import urlparse


def theme_match(t, a):
    m = t['match']
    return ((not m.get('slugs') or a['slug'] in m['slugs']) and (not m.get('prefix') or a['slug'].startswith(m['prefix'])) and (not m.get('suffix') or a['slug'].endswith(m['suffix']))
            and (not m.get('kind') or a.get('kind', 'destination') in ((m['kind'], m['kind'] + 's') if m['kind'] == 'destination' else (m['kind'],)))
            and (not m.get('profile') or a.get('stayProfile') in m['profile']))


def rate_url(url):
    try:
        source = urlparse(url) if isinstance(url, str) else None
    except ValueError:
        return False
    return bool(source and source.scheme == 'https' and source.netloc)


def cost_summary_errors(a):
    c, errors = a.get('costSummary'), []
    if not isinstance(c, dict):
        return ['missing costSummary']
    days = c.get('days')
    if type(days) is not int or days <= 0:
        errors.append('costSummary.days must be a positive integer')
    duration = a.get('duration')
    duration = re.match(r'^(\d+)\s*(?:-\s*)?days?\b', duration, re.I) if isinstance(duration, str) else None
    if not duration or days != int(duration[1]):
        errors.append('costSummary.days differs from duration')
    months = c.get('months')
    if not isinstance(months, list) or any(not isinstance(m, list) or len(m) != 2 or any(type(n) is not int or not 1 <= n <= 12 for n in m) or m[0] > m[1] for m in months):
        errors.append('costSummary.months needs month ranges from 1 to 12')
    if not isinstance(c.get('currency'), str) or not re.fullmatch(r'[A-Z]{3}', c['currency']):
        errors.append('costSummary.currency needs an ISO currency code')
    for key in ('midPerPerson', 'eurRate'):
        value = c.get(key)
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            errors.append(f'costSummary.{key} must be positive and finite')
    if c.get('currency') == 'EUR' and c.get('eurRate') != 1:
        errors.append('costSummary.eurRate must be 1 for EUR')
    sources = c.get('rateSource')
    sources = sources if isinstance(sources, list) else [sources]
    if not sources or any(not rate_url(url) for url in sources):
        errors.append('costSummary.rateSource needs official source URLs')
    errors += mid_figure_errors(a)
    checked = c.get('rateCheckedOn', '')
    try:
        if date.fromisoformat(checked).isoformat() != checked:
            raise ValueError()
    except (TypeError, ValueError):
        errors.append('costSummary.rateCheckedOn needs YYYY-MM-DD')
    return errors


def mid_figure_forms(value):
    """Ways the short answer may print the mid-range figure: 270,000 or 12.6 million."""
    forms = {f'{value:,}', f'{value:,.2f}'.rstrip('0').rstrip('.')}
    if value >= 1_000_000:
        for places in (0, 1, 2):
            m = f'{value / 1_000_000:.{places}f}'
            if float(m) * 1_000_000 == value:
                forms.add(f'{m} million')
    return forms


def mid_figure_errors(a):
    """costSummary.midPerPerson feeds the budget table and the other-language currency line, so it must be the
    figure the short answer gives (an external review on 2026-11-06 found 269,000 in data vs 270,000 in the text)."""
    c, answer = a.get('costSummary'), a.get('answer')
    value = c.get('midPerPerson') if isinstance(c, dict) else None
    if not isinstance(answer, str) or type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
        return []
    text = answer.replace('**', '')
    if any(re.search(r'(?<![\d.,])' + re.escape(form) + r'(?![\d,]|\.\d)', text) for form in mid_figure_forms(value)):
        return []
    return [f'costSummary.midPerPerson {value:,} is not the mid-range figure in the short answer']


def cost_row(country, a):
    errors = cost_summary_errors(a)
    if errors:
        raise ValueError(f'{country}/{a["slug"]}: ' + '; '.join(errors))
    c = a['costSummary']
    euros = Decimal(str(c['midPerPerson'])) / Decimal(str(c['eurRate'])) / c['days']
    return {'country': country, 'guide': a['slug'], 'days': c['days'], 'months': c['months'],
            'eurDay': int((euros / 5).quantize(Decimal('1'), rounding=ROUND_HALF_UP) * 5)}
