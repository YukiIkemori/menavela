"""Wikimedia Commons photo workflow for MenaVela.

  search  <country> <slug> <query> [<query> ...]   candidates + contact sheet for visual review
  approve <country> <slug> <spec> [<spec> ...]     download, convert and record approved photos
          spec = "<candidate#>|<place|food>|<alt text>|<caption>"
  show    <country> <slug>                         print the article's ledger entries

Candidates live in the scratch directory (not committed). Approval writes
site/assets/photos/<country>/<id>.webp (≤1200 px wide) + <id>-800.webp and the ledger
content/<country>/photos.json, and appends the id to the article's "photos" list.
Approval refuses duplicates across articles (same Commons file, same SHA-1, or a
perceptual hash within distance 8 of an existing photo).
"""
import fcntl, hashlib, html, io, json, os, re, subprocess, sys, time, urllib.parse
from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
SCRATCH = Path(os.environ.get('MENAVELA_SCRATCH', '/tmp/menavela-photo-candidates'))
UA = 'MenaVelaEditorial/1.1 (https://menavela.com/; https://github.com/YukiIkemori/menavela)'
API = 'https://commons.wikimedia.org/w/api.php'
OK_LICENSE = re.compile(r'^(CC BY(-SA)? [0-9.]+( [A-Za-z-]+)?|CC0|CC0 1\.0|Public domain|PDM|Public Domain Mark 1\.0|CC BY-SA 3\.0 IGO|CC BY 3\.0 IGO)$', re.I)
BLOCK_TITLE = re.compile(r'\b(map|logo|flag|seal|emblem|locator|plan|diagram|portrait|selfie|svg|coat of arms)\b', re.I)


_last = [0.0]


def get(url, binary=False, tries=8):
    """Fetch with curl (Wikimedia throttles Python's urllib client), pacing requests and honouring Retry-After."""
    for attempt in range(tries):
        wait = 1.5 - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        r = subprocess.run(['curl', '-sS', '-A', UA, '-H', 'Accept: */*', '--max-time', '90', '-D', '-', '-o', '/dev/stdout', url], capture_output=True)
        head, _, body = r.stdout.partition(b'\r\n\r\n')
        while body.startswith(b'HTTP/'):
            head, _, body = body.partition(b'\r\n\r\n')
        status = re.findall(rb'HTTP/[0-9.]+ (\d+)', head)
        code = int(status[-1]) if status else 0
        if r.returncode == 0 and code == 200:
            return body if binary else json.loads(body)
        retry = re.search(rb'(?i)retry-after: *(\d+)', head)
        if attempt < tries - 1 and (r.returncode != 0 or code in (0, 429, 500, 502, 503, 504)):
            time.sleep((int(retry.group(1)) if retry else 10) + 2); continue
        raise RuntimeError(f'GET {code} {url}: {r.stderr.decode()[:200]}')


def plain(s):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', s or ''))).strip()


def first_href(s):
    m = re.search(r'href="([^"]+)"', s or '')
    if not m:
        return None
    href = html.unescape(m.group(1))
    return 'https:' + href if href.startswith('//') else ('https://commons.wikimedia.org' + href if href.startswith('/') else href)


def dhash(im):
    a = list(im.convert('L').resize((9, 8)).tobytes())
    return sum((a[y * 9 + x] > a[y * 9 + x + 1]) << (y * 8 + x) for y in range(8) for x in range(8))


def ledger_path(country):
    return ROOT / 'content' / country / 'photos.json'


def load_ledger(country):
    p = ledger_path(country)
    return json.loads(p.read_text()) if p.exists() else {}


