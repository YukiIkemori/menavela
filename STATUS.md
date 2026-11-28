# MenaVela status

Updated 2026-11-28. Steps follow chapter 9 of the build guide ("menavela 構築説明書（AsiaVela方式）").
[Yuki] / [dots] marks work that needs an account; dots receives requests through the relay, by way of the
project's dots thread.

## Decided

- Countries: UAE, Oman, Jordan, Egypt, Morocco, Turkey (`uae`, `oman`, `jordan`, `egypt`, `morocco`, `turkey`).
- Languages: the same 15 as AsiaVela (en de fr it es sv nl da no fi pl pt cs hu ro).
- Domain: menavela.com (registered by Yuki). Separate repository: YukiIkemori/menavela.
- Region pages: `/<lang>/middle-east/`. Brand: MenaVela.
- No country articles yet: the system comes first (Yuki, 2026-11-28).

## A. Preparation

- [x] Copy the generator, tools, skills, rules, runbooks and workflows from AsiaVela; rename to MenaVela.
- [x] Country lists, region names, ISO codes, map bounds and route-map land (`site/geo/land.json`) for the six countries.
- [x] Every account ID moved to `site/partners.json` (affiliate IDs filled with AsiaVela's on 2026-11-29, see B).
- [x] Data files emptied (calendar rows, entry table rows, official sources, ministry pages, affiliate items, redirects, image licences).
- [x] Front page, theme hubs, calendar and entry-table copy rewritten for the region in 15 languages. These
      strings were translated by the same agent that wrote the English. Independent language check done 2026-11-28
      (every rewritten string, 77 per language, by fresh native-level workers; 58 fixes, mostly legal wording in
      terms/privacy, the affiliate disclosure and the entry-table description).
- [x] New logo mark and icons (M).
- [x] CI: draft PRs skipped, `changes` job skips docs-only PRs, `--changed` on PRs, translation-check cache,
      60-minute deploy limit, schedules offset from AsiaVela's. Deploy and domain jobs stay idle until the
      repository variables below exist.
- [ ] [Yuki] Ruleset on `main` (dots drafted it; saving needs Yuki's passkey): PR required, 0 approvals, required check `check`, no force push or deletion,
      "up to date" not required.

## B. Accounts and hosting

- [x] Firebase project and Hosting site `menavela-5d675` on Blaze (dots, 2026-11-28).
- [x] [dots] Workload Identity (limited to the two deploy workflows on `main`) and the four repository variables
      (dots, 2026-11-28). Monitoring SA `menavela-monitor@menavela-5d675.iam.gserviceaccount.com`: no key, no
      project role, GA4 viewer, Search Console restricted viewer. Was: Workload Identity and repository variables: Workload Identity pool for GitHub Actions
      (`YukiIkemori/menavela`); then repository variables `FIREBASE_PROJECT_ID`, `FIREBASE_SITE_ID`
      (also put in `site/firebase.json` `hosting.site`), `GCP_WIF_PROVIDER`, `GCP_SERVICE_ACCOUNT`.
- [ ] [dots/Yuki] Connect menavela.com and www. DNS done (dots, 2026-11-28: Firebase DNS, apex A 199.36.158.100,
      www CNAME menavela-5d675.web.app); HTTPS certificate still pending. Original step: (www → bare domain). The `menavela-domain` workflow registers the
      domain on Hosting and prints the DNS records Firebase wants; the DNS thread sets them.
- [ ] Keep the site-wide noindex until launch (in `site/firebase.json`; the deploy enforces it while no country is public).
- [x] GA4 property 566099608, measurement ID in `site/partners.json` (dots, 2026-11-28).
- [ ] [Yuki] decide consent: one banner for GA4 and Clarity, or no Clarity (AsiaVela's
      separate Clarity button collected almost nothing).
- [x] Affiliate IDs in `site/partners.json`: AsiaVela's IDs reused for Stay22, Viator, GetYourGuide, Klook and
      12Go (Yuki, 2026-11-29). The per-link campaign (language, country, article) tells MenaVela sales apart.
- [ ] Terms, privacy, contact and editorial policy: copied from AsiaVela (same operator); confirm the public
      contact address and that FormSubmit accepts menavela.com before launch.

## C. First guides (not started, on hold)

- [ ] Per country: `country.json`, `registry.json`, official-sources and entry-table rows, ministry pages in
      `site/readers.json`, country photo (CC 4.0 / CC0 / PD), `make_og.py`.
- [ ] Place-name table per language for main cities, airports and currencies (AED, OMR, JOD, EGP, MAD, TRY are
      in `tools/translation_currency.json`; check the aliases against the first guides).
- [ ] Strong types first: entry and visa, where to stay, Ramadan and festivals, money and safety.

## D. Launch day / E. After launch

Search Console: domain + 15 language prefixes verified (dots, 2026-11-28). Otherwise as in the build guide:
per-path noindex, Search Console (domain + 15 language prefixes), sitemaps, Bing and
IndexNow, llms.txt / robots.txt check; then the watch-only thread with daily, weekly and monthly tasks,
30-50 new URLs a week.

## Known gaps from the copy

- 31 unit tests that exercised AsiaVela's real guides (Japan, Thailand, Vietnam...) were removed because
  those guides are not in this repository. Rebuild them on MenaVela guides once they exist; the list is in
  `docs/backlog.md`.
- `tools/edition_lint.py`, the skills and `docs/english-edition-rules.md` still use AsiaVela guides as examples.
