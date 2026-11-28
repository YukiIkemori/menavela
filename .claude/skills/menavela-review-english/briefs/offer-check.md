# Brief: check Viator offers (report only)

Do not edit files and do not run git. Your task names COUNTRY.

1. For every `content/COUNTRY/en/*.json`, list its `offers` (id, title, url, location, fit) and
   read the article's `answer` and the section each offer relates to.
2. For each distinct product URL, confirm it is a real, active product whose title and departure
   point match: web-search the product code (e.g. "d4172-11036P53") or its slug words + "viator".
   viator.com returns 403 here; do not try to get around it. Search snippets that tie the code to
   the title count as evidence; otherwise mark "not found".
3. Fit (CLAUDE.md: never present a tour from a neighbouring town as local). Flag:
   - a departure city that differs from the article's place without `fit`/`location` saying so;
   - offers that contradict the article's advice (a private transfer where it recommends the train);
   - details the operator decides on the day presented as fixed (which island, which village);
   - the same product twice in one article; a URL not in the form
     `https://www.viator.com/tours/<City>/<Name>/d<digits>-<code>`.
4. Note any article that cites Viator as the basis for a fact (sources or body text).

Reply with a table: product code -> found / not found (evidence) -> articles -> verdict (keep /
reword fit / remove) with a one-line reason; then the "Viator cited as a fact" findings.