def search(country, slug, queries):
    out = SCRATCH / country / slug
    out.mkdir(parents=True, exist_ok=True)
    ledger = load_ledger(country)
    used = {v['sourceTitle'] for v in ledger.values()}
    seen, rows = set(), []
    per_query = int(os.environ.get('PER_QUERY', '12'))
    for q in queries:
        taken = 0
        args = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': f'{q} filetype:bitmap', 'gsrnamespace': 6,
                'gsrlimit': 40, 'prop': 'imageinfo', 'iiprop': 'url|extmetadata|size|sha1|mime', 'iiurlwidth': 330}
        data = get(API + '?' + urllib.parse.urlencode(args))
        pages = sorted(data.get('query', {}).get('pages', {}).values(), key=lambda p: p.get('index', 999))
        for p in pages:
            t = p['title']
            if t in seen:
                continue
            seen.add(t)
            info = (p.get('imageinfo') or [{}])[0]; meta = info.get('extmetadata', {})
            lic = plain(meta.get('LicenseShortName', {}).get('value', ''))
            w, h = info.get('width', 0), info.get('height', 0)
            reason = None
            if t in used: reason = 'used elsewhere'
            elif info.get('mime') not in ('image/jpeg', 'image/png', 'image/webp', 'image/tiff'): reason = 'type'
            elif BLOCK_TITLE.search(t): reason = 'title'
            elif not OK_LICENSE.match(lic) or re.search(r'\bN[CD]\b', lic): reason = f'licence {lic}'
            elif w < 1600 or h < 900: reason = f'size {w}x{h}'
            elif not 1.2 <= w / h <= 2.2: reason = 'aspect'
            if reason or taken >= per_query:
                continue
            taken += 1
            rows.append({'n': len(rows) + 1, 'title': t, 'thumb': info.get('thumburl'), 'source': info.get('descriptionurl'), 'width': w, 'height': h,
                         'license': lic, 'licenseUrl': meta.get('LicenseUrl', {}).get('value', ''), 'author': plain(meta.get('Artist', {}).get('value', '')),
                         'authorUrl': first_href(meta.get('Artist', {}).get('value', '')), 'description': plain(meta.get('ImageDescription', {}).get('value', ''))[:300],
                         'date': plain(meta.get('DateTimeOriginal', {}).get('value', ''))[:20], 'sha1': info.get('sha1'), 'query': q,
                         'restrictions': plain(meta.get('Restrictions', {}).get('value', ''))})
        time.sleep(0.5)
    rows = rows[:64]
    thumbs = []
    for r in rows:
        try:
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(get(r['thumb'], True)))).convert('RGB')
            im.thumbnail((330, 330)); thumbs.append(im); time.sleep(0.15)
        except Exception as err:
            thumbs.append(None); r['error'] = str(err)
    (out / 'candidates.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    cols, cw, ch = 4, 340, 262
    for sheet_no in range(0, len(rows), 16):
        chunk = list(zip(rows, thumbs))[sheet_no:sheet_no + 16]
        sheet = Image.new('RGB', (cols * cw, ((len(chunk) + cols - 1) // cols) * ch), 'white'); draw = ImageDraw.Draw(sheet)
        for k, (r, im) in enumerate(chunk):
            x, y = (k % cols) * cw, (k // cols) * ch
            if im:
                sheet.paste(im, (x + 5, y + 5))
            draw.rectangle([x + 5, y + 5, x + 40, y + 28], fill='black'); draw.text((x + 10, y + 9), str(r['n']), fill='yellow')
            draw.text((x + 5, y + 230), re.sub(r'^File:', '', r['title'])[:52], fill='black')
            draw.text((x + 5, y + 244), f"{r['width']}x{r['height']} {r['license']}"[:52], fill='gray')
        sheet.save(out / f'sheet-{sheet_no // 16 + 1}.jpg', quality=82)
    for r in rows:
        print(f"{r['n']:>2} {r['width']}x{r['height']} {r['license']:<14} {r['title'][5:80]} | {r['description'][:90]}")
    print(f'{len(rows)} candidates → {out}')


def approve(country, slug, specs):
    # Parallel editors share one ledger per country: hold an exclusive lock for the whole
    # read-check-write cycle so duplicate checks and ledger writes never interleave.
    lock = ROOT / '.locks' / f'photos-{country}.lock'
    lock.parent.mkdir(exist_ok=True)
    with open(lock, 'w') as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        _approve(country, slug, specs)


def _approve(country, slug, specs):
    out = SCRATCH / country / slug
    rows = {r['n']: r for r in json.loads((out / 'candidates.json').read_text())}
    ledger = load_ledger(country)
    art_path = ROOT / 'content' / country / 'en' / f'{slug}.json'
    article = json.loads(art_path.read_text())
    article.setdefault('photos', [])
    dest = ROOT / 'site' / 'assets' / 'photos' / country
    dest.mkdir(parents=True, exist_ok=True)
    hashes = {k: int(v['dhash'], 16) for k, v in ledger.items()}
    for spec in specs:
        n, category, alt, caption = spec.split('|', 3)
        r = rows[int(n)]
        if any(v['sourceTitle'] == r['title'] or v.get('sourceSha1') == r['sha1'] for v in ledger.values()):
            sys.exit(f'Duplicate source: {r["title"]}')
        # Wikimedia only serves standard thumbnail widths quickly; smaller originals are fetched as-is.
        # Only standard thumbnail widths (…, 960, 1280, 1920) are served without throttling; originals often 429.
        info = get(API + '?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'titles': r['title'], 'prop': 'imageinfo', 'iiprop': 'url', 'iiurlwidth': 1920 if r['width'] > 1920 else 1280}))
        url = list(info['query']['pages'].values())[0]['imageinfo'][0]['thumburl']
        raw = get(url, True)
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(raw))).convert('RGB')
        ph = dhash(im)
        close = [k for k, v in hashes.items() if (ph ^ v).bit_count() < 8]
        if close:
            sys.exit(f'Near-duplicate of {close} for {r["title"]}')
        pid = f'{slug}-{len([p for p in article["photos"]]) + 1}'
        while pid in ledger:
            pid = pid.rsplit('-', 1)[0] + '-' + str(int(pid.rsplit('-', 1)[1]) + 1)
        big = im.copy(); big.thumbnail((1200, 1600), Image.LANCZOS); big.save(dest / f'{pid}.webp', 'WEBP', quality=75, method=6)  # at most 1200 px wide (2026-11-11)
        small = im.copy(); small.thumbnail((800, 800), Image.LANCZOS); small.save(dest / f'{pid}-800.webp', 'WEBP', quality=78, method=6)
        ledger[pid] = {'id': pid, 'article': slug, 'category': category, 'alt': alt, 'caption': caption, 'width': big.width, 'height': big.height,
                       'author': r['author'], 'authorUrl': r.get('authorUrl'), 'license': r['license'], 'licenseUrl': r['licenseUrl'] or 'https://creativecommons.org/publicdomain/mark/1.0/',
                       'source': r['source'], 'sourceTitle': r['title'], 'sourceSha1': r['sha1'], 'downloadUrl': url,
                       'fileSha256': hashlib.sha256((dest / f'{pid}.webp').read_bytes()).hexdigest(), 'dhash': f'{ph:016x}',
                       'changes': 'Resized and converted to WebP; displayed with responsive crops.',
                       'visuallyReviewed': date.today().isoformat(), 'restrictions': r.get('restrictions') or None}
        hashes[pid] = ph
        article['photos'].append(pid)
        ledger_path(country).write_text(json.dumps(dict(sorted(ledger.items())), ensure_ascii=False, indent=1) + '\n')
        fresh = json.loads(art_path.read_text()); fresh['photos'] = article['photos']
        art_path.write_text(json.dumps(fresh, ensure_ascii=False, indent=1) + '\n')
        print(f'approved {pid}: {r["title"]} ({big.width}x{big.height}, {r["license"]})', flush=True)


def show(country, slug):
    for k, v in load_ledger(country).items():
        if v['article'] == slug:
            print(k, v['category'], v['sourceTitle'], v['license'], '|', v['alt'])


if __name__ == '__main__':
    cmd, country, slug, *rest = sys.argv[1:]
    {'search': lambda: search(country, slug, rest), 'approve': lambda: approve(country, slug, rest), 'show': lambda: show(country, slug)}[cmd]()
