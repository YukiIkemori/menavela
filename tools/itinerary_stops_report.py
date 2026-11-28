"""Read-only itinerary stop metadata report; no site build or network requests.

  python3 tools/itinerary_stops_report.py [--json PATH]

Exits 1 when a published itinerary lacks map/stops metadata, a new English stops
list names an unpublished/non-destination target, or a map indexGuide flag is invalid.
Existing map-label refs to unpublished/non-destination guides are reported separately.
Every published English destination prints its shown index itineraries and displayed
related itinerary cards, including empty lists; JSON provides the same destinations rows.
"""
import argparse
import json
from pathlib import Path

from itinerary_stops import itinerary_stop_errors, itinerary_stop_targets

ROOT = Path(__file__).resolve().parents[1]


def read_json(path):
    return json.loads(path.read_text())


def destination_rows(published, itineraries, policy):
    """English destination views with the same availability/order/caps as generate.py.

    Related cards filter unavailable guides before taking six. itinerary_links instead
    suppresses the raw first six related refs, filters public/own-country itineraries,
    then takes four. Keep this distinction visible, including any resulting overlap.
    """
    index = {}
    for row in itineraries:
        for target in row['indexTargets']:
            index.setdefault(target, []).append(row['itinerary'])
    rows = []
    for key, article in sorted(published.items()):
        if article.get('kind', 'destination') not in ('destination', 'destinations'):
            continue
        country = key.split('/')[0]
        normalize = lambda ref: ref if '/' in ref else f'{country}/{ref}'
        related = article.get('related', [])
        available_cards = [normalize(ref) for ref in related if normalize(ref) in published][:6]
        suppressed = {normalize(ref) for ref in related[:6]}
        candidates = sorted(index.get(key, []), key=lambda ref: (ref.split('/')[0] != country, ref))
        shown = [ref for ref in candidates if ref in published and ref not in suppressed
                 and (ref.split('/')[0] == country or policy.get(ref.split('/')[0]) == 'public')][:4]
        rows.append({'destination': key, 'shownIndexItineraries': shown,
                     'displayedRelatedItineraries': [ref for ref in available_cards
                                                    if published[ref].get('kind') == 'itineraries']})
    return rows


def collect(root=ROOT):
    policy = read_json(root / 'site' / 'country-policy.json')['countries']
    published, maps = {}, {}
    for country, state in sorted(policy.items()):
        folder = root / 'content' / country
        if state == 'retired' or not (folder / 'registry.json').exists():
            continue
        for row in read_json(folder / 'registry.json'):
            path = folder / 'en' / f'{row["slug"]}.json'
            if path.exists():
                article = read_json(path)
                if article.get('review', {}).get('status') == 'published':
                    published[f'{country}/{article["slug"]}'] = article
        maps.update({f'{country}/{path.stem}': read_json(path)
                     for path in sorted((folder / 'routemaps').glob('*.json'))})
    errors, rows, legacy_refs = [], [], []
    pair_count = 0
    for key, article in sorted(published.items()):
        if article.get('kind') != 'itineraries':
            continue
        country = key.split('/')[0]
        route = maps.get(key)
        messages = itinerary_stop_errors(country, article, route, published)
        errors.extend(f'{key}: {message}' for message in messages)
        if messages:
            continue
        targets = list(dict.fromkeys(t if '/' in t else f'{country}/{t}'
                                     for t in itinerary_stop_targets(article, route)))
        excluded = [p['guide'] if '/' in p['guide'] else f'{country}/{p["guide"]}'
                    for p in (route or {}).get('stops', []) + (route or {}).get('via', [])
                    if p.get('guide') and p.get('indexGuide') is False]
        rows.append({'itinerary': key, 'source': 'map' if route is not None else 'stops',
                     'indexTargets': targets, 'excludedMapGuideRefs': excluded})
        for target in targets:
            guide = published.get(target)
            if guide and guide.get('kind', 'destination') in ('destination', 'destinations'):
                pair_count += 1
            elif route is not None:
                legacy_refs.append({'itinerary': key, 'guide': target,
                                    'reason': 'unpublished map label' if guide is None else 'non-destination map label'})
    return {'publishedItineraries': sum(a.get('kind') == 'itineraries' for a in published.values()),
            'mappedItineraries': sum(key in maps for key, a in published.items() if a.get('kind') == 'itineraries'),
            'explicitStopItineraries': sum(row['source'] == 'stops' for row in rows),
            'indexedPublishedDestinationPairs': pair_count, 'errors': errors,
            'mapLabelBaseline': legacy_refs, 'itineraries': rows,
            'destinations': destination_rows(published, rows, policy)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--json', type=Path, help='write the report as JSON')
    args = parser.parse_args()
    report = collect()
    if args.json:
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    for error in report['errors']:
        print(f'ERROR {error}')
    for row in report['destinations']:
        shown = ', '.join(row['shownIndexItineraries']) or 'none'
        related = ', '.join(row['displayedRelatedItineraries']) or 'none'
        print(f'{row["destination"]} | index: {shown} | related: {related}')
    print(f'{report["publishedItineraries"]} published itineraries; '
          f'{report["mappedItineraries"]} mapped; {report["explicitStopItineraries"]} explicit stop lists; '
          f'{report["indexedPublishedDestinationPairs"]} published destination pairs; '
          f'{len(report["errors"])} errors; {len(report["mapLabelBaseline"])} retained map-label baselines.')
    return bool(report['errors'])


if __name__ == '__main__':
    raise SystemExit(main())
