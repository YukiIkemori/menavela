"""Mechanical SEO/AIO audit of the published English articles.

  python3 tools/seo_audit.py                 all countries
  python3 tools/seo_audit.py south-korea     one country

Writes .work/seo-audit.csv (one row per problem) and prints a count per country and check.
It only finds candidates; a person or model decides whether each one needs rewriting.
"""
import collections, csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / 'content'
OUT = ROOT / '.work' / 'seo-audit.csv'

TITLE_MAX = 70          # longer titles are cut in search results
DESC_MIN, DESC_MAX = 70, 165
ANSWER_WORDS = (35, 130)
FIRST_SENTENCE_MAX = 35  # words; the first sentence should answer the question on its own


def words(s):
    return len(re.findall(r"\w[\w'’-]*", s or ''))


def first_sentence(s):
    return re.split(r'(?<=[.!?])\s', (s or '').strip(), maxsplit=1)[0]


def audit(country):
    reg = json.loads((CONTENT / country / 'registry.json').read_text())
    rows = reg if isinstance(reg, list) else reg.get('articles', reg)
    rows = rows if isinstance(rows, list) else list(rows.values())
    published = [r['slug'] for r in rows if r.get('status') == 'published' and (CONTENT / country / 'en' / f'{r["slug"]}.json').exists()]
    arts = {s: json.loads((CONTENT / country / 'en' / f'{s}.json').read_text()) for s in published}
    probs = []
    add = lambda s, check, detail: probs.append((country, s, arts[s].get('kind', 'destination'), check, detail))
    for s, a in arts.items():
        t, d, ans = a.get('title', ''), a.get('description', ''), a.get('answer', '')
        if len(t) > TITLE_MAX: add(s, 'title-long', f'{len(t)} chars: {t}')
        if not DESC_MIN <= len(d) <= DESC_MAX: add(s, 'description-length', f'{len(d)} chars')
        if not ans: add(s, 'answer-missing', '')
        else:
            n = words(ans)
            if not ANSWER_WORDS[0] <= n <= ANSWER_WORDS[1]: add(s, 'answer-length', f'{n} words')
            if words(first_sentence(ans)) > FIRST_SENTENCE_MAX: add(s, 'answer-first-sentence-long', f'{words(first_sentence(ans))} words')
        if not a.get('searchIntent'): add(s, 'searchintent-missing', '')
        if len(a.get('keywords', [])) < 3: add(s, 'keywords-few', str(len(a.get('keywords', []))))
        if len(a.get('faqs', [])) < 4: add(s, 'faqs-few', str(len(a.get('faqs', []))))
        if len(a.get('related', [])) < 3: add(s, 'related-few', str(len(a.get('related', []))))
        if not a.get('offers'): add(s, 'offers-none', '')
    # Several articles in one country chasing the same main keyword compete with each other.
    main = collections.defaultdict(list)
    for s, a in arts.items():
        if a.get('keywords'): main[a['keywords'][0].strip().lower()].append(s)
    for kw, ss in main.items():
        if len(ss) > 1:
            for s in ss: add(s, 'main-keyword-shared', f'"{kw}" also in ' + ', '.join(x for x in ss if x != s))
    titles = collections.defaultdict(list)
    for s, a in arts.items():
        titles[a.get('title', '').split(':')[0].strip().lower()].append(s)
    for head, ss in titles.items():
        if len(ss) > 1:
            for s in ss: add(s, 'title-head-shared', f'"{head}" also in ' + ', '.join(x for x in ss if x != s))
    return len(arts), probs


def main():
    countries = sys.argv[1:] or sorted(p.name for p in CONTENT.iterdir() if (p / 'registry.json').exists())
    allp = []
    for c in countries:
        n, probs = audit(c)
        allp += probs
        per = collections.Counter(p[3] for p in probs)
        print(f'{c}: {n} articles, {len({p[1] for p in probs if p[3] not in ("offers-none", "related-few")})} with SEO/AIO findings  ' + ', '.join(f'{k} {v}' for k, v in sorted(per.items())))
    OUT.parent.mkdir(exist_ok=True)
    with OUT.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['country', 'slug', 'kind', 'check', 'detail'])
        w.writerows(allp)
    print(f'{len(allp)} findings written to {OUT.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
