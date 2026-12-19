#!/usr/bin/env python3
"""Check the closed MenaVela site before it is deployed (site/closed/ + site/firebase.json).

The site closed on 2026-12-12 and its pages were removed on 2026-12-20 (Yuki): only a "closed" page at /, a 404 page
for every other URL, robots.txt (crawling allowed, no sitemap) and the IndexNow key file are served, all noindex.
"""
import json, re, sys
from pathlib import Path

site = Path(__file__).resolve().parent.parent / 'site'
errors = []
hosting = json.loads((site / 'firebase.json').read_text())['hosting']
if hosting.get('public') != 'closed': errors.append('firebase.json: public must be "closed"')
if hosting.get('redirects') or hosting.get('rewrites'): errors.append('firebase.json: no redirects or rewrites (no redirect to AsiaVela)')
if not any(r.get('source') == '**' and any(h['key'].lower() == 'x-robots-tag' and h['value'] == 'noindex' for h in r['headers'])
           for r in hosting['headers']):
    errors.append('firebase.json: the site-wide X-Robots-Tag noindex header is missing')
files = sorted(p.relative_to(site / 'closed').as_posix() for p in (site / 'closed').rglob('*') if p.is_file())
allowed = {'index.html', '404.html', 'robots.txt', 'favicon.ico'}
extra = [f for f in files if f not in allowed and not re.fullmatch(r'[0-9a-f]{32}\.txt', f)]
if extra: errors.append(f'site/closed: unexpected files {extra} (only the closed page, 404, robots.txt, favicon and IndexNow key)')
for name in ('index.html', '404.html'):
    text = (site / 'closed' / name).read_text()
    if '<meta name="robots" content="noindex">' not in text: errors.append(f'{name}: noindex meta missing')
    if re.search(r'<a\s|http-equiv="refresh"|<script', text, re.I): errors.append(f'{name}: no links, scripts or refresh redirects')
robots = (site / 'closed' / 'robots.txt').read_text()
if 'Sitemap' in robots or re.search(r'^Disallow:\s*/\s*$', robots, re.M): errors.append('robots.txt: crawling must stay allowed, with no sitemap')
print('\n'.join(errors) or f'Closed site OK: {", ".join(files)}')
sys.exit(1 if errors else 0)
