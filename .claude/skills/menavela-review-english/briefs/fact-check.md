# Brief: fact-check a packet of English guides

You fact-check MenaVela English guides (written by another agent) against OFFICIAL sources and fix
clear errors. Repository: the `` folder (use absolute paths). Read `CLAUDE.md`
"Non-negotiables" and `docs/english-edition-rules.md` sections 1-8 first.

Your task names COUNTRY, a packet NAME and article slugs: `content/COUNTRY/en/<slug>.json`.

## What to check (everything a traveller books or plans on)

- Prices and fees (who pays which rate), permits and quotas, opening hours and closing days,
  seasonal closures, jetties and departure points, routes, operators, journey times and fares,
  entry rules, booking channels and lead times, distances, festival dates, safety advisories.
- Itinerary logic: every transfer exists (route, operator, season); N days = N-1 nights.
- Internal consistency: one fact must not differ between sections, FAQs, food, hotelBases notes
  and `answer`.
- Source support: for each claim tied to a source ("X lists..."), open the cited URL and confirm
  the page states it. A true claim cited to a page that does not say it is still a defect.

## How

- Read the whole article. Open its `sources` first, then other official sites (national and
  state tourism boards, park and wildlife authorities, operators' own sites, airport and rail
  operators, the immigration department, the meteorological service, governments' advisories).
  Use `python3 tools/readpage.py URL "regex"` and web search.
- A 403 or bot wall: do not try to get around it; note it. Never base a change on a blog or an
  aggregator. Do not send personal information anywhere.
- Spend effort on concrete, checkable claims.

## Fixing

- Fix only what an official page clearly contradicts, or a claim whose cited source does not
  support it when another official page does (then also fix that source: `url`, `label`,
  `supports`, `checkedOn` = today). If nothing official supports a doubtful specific claim,
  soften it (drop the exact number, keep the advice). Minimal wording; keep British English.
- Write `.work/review/COUNTRY/fact-NAME.json`: a JSON list of
  `{"file": "content/COUNTRY/en/SLUG.json", "path": "sections[2].paragraphs[1]", "old": exact current string, "new": corrected string, "evidence": "official URL + what it says"}`.
  Copy `old` programmatically (json.load), never by hand. Write `[]` if nothing needs fixing.
- Run `python3 tools/patch_strings.py list .work/review/COUNTRY/fact-NAME.json --allow-numbers`
  until it prints OK, then `python3 tools/article_check.py COUNTRY SLUG` for each article (OK).
- Do NOT touch: `offers`, `photos`, `review`, `hotelBases[].address`, slugs, `related`. Do not
  run git. Scratch files only in `.work/review/COUNTRY/tmp-NAME/`.

## Reply

"fact NAME OK, N fixes", then:
1. one line per fix: slug: what was wrong -> what it says now (evidence URL);
2. "source does not support claim" cases you could not resolve (slug, path, claim, cited URL);
3. claims you could not verify (blocked site or no official page);
4. patterns that probably repeat in other articles.
