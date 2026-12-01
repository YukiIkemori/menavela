---
name: menavela-write-english
description: Write or rebuild a country's English edition of MenaVela (content/<country>/en/*.json) - plan the guides, research official sources, write the article JSON, approve photos, set hotel/food boxes, draft the old-URL map and hand over for independent review. Use when asked to write English guides for a new or retired country (e.g. Singapore, the Philippines) or to add a batch of new English guides to a country (e.g. Tohoku guides for Japan).
---

# Write a country's English edition

> **Stay22 only (Yuki, 1 December 2026).** Viator, GetYourGuide, Klook and 12Go were removed from the site, its
> tools and its policy pages. Skip every step below about Viator offers, GetYourGuide or Klook searches, Klook
> tickets or eSIMs and 12Go routes; write no `offers` or `searchQuery`, and never point the body at a tour "below".
> `validate.py` rejects them. The only booking boxes are the generated Stay22 ones.

You are the writer. Another agent reviews your work afterwards (skill `menavela-review-english`),
so record honestly what you could and could not verify. Do not translate and do not publish.

## 0. Read first (in this order)

1. `CLAUDE.md` - layout, recipe, **Non-negotiables** (they apply to every agent, not only Claude).
2. `docs/english-edition-rules.md` - every rule there comes from a real mistake. Sections 1-12 and
   the finish gate are mandatory.
3. `docs/editions/<country>.md` if it exists (edition log: stage, branch, open items).
4. Models of a reviewed edition: `docs/malaysia-plan.md`, `docs/malaysia-writing-brief.md`,
   `docs/malaysia/article-assignments.md`, and one article of each kind:
   `content/malaysia/en/penang.json` (destination), `first-trip-malaysia.json` (planning),
   `sabah-10-days.json` (itinerary).

## 1. Set up

- Work on a branch `<country>-english` from `main`; never push to `main`.
- New country: add it to `site/country-policy.json` as `hidden`.
  Retired country (`retired` in the policy): set it to `hidden`, then remove it from
  `archive/retired-countries/<date>/manifest.json` `countries`, drop its URLs from
  `retired-urls.json`, update `pageCount` and the bytes/sha256 of `retired-urls.json` in the
  manifest, and add a `reinstated.<country>` entry like the Malaysia one (see
  `git show 73c65e587 -- archive`). A zero-base rebuild also deletes the old
  `content/<country>/` articles and overlays (they stay in the archive and in git history);
  never use the retired text as research.
- `python3 tools/validate.py --origin https://menavela.com` must pass after this step.

## 2. Plan

Write `docs/<country>-plan.md` (article list with kind, region, slug, booking decision each guide
answers; regions; gateways) and `docs/<country>-writing-brief.md` adapted from the Malaysia ones
(official sources for this country, its entry rules, advisories). Create
`content/<country>/registry.json` and `content/<country>/country.json`. Agree the plan with Yuki
before writing many articles if it changes the scope.

## 3. Write each article

Follow the recipe in `CLAUDE.md` and the writing brief. Per article:

- Research official pages with `python3 tools/readpage.py URL "regex"`; record each source with a
  `supports` line that lists only what that page states, and `checkedOn`.
- Blocked page (403, Cloudflare, TLS): do not claim you read it; do not get around the block. Use
  another official page or drop the claim, and note it in `review.notes`.
- Itineraries: N days = N-1 nights everywhere (title, duration, base, answer, bullets, hotel notes,
  FAQs).
- Itineraries: add the route map `content/<country>/routemaps/<slug>.json` and check it visually
  (`docs/english-edition-rules.md` §7).
- `hotelBases` = areas the article discusses; `staySection` / `foodSection` point at the section
  the box should follow.
- Practical guides (`kind: planning`: first trip, entry, transport, best time, money, SIM, health,
  safety) carry no hotel box and no food box; only a stay guide keeps hotels and only a food guide keeps
  food (rules section 9). `edition_lint` reports a box in any other practical guide.
- Viator offers: real products found through search, matching the place; `fit` says plainly when a
  tour starts elsewhere. Never list a Viator page as a fact source.
- Photos: `MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search <country> <slug> "q1" "q2"`,
  look at every contact sheet, `approve` 4 or more (first = bright, natural hero), then open each
  converted `site/assets/photos/<country>/<id>-800.webp`.
- Voice (rules section 14): each caution once, at the booking it changes; facts first; a gap is
  one plain sentence; no research narrative, no private contacts; 4–5 distinct local dishes;
  business pages only for facts about that business; a dated model budget from published prices;
  journey times as ranges from timetables or operators (or distance and what it means for the day);
  no section title that repeats a box heading; no "checked on DATE" in the sentence (section `asOf` instead; rules section 5, 2 November 2026); the budget
  follows the trip you recommend; two key prices in the answer box; operators' pages (not hotels)
  for journey times; one wording for a route several guides share; food is what the place eats.
  Before writing each guide, write its must-cover list (the places, experiences and transport a reader
  expects from the topic) and cover it. Before you hand over, have a worker that did not edit the guide score
  it blind with `menavela-review-english/briefs/editor.md` (the guide and the rubric only; no fix list,
  no earlier scores). Fix the guide until it reaches 8.5: self-scores ran 1-2 points high on Taiwan, and
  the reviewer's editing pass is capped at two rounds, so what you leave weak stays weak.
- Budget prices are local (rules, "All-in budgets"): price each item (room, meals, car, ticket) from a
  local, dated source: the operator, venue or official page, or a booking-site page for a real hotel
  in that town, with the date you read it. If there is none, give a range from local listings with
  the date. If that fails too, leave the item out of the total and say plainly that it is extra and
  why. Never use another town's price, not even "as a comparison" or "adjusted for location".
- Set `review.status: "drafted"` and list in `review.notes`: pages you could not open, claims
  resting on search snippets, gaps. Do **not** set `factCheckedOn` (the reviewer does).

## 4. Old URLs (retired or rebuilt countries)

Write `content/<country>/old-url-map.json`: every old slug -> the new guide on the same topic, or
`""` for the country page. Never map into an area under a travel advisory.
`python3 tools/redirects.py <country>` lists archived old URLs that are still unmapped.
Do not add the firebase rules yet (the publisher does, skill `menavela-publish`).

## 5. Finish gate (all must pass)

```bash
for s in $(ls content/<country>/en | sed 's/.json//'); do python3 tools/article_check.py <country> $s; done
python3 tools/edition_lint.py <country>            # 0 errors; each warning fixed or explained in review.notes
python3 tools/edition_lint.py <country> --urls     # explain 403/000 in review.notes
python3 site/generate.py --origin https://menavela.com && python3 tools/validate.py --origin https://menavela.com
```

Then reread each article with the four questions at the end of `docs/english-edition-rules.md`.

## 6. Hand over

- Commit (clear message, no model names), push the branch. Do not open translations. The next
  stage is the precheck by another agent (skill `menavela-precheck-english`), then Claude's review.
- Update `docs/editions/<country>.md` (format in `docs/editions/README.md`): stage
  `english-drafted`, branch, head commit, article count, open items, blocked domains.
- Reply to Yuki with: branch + commit, article list, finish-gate output summary, and the open
  items, so the reviewer can start from the edition log alone.

## Effort

Writing is the most expensive stage to get wrong. Use a high reasoning effort; parallel workers
are fine for research, but one agent should own each article end to end.

`high` is enough. The Siquijor trial at `xhigh` (October 2026) was no better than `high`: it bought
more caution, not better writing. Spend the extra effort on a reread against section 14 instead.
