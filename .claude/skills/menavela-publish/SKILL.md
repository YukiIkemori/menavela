---
name: menavela-publish
description: Take a reviewed MenaVela country edition live - 301 redirects for old URLs, translation statuses to published, country policy from hidden to public, build, validate, PR and merge to main, then verify the live site. Use when Yuki asks to publish, launch or make public a country (or newly added guides) after the English and translation reviews.
---

# Publish an edition

Publishing is outward-facing: do it only when Yuki has asked for it, and only after the reviews
(`docs/editions/<country>.md` stage `translation-reviewed`, or `english-reviewed` for an
English-only launch that Yuki approved).

## 1. Preconditions

- Every English article: `review.status: "published"`, `factCheckedOn` set, registry status
  `published`. Open items in the edition log are resolved or accepted by Yuki.
- `python3 tools/translation_check.py <country>` reports no errors; overlays are `reviewed`.

## 2. Redirects for old URLs (rebuilt or retired countries)

```bash
python3 tools/redirects.py <country>            # check: targets exist, nothing hides a live page, nothing unmapped
python3 tools/redirects.py <country> --write    # writes this country's rules into site/firebase.json
```

Firebase applies redirects before static files, so a rule that matches a live page would hide
it: the tool refuses that. Map an old slug to a guide only when it covers the same topic, else to
the country page (`""`); never into an area under a travel advisory.

## 3. Switch on

Pace (CLAUDE.md): 30-50 new indexable URLs (guides x languages) a week, and the next batch only
after half of the last one is indexed in Search Console. A country's English guides are usually
the first batch; its languages follow a few at a time. Overlays not yet `published` stay noindex
and out of hreflang and the sitemaps, so mark only this batch's languages:

```bash
for l in <this batch's languages>; do
  python3 tools/translation_check.py --mark published <country> $l $(ls content/<country>/$l | grep -v country.json | sed 's/.json//')
done
```

Set the country to `public` in `site/country-policy.json`, and make `homeHero` a public country
(the build refuses a hidden one).

**First launch only** (no country public yet): remove the site-wide `X-Robots-Tag: noindex` rule
(the last `"source": "**"` block) from `site/firebase.json`, and keep the one on
`build-report.json`. From then on each page's `<meta name="robots">` decides: hidden countries,
fallback pages and unpublished overlays stay `noindex,follow`. The hosting workflow refuses to
deploy a public country while the site-wide rule is there, and refuses to deploy without it while
no country is public.

Then:

```bash
python3 tools/make_thumbs.py
python3 site/generate.py --origin https://menavela.com
python3 tools/validate.py --origin https://menavela.com      # 0 errors
```

Check one destination page at desktop width and 390 px mobile (hotel box, food box, Viator box,
photos, credits).

## 4. Merge and deploy

Commit ("MenaVela <Country>: publish ..."), push the branch, open a PR into `main`, merge it when
its checks pass (Yuki's standing choice: the agent merges). Never push to `main` directly.
`.github/workflows/menavela-hosting.yml` deploys on every push to `main`; there are no Firebase
credentials outside GitHub Actions.

## 5. Verify live (after the deploy finishes)

- `https://menavela.com/en/<country>/` and one guide in two other languages: 200, no `noindex`.
- An old slug in two languages: 301 to the mapped target.
- `https://menavela.com/sitemap.xml` lists the country; `robots.txt` names the sitemap; `llms.txt`
  lists the country's planning guides.
- First launch: ask dots (through the project's dots thread) to submit `sitemap.xml` in Search
  Console and to add the site to Bing Webmaster Tools. IndexNow runs in the hosting workflow.

Update `docs/editions/<country>.md` (stage `public`, merged PR, live checks, remaining open
items) and `STATUS.md`, and report to Yuki in Japanese.
