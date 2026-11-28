"""Shared helpers: address every translatable string of an article by a stable JSON path.

A path looks like `sections[2].paragraphs[1]`, `faqs[0].a` or `photos.penang-1.caption`.
Used by translation_batch.py, patch_strings.py and translation_qa.py. Import it; it has no CLI.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LANGS = 'de fr it es sv nl da no fi pl pt cs hu ro'.split()
TOP = ('name', 'province', 'title', 'description', 'searchIntent', 'intro', 'answer', 'duration', 'base', 'season',
       'cta', 'stayText')
ITEMS = {
    'food': ('name', 'description', 'whereToLook', 'mealPlan', 'caution'),
    'hotelBases': ('name', 'note'),
    'offers': ('title', 'location', 'fit'),
    'sources': ('label', 'supports'),
}
HOTEL_FIELDS = ('note', 'rate')   # hotelBases[i].hotels[j]: names, addresses and bands stay English
COUNTRY_TOP = ('title', 'description', 'heading', 'intro', 'label')   # label: the Asia-wide hub's link text (content/asia/)
PATH_PART = re.compile(r'([^.[\]]+)|\[(\d+)\]')


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, data, like=None):
    """Write JSON keeping the file's existing indent (1 or 2 spaces)."""
    path = Path(path)
    ind = 1
    if like is not None:
        ind = 1 if like.startswith('{\n "') else 2
    elif path.exists():
        ind = 1 if path.read_text().startswith('{\n "') else 2
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=ind) + '\n')


def parse_path(path):
    return [int(index) if index else name for name, index in PATH_PART.findall(path)]


def get_path(data, path, default=''):
    node = data
    try:
        for part in parse_path(path):
            node = node[part]
        return node
    except (KeyError, IndexError, TypeError):
        return default


def set_path(data, path, value):
    parts = parse_path(path)
    node = data
    for part in parts[:-1]:
        node = node[part]
    node[parts[-1]] = value


def scalar_entries(data, photo_registry=None):
    """(path, text) for every translatable string of an article (English file or overlay)."""
    for key in TOP:
        if isinstance(data.get(key), str) and data[key]:
            yield key, data[key]
    for i, value in enumerate(data.get('keywords', [])):
        yield f'keywords[{i}]', value
    for i, section in enumerate(data.get('sections', [])):
        if section.get('title'):
            yield f'sections[{i}].title', section['title']
        for j, value in enumerate(section.get('paragraphs', [])):
            yield f'sections[{i}].paragraphs[{j}]', value
        for j, value in enumerate(section.get('bullets', [])):
            yield f'sections[{i}].bullets[{j}]', value
    for i, faq in enumerate(data.get('faqs', [])):
        for key in ('q', 'a'):
            if faq.get(key):
                yield f'faqs[{i}].{key}', faq[key]
    for group, fields in ITEMS.items():
        for i, item in enumerate(data.get(group, [])):
            for key in fields:
                if item.get(key):
                    yield f'{group}[{i}].{key}', item[key]
    for i, base in enumerate(data.get('hotelBases', [])):
        for j, hotel in enumerate(base.get('hotels', [])):
            for key in HOTEL_FIELDS:
                if hotel.get(key):
                    yield f'hotelBases[{i}].hotels[{j}].{key}', hotel[key]
    for key in ('name', 'onward'):
        if data.get('airport', {}).get(key):
            yield f'airport.{key}', data['airport'][key]
    for key in ('name', 'note'):
        if data.get('airport', {}).get('alternative', {}).get(key):
            yield f'airport.alternative.{key}', data['airport']['alternative'][key]
    for key in ('text', 'alt'):   # the founder's travel note
        if (data.get('experience') or {}).get(key):
            yield f'experience.{key}', data['experience'][key]
    pick = data.get('pick') or {}   # the "MenaVela pick" box
    if pick.get('title'):
        yield 'pick.title', pick['title']
    for j, value in enumerate(pick.get('paragraphs', [])):
        yield f'pick.paragraphs[{j}]', value
    for j, ph in enumerate(pick.get('photos', [])):
        if ph.get('alt'):
            yield f'pick.photos[{j}].alt', ph['alt']
    photos = data.get('photos', {})
    if isinstance(photos, list):  # English: ids, text lives in photos.json
        photos = {pid: (photo_registry or {}).get(pid, {}) for pid in photos}
    for pid, item in photos.items():
        for key in ('alt', 'caption'):
            if item.get(key):
                yield f'photos.{pid}.{key}', item[key]


