"""External link check: every http(s) URL in the content and site data, fetched once.

  python3 tools/linkcheck.py [--out DIR] [--today YYYY-MM-DD] [--photos] [--limit N] [--host HOST]

Reads content/**/*.json and site/*.json (never edits anything), collects every URL (article sources, Viator offers,
contributor links, site copy), fetches each one with HEAD, falling back to GET, and sorts the results:

  broken     404/410 (some firewalls answer 404 to any script: open the page in a browser before replacing it),
             an unknown host, or a Viator product whose page no longer carries its product code
             (Viator sends a removed product to the destination or search page)
  moved      the URL had a path but now lands on the site's home page (often a removed page)
  blocked    401/403/406/429/451/999: the site refused a script; open it in a browser before acting
  error      5xx, timeout, TLS or connection failure: often temporary, act only when it repeats
  script     2xx, but the host builds its pages with JavaScript (SCRIPT_HOSTS), so the answer is an empty shell and
             says nothing about the content: open the page in a browser and read the fact (the Vietnam Railways
             timetable site answers 200 with "Đã có lỗi xảy ra" to any script)
  ok         2xx after redirects

Photo provenance links (Wikimedia Commons, Flickr) are skipped unless --photos is given: they are licence records,
not reader links. Stay22 links are built by site/generate.py and checked by tools/validate.py, so only the Stay22
endpoint itself is tried once.

Writes <out>/links-<today>.json (every URL with status and where it is used) and returns the result to
tools/maintenance.py, which writes the readable report. When an earlier links-*.json is in <out>, a broken URL that
was already broken then is marked "repeat", the signal to fix it now.
"""
import argparse
import http.client
import json
import re
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
URL = re.compile(r'https?://[^\s<>"\'\]]+')
PHOTO_HOSTS = ('commons.wikimedia.org', 'upload.wikimedia.org', 'thumb.wikimedia.org', 'www.flickr.com', 'flickr.com',
               'live.staticflickr.com')
STAY22_PROBE = 'https://www.stay22.com/allez/booking?address=Dubai,%20United%20Arab%20Emirates'
UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36 '
      'MenaVela-linkcheck (+https://menavela.com/en/contact/)')
BLOCKED = {401, 403, 406, 429, 451, 999}
PER_HOST = 4          # polite: at most this many requests to one host at a time
# Hosts that answer 200 with an empty JavaScript shell (2026-11-02 review: giotaugiave.dsvn.vn counted as ok while
# its timetable could not be read). Their pages are listed under "Check by hand", never as ok.
SCRIPT_HOSTS = {'giotaugiave.dsvn.vn', 'dsvn.vn'}
VIATOR_CODE = re.compile(r'/(d\d+-[0-9A-Za-z]+)$')


def collect(photos=False):
    """{url: {'kind': 'offer'|'source'|'photo'|'other', 'used': [file:path, ...]}}."""
    found = {}

    def walk(node, where, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, where, f'{path}.{k}' if path else k)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, where, f'{path}[{i}]')
        elif isinstance(node, str):
            for u in URL.findall(node):
                u = u.rstrip('.,;:')
                # Keep parentheses that belong to the URL (".../ID(E)1004.pdf"); drop a closing one from prose.
                while u.endswith(')') and u.count(')') > u.count('('):
                    u = u[:-1].rstrip('.,;:')
                host = urlparse(u).netloc.lower()
                if host.endswith('stay22.com'):
                    continue
                kind = ('photo' if host in PHOTO_HOSTS or where.endswith('photos.json') or '.photos[' in f'.{path}'
                        else 'offer' if host.endswith('viator.com')
                        else 'source' if path.startswith('sources[') else 'other')
                if kind == 'photo' and not photos:
                    continue
                e = found.setdefault(u, {'kind': kind, 'used': []})
                if len(e['used']) < 20:
                    e['used'].append(f'{where}:{path}')

    files = [f for f in sorted((ROOT / 'content').glob('**/*.json')) if '/geo/' not in str(f)]
    files += sorted((ROOT / 'site').glob('*.json'))
    for f in files:
        try:
            data = json.loads(f.read_text())
        except (ValueError, UnicodeDecodeError):
            continue
        # Translation overlays repeat the English source URLs; list the English use first and skip the rest.
        rel = str(f.relative_to(ROOT))
        lang = f.parent.name
        if f.parent.parent.parent.name == 'content' and lang != 'en' and len(lang) == 2:
            walk(data, '#overlay', '')
            continue
        walk(data, rel, '')
    for e in found.values():
        e['used'] = [u for u in e['used'] if not u.startswith('#overlay')] or ['translation overlay']
    return found


class Limiter:
    def __init__(self):
        self.locks = defaultdict(lambda: threading.BoundedSemaphore(PER_HOST))
        self.guard = threading.Lock()

    def __call__(self, host):
        with self.guard:
            return self.locks[host]


CTX = ssl.create_default_context()
# Python 3.13 rejects some government certificates that browsers accept ("Missing Subject Key Identifier");
# keep verification on, drop only the strict X.509 profile.
CTX.verify_flags &= ~getattr(ssl, 'VERIFY_X509_STRICT', 0)


def fetch(url, method):
    req = urllib.request.Request(url, method=method, headers={
        'User-Agent': UA, 'Accept': 'text/html,application/xhtml+xml,*/*;q=0.8', 'Accept-Language': 'en'})
    with urllib.request.urlopen(req, timeout=20, context=CTX) as r:
        if method == 'GET':
            r.read(65536)
        return r.status, r.geturl()


