"""Fetch a page and print readable text (optionally only lines matching a regex). Research helper."""
import html, re, subprocess, sys, unicodedata
url = sys.argv[1]; pat = re.compile(sys.argv[2], re.I) if len(sys.argv) > 2 else None
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36'
raw = subprocess.run(['curl', '-sSL', '--compressed', '-m', '40', '-A', UA, url], capture_output=True).stdout.decode('utf-8', 'replace')
raw = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', raw)
raw = re.sub(r'(?i)<br\s*/?>|</(p|div|li|h[1-6]|tr|section|article)>', '\n', raw)
txt = html.unescape(re.sub(r'<[^>]+>', ' ', raw))
txt = unicodedata.normalize('NFKC', txt)  # Unicode bold digits in operator posts (𝟖𝟎𝟎 -> 800)
lines = [re.sub(r'[ \t\xa0]+', ' ', l).strip() for l in txt.splitlines()]
lines = [l for l in lines if l]  # keep short table cells such as "$3"
out = [l for l in lines if pat.search(l)] if pat else lines
print('\n'.join(out)[:int(sys.argv[3]) if len(sys.argv) > 3 else 6000])
