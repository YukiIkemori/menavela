"""Visited-guide metadata for itinerary navigation; map geometry remains independent.

Mapped itineraries use guide refs from stops/via, except points with indexGuide:false.
Mapless English itineraries require an explicit top-level stops list. These lists may
include an expressly described alternative day plan; ordinary body links never count.
"""
import re

TARGET = re.compile(r'^[a-z0-9-]+(?:/[a-z0-9-]+)?$')


def itinerary_stop_targets(article, route=None):
    """Local slugs or country/slug refs, preserving order; no body-link inference."""
    if route is not None:
        return [p['guide'] for p in route.get('stops', []) + route.get('via', [])
                if p.get('guide') and p.get('indexGuide', True)]
    return article.get('stops', [])


def itinerary_stop_errors(country, article, route, published):
    """Require map-or-stops metadata; new explicit lists only reference published guides.

    Map guide refs also name labels for existing unpublished destinations, e.g.
    Udawalawe. This check deliberately preserves that baseline and its visited status.
    """
    errors = []
    if route is not None:
        if not isinstance(route.get('stops'), list) or not route['stops']:
            errors.append('route map needs a nonempty stops list')
        for field in ('stops', 'via'):
            points = route.get(field, [])
            if not isinstance(points, list):
                errors.append(f'route map {field} must be a list'); continue
            for i, point in enumerate(points):
                if not isinstance(point, dict):
                    errors.append(f'route map {field}[{i}] must be an object'); continue
                if 'indexGuide' in point and not isinstance(point['indexGuide'], bool):
                    errors.append(f'route map {field}[{i}].indexGuide must be boolean')
    elif not article.get('stops'):
        errors.append('published itinerary needs a route map or nonempty stops list')
    if 'stops' not in article:
        return errors
    stops = article['stops']
    if not isinstance(stops, list) or not stops:
        errors.append('stops must be a nonempty list'); return errors
    seen = set()
    for i, target in enumerate(stops):
        if not isinstance(target, str) or not TARGET.fullmatch(target):
            errors.append(f'stops[{i}] must be a guide slug or country/slug'); continue
        key = target if '/' in target else f'{country}/{target}'
        if key in seen:
            errors.append(f'stops[{i}] duplicates {key}')
        seen.add(key)
        if key == f'{country}/{article["slug"]}':
            errors.append(f'stops[{i}] points at the itinerary itself')
        guide = published.get(key)
        if guide is None or guide.get('review', {}).get('status') != 'published':
            errors.append(f'stops[{i}] target {key} is not published')
        elif guide.get('kind', 'destination') not in ('destination', 'destinations'):
            errors.append(f'stops[{i}] target {key} is not a destination guide')
    return errors