def check(url, limiter):
    host = urlparse(url).netloc.lower()
    with limiter(host):
        last = None
        for attempt in range(2):
            for method in ('HEAD', 'GET'):
                try:
                    status, final = fetch(url, method)
                    return classify(url, status, final)
                except urllib.error.HTTPError as e:
                    last = ('http', e.code, e.headers.get('Location') or url)
                    if method == 'HEAD':
                        continue        # many servers answer HEAD with 403/404/405 but serve GET
                    if e.code in (404, 410) or e.code in BLOCKED:
                        return classify(url, e.code, url)
                except urllib.error.URLError as e:
                    reason = e.reason
                    if isinstance(reason, socket.gaierror):
                        return {'status': 'broken', 'code': None, 'final': None, 'detail': 'unknown host'}
                    last = ('error', None, str(reason)[:120])
                    break               # a connection failure repeats with GET; retry once after a pause
                except (TimeoutError, socket.timeout):
                    last = ('error', None, 'timeout')
                    break
                except (ssl.SSLError, ConnectionError, OSError, ValueError, http.client.HTTPException) as e:
                    last = ('error', None, f'{type(e).__name__}: {str(e)[:100]}')
                    break
            time.sleep(3)
        kind, code, detail = last
        if kind == 'http':
            return classify(url, code, url)
        return {'status': 'error', 'code': None, 'final': None, 'detail': detail}


def safe_check(url, limiter):
    """One odd response must not stop the whole scan."""
    try:
        return check(url, limiter)
    except Exception as e:  # noqa: BLE001
        return {'status': 'error', 'code': None, 'final': None, 'detail': f'{type(e).__name__}: {str(e)[:100]}'}


def classify(url, code, final):
    res = {'code': code, 'final': final if final != url else None}
    if code in (404, 410):
        return {**res, 'status': 'broken', 'detail': f'HTTP {code}'}
    if code in BLOCKED:
        return {**res, 'status': 'blocked', 'detail': f'HTTP {code}'}
    if code >= 400:
        return {**res, 'status': 'error', 'detail': f'HTTP {code}'}
    a, b = urlparse(url), urlparse(final)
    if a.netloc.lower().endswith('viator.com'):
        m = VIATOR_CODE.search(a.path)
        if m and m.group(1) not in b.path:
            return {**res, 'status': 'broken', 'detail': 'Viator product page gone (redirected)'}
    if a.path.strip('/') and not b.path.strip('/') and not b.query:
        return {**res, 'status': 'moved', 'detail': 'redirects to the home page'}
    if (b.netloc or a.netloc).lower() in SCRIPT_HOSTS:
        return {**res, 'status': 'script', 'detail': 'JavaScript-built page: content not checked, read it in a browser'}
    return {**res, 'status': 'ok', 'detail': ''}


def previous(out, today):
    older = sorted(p for p in Path(out).glob('links-*.json') if p.stem[6:] < today)
    if not older:
        return None, {}
    data = json.loads(older[-1].read_text())
    return older[-1].stem[6:], {u: r['status'] for u, r in data['urls'].items()}


def run(out, today, photos=False, limit=None, host=None, workers=32):
    urls = collect(photos)
    if host:
        urls = {u: e for u, e in urls.items() if urlparse(u).netloc.lower() == host}
    todo = sorted(urls)[:limit] if limit else sorted(urls)
    limiter = Limiter()
    started = time.time()
    with ThreadPoolExecutor(workers) as pool:
        # Interleave hosts (round robin) so one slow site does not hold every worker.
        by_host = defaultdict(list)
        for u in todo:
            by_host[urlparse(u).netloc.lower()].append(u)
        order = [u for i in range(max(map(len, by_host.values()), default=0)) for us in by_host.values() if i < len(us)
                 for u in [us[i]]]
        results = dict(zip(order, pool.map(lambda u: safe_check(u, limiter), order)))
    probe = check(STAY22_PROBE, limiter)
    prev_date, prev = previous(out, today)
    for u, r in results.items():
        r.update(urls[u])
        if r['status'] in ('broken', 'moved'):
            r['repeat'] = prev.get(u) in ('broken', 'moved')
        elif r['status'] == 'error':
            r['repeat'] = prev.get(u) == 'error'
    counts = defaultdict(int)
    for r in results.values():
        counts[r['status']] += 1
    report = {'today': today, 'previous': prev_date, 'seconds': round(time.time() - started),
              'photosChecked': photos, 'stay22': probe, 'counts': dict(counts), 'urls': results}
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / f'links-{today}.json').write_text(json.dumps(report, ensure_ascii=False, indent=1) + '\n')
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(ROOT / '.work' / 'maintenance'))
    ap.add_argument('--today', default=date.today().isoformat())
    ap.add_argument('--photos', action='store_true', help='also check Commons/Flickr photo provenance pages')
    ap.add_argument('--limit', type=int, help='check only the first N URLs (testing)')
    ap.add_argument('--host', help='check only URLs on this host')
    a = ap.parse_args()
    r = run(a.out, a.today, a.photos, a.limit, a.host)
    print(f'{len(r["urls"])} URLs in {r["seconds"]} s: ' + ', '.join(f'{k} {v}' for k, v in sorted(r['counts'].items()))
          + f'; Stay22 endpoint {r["stay22"]["status"]} -> {a.out}/links-{a.today}.json')


if __name__ == '__main__':
    sys.exit(main())