def country_entries(data):
    for key in COUNTRY_TOP:
        if data.get(key):
            yield key, data[key]
    for i, region in enumerate(data.get('regions', [])):
        for key in ('name', 'intro'):
            if region.get(key):
                yield f'regions[{i}].{key}', region[key]
    for i, section in enumerate(data.get('sections', [])):
        for key in ('name', 'title', 'description'):
            if section.get(key):
                yield f'sections[{i}].{key}', section[key]


def translated_skeleton(en, old, photo_registry):
    """An overlay with every translatable slot of `en`, keeping translations already in `old`.
    Slots with no translation yet hold the English text until they are filled."""
    out = {}
    for key in TOP:
        if en.get(key):
            out[key] = old.get(key) or en[key]
    out['keywords'] = [get_path(old, f'keywords[{i}]', v) for i, v in enumerate(en.get('keywords', []))]
    out['sections'] = []
    for i, section in enumerate(en.get('sections', [])):
        row = {'title': get_path(old, f'sections[{i}].title', section.get('title', '')),
               'paragraphs': [get_path(old, f'sections[{i}].paragraphs[{j}]', v) for j, v in enumerate(section.get('paragraphs', []))]}
        if section.get('bullets'):
            row['bullets'] = [get_path(old, f'sections[{i}].bullets[{j}]', v) for j, v in enumerate(section['bullets'])]
        out['sections'].append(row)
    out['faqs'] = [{k: get_path(old, f'faqs[{i}].{k}', faq.get(k, '')) for k in ('q', 'a')} for i, faq in enumerate(en.get('faqs', []))]
    for group, fields in ITEMS.items():
        out[group] = [{k: get_path(old, f'{group}[{i}].{k}', item[k]) for k in fields if item.get(k)}
                      for i, item in enumerate(en.get(group, []))]
    for i, base in enumerate(en.get('hotelBases', [])):
        if base.get('hotels'):
            out['hotelBases'][i]['hotels'] = [
                {k: get_path(old, f'hotelBases[{i}].hotels[{j}].{k}', hotel[k]) for k in HOTEL_FIELDS if hotel.get(k)}
                for j, hotel in enumerate(base['hotels'])]
    out['airport'] = {k: get_path(old, f'airport.{k}', en['airport'][k]) for k in ('name', 'onward') if en.get('airport', {}).get(k)}
    if en.get('airport', {}).get('alternative'):
        out['airport']['alternative'] = {
            k: get_path(old, f'airport.alternative.{k}', en['airport']['alternative'][k])
            for k in ('name', 'note') if en['airport']['alternative'].get(k)}
    out['photos'] = {pid: {k: get_path(old, f'photos.{pid}.{k}', photo_registry[pid][k]) for k in ('alt', 'caption')
                           if photo_registry.get(pid, {}).get(k)}
                     for pid in en.get('photos', [])}
    if en.get('pick'):   # the "MenaVela pick" box
        pick = en['pick']
        out['pick'] = {'title': get_path(old, 'pick.title', pick['title']),
                       'paragraphs': [get_path(old, f'pick.paragraphs[{j}]', v) for j, v in enumerate(pick.get('paragraphs', []))],
                       'photos': [{'alt': get_path(old, f'pick.photos[{j}].alt', ph.get('alt', ''))} for j, ph in enumerate(pick.get('photos', []))]}
    if en.get('experience'):   # the founder's travel note: an overlay carries its text and photo alt only
        note = {k: get_path(old, f'experience.{k}', en['experience'][k]) for k in ('text', 'alt') if en['experience'].get(k)}
        if note:
            out['experience'] = note
    return out


def country_skeleton(en, old):
    out = {k: old.get(k) or en[k] for k in COUNTRY_TOP if en.get(k)}
    out['regions'] = []
    for i, region in enumerate(en.get('regions', [])):
        row = {'slug': region.get('slug', '')}
        for k in ('name', 'intro'):
            if region.get(k):
                row[k] = get_path(old, f'regions[{i}].{k}', region[k])
        out['regions'].append(row)
    out['sections'] = []
    for i, section in enumerate(en.get('sections', [])):
        row = {'slug': section.get('slug', '')}
        for k in ('name', 'title', 'description'):
            if section.get(k):
                row[k] = get_path(old, f'sections[{i}].{k}', section[k])
        out['sections'].append(row)
    return out
