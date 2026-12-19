# MenaVela — working rules

> **Closed.** The site closed on 2026-12-12 (content moved to AsiaVela) and its pages were removed on 2026-12-20 (Yuki):
> only `site/closed/` is deployed (a "closed" page at `/`, 404 for every other URL, noindex, no sitemaps, no redirects).
> The generator, tools and content below are kept for reference only and are no longer built or deployed.

MenaVela (planned https://menavela.com) is a static travel site for the Middle East and North Africa in
15 languages, monetised through Stay22 affiliate links only (Yuki, 2026-12-01: Viator, GetYourGuide, Klook and 12Go were
removed from every page, tool and policy; do not add another partner unless Yuki asks).
It is built the same way as its sister site AsiaVela (asiavela.com, in `YukiIkemori/mononippon` under
`asiavela/`): the generator, tools, skills and rules were copied from there on 2026-11-28.
Claude maintains it for Yuki Ikemori.

The build guide is the Claude Doc "menavela 構築説明書（AsiaVela方式）" (Japanese). `STATUS.md` says what is
done and what comes next, including the launch checklist.

**AsiaVela is reference only.** Read its code, rules and history in `YukiIkemori/mononippon`
(`asiavela/CLAUDE.md`, `asiavela/docs/english-edition-rules.md`), but never write there. Examples in the
rules and skills (Japan, Thailand, Bohol, Bangkok) are AsiaVela guides; MenaVela's own reviewed guides replace
them as models once they exist.

## Countries and paths

- Countries (Yuki, 2026-11-29): `uae`, `oman`, `jordan`, `egypt`, `morocco`, `turkey`,
  `saudi-arabia`, `qatar`, `bahrain`. Their order is
  `SLUGS` in `site/generate.py` (card colours follow it); their state (`hidden` / `public`) is
  `site/country-policy.json`. Slugs never change after a country is public.
- Region-wide guides (AsiaVela's `/asia/`): `content/middle-east/`, served at `/<lang>/middle-east/<slug>/`
  with a hub at `/<lang>/middle-east/`; month guides are `where-to-go-in-the-middle-east-<month>`
  (`country-policy.json` `regionPages`).
- No country articles are written yet (Yuki, 2026-11-28: build the system first).

## Skills and handover (shared with Codex through `AGENTS.md`)

Country editions are produced in stages, each by a skill in `.claude/skills/`:
`menavela-write-english` -> `menavela-precheck-english` -> `menavela-review-english` ->
`menavela-translate` -> `menavela-precheck-translation` -> `menavela-review-translation` ->
`menavela-publish`. All agents read the same skills and the same edition log `docs/editions/<country>.md`,
which every stage updates at handover. The agent that checks a stage never produced it.
The basic English workflow (one writes, the other accepts, fixes and merges) is `docs/english-workflow.md`.

## Layout

- `site/generate.py` — the generator. Output goes to `site/dist/` (not committed; wiped on every build).
- `site/partners.json` — every account ID (affiliates, GA4, Clarity). The affiliate IDs are AsiaVela's, reused
  (Yuki, 2026-11-29), except Klook's, which is MenaVela's own site AID; GA4 and Clarity are MenaVela's own. Empty = not set yet; never put placeholders there. `validate.py` fails a build with a public country while an ID is empty.
- `site/content.json` (front page), `site/ui.json` (article UI), `site/themes.json`, `site/calendar.json`,
  `site/entry-table.json`, `site/terms.json`, `site/privacy.json`, `site/contact.json` — 15-language copy.
- `site/firebase.json` — headers and redirects. It carries a site-wide `X-Robots-Tag: noindex` until launch;
  the hosting workflow refuses to deploy a public country while it is there (switch to per-path at launch).
- `site/geo/land.json` — route-map land outlines for Morocco to Oman, built by `tools/route_geo.py` from
  Natural Earth 1:10m (public domain).
- `content/<country>/` — `country.json`, `registry.json`, `en/<slug>.json` (English mother drafts),
  `<lang>/<slug>.json` (translation overlays), `photos.json`, `routemaps/`, `areamaps/`.
- `tools/` — validation, translation, photos, maps and maintenance tools (table in `AGENTS.md`).

## Non-negotiables

- No invented prices, timetables, opening hours, entry rules, visits, reviews or ratings. Facts that change
  carry a `checkedOn` date on their official source and the section's `asOf` note, not a "checked on" phrase.
- Photos: ≥4 real, location-correct, commercially licensed photos per article, none reused; 1200 px WebP q75.
- Affiliate links get `rel="sponsored noopener"` and a disclosure in every language. No Stay22 page script
  (`letmeallez.js`). Practical guides (entry, money, safety) carry no food or hotel boxes of their own.
- Status levels stay separate: drafted → fact-checked → photos approved → offers verified → translated →
  translation reviewed → published. Never bulk-flip a flag. Only completed pages are indexable.
- Publishing pace (Yuki, 2026-11-29): publish every reviewed edition at once, in all 15 languages, as AsiaVela
  did. This replaces the earlier 30-50 URLs a week rule. Each page still goes live only when its own reviews
  are done.
- Merge only through pull requests; never push to `main`. Yuki does not need to approve merges: merge when
  CI is green and publish. Ask only when something is unclear.
- Show a proposal before changing settings (environments, permissions, external services). Account work
  (GA4, Search Console, Bing, Clarity, Firebase, DNS) goes to dots through the relay, by way of the project's
  dots thread; never ask Yuki to paste keys into chat.

## Environment notes (cloud sessions)

- Build and check: `cd site && python3 generate.py --origin https://menavela.com && python3 ../tools/validate.py --origin https://menavela.com`
  (without `--origin` validate.py reports many false errors). Unit tests: `python3 -m unittest discover -s tools -p 'test_*.py'`.
- Wikimedia Commons needs a descriptive User-Agent.
  Never get around a 403 or a bot wall.
- No machine-translation service. Translate in bulk by stable IDs (`tools/translation_batch.py`), then
  `translation_numbers.py` and `translation_check.py` for every language.
- Firebase deploys only through GitHub Actions on `main` (Workload Identity); this environment has no Firebase key.
- GitHub Actions minutes are billed. Open PRs as **drafts** while working (drafts are not checked), run the
  build and validate locally, push the fixes together, then mark the PR ready: that starts the one CI run.
  PRs that only touch `docs/`, `.claude/` or `*.md` are not built. A job that fails in 1-2 seconds with no
  log means the billing limit: do not re-run, tell Yuki.
- Scratch work goes in `.work/` (git-ignored). Commit only summaries: at most 30 new files and 2 MB per stage.
