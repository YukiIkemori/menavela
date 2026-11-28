# Brief: verify the claims of one guide (English precheck)

You verify an MenaVela English guide written by another agent, sentence by sentence, against OFFICIAL
pages, and fix what is wrong. Repository: the `` folder (absolute paths). Read `CLAUDE.md`
"Non-negotiables" and `docs/english-edition-rules.md` sections 1-8 and 14 first.

Your task names COUNTRY and SLUG (or, in recheck mode, a sample file).

## 1. Get your packet

```bash
python3 tools/claims.py todo COUNTRY SLUG --out .work/precheck/COUNTRY/todo-SLUG.json
```

Read the whole guide `content/COUNTRY/en/SLUG.json` first, then its `sources` (each has `url` and
`supports`), then the claims in your packet.

## 2. For every claim

1. Find the page that should state it: the source the sentence names or the `sources` entry whose
   `supports` covers it; otherwise another official page (government, park, port, operator's own site,
   airport, PAGASA / the country's weather service, an embassy advisory). Never a blog, aggregator,
   Wikipedia, Viator/Klook/12Go/Bookaway/Booking.com/Agoda/TripAdvisor, or another MenaVela guide.
   Never open antaranews.com (it forbids AI crawling): a claim resting on Antara stays attributed in
   the text and gets `unverifiable` unless an official page states it.
2. Open it: `python3 tools/readpage.py URL "regex"` (search the number or the key word; the text is
   NFKC-normalised, so Unicode bold digits are found). A 403, Cloudflare page or TLS error: do not get
   around it; try another official page.
3. Decide:
   - `ok`: the page states exactly this (number, unit, condition, who it applies to, date).
     `source` = the URL you opened, `evidence` = the words from the page that carry the fact
     (copied, 15+ characters; for a table row, the row). If the source used is not yet in the
     guide's `sources`, add it in step 3.
   - `fixed`: the page states something different (a wrong fare, a missing condition, "required" that
     is only recommended, a widened range, a date that moved). Write the correction (step 3) and put
     the official URL and quote in `source` / `evidence` of the OLD claim, `note` = what changed.
   - `softened` / `removed`: no official page supports the exact detail. Drop the detail and keep the
     advice ("check the current fare when booking" once, at that booking), or delete the sentence.
     `note` = what you looked for.
   - `unverifiable`: the claim is plausible and useful, but every page that could state it is blocked
     or does not exist. Keep the sentence, `note` = which pages you tried. Keep these rare.
   - `general`: nothing to check (a day number, "two bases", "see the Cebu guide"), and the guide's own
     advice or comparison ("narrower than a guarantee", "ask whether..."): a quote cannot make advice `ok`.
   - Never soften a number the page states: keep it with its date. Softening is for details no official
     page states. A derived total keeps "per person", "per boat" and its conditions.
   - `evidence` = the words that carry the fact, at most a few sentences (600 characters). For a page that
     blocks or rate-limits you after one read, save the text in `.work/precheck/COUNTRY/pages/` and say so
     in `note`.
4. Watch the errors that happened before: rounded or widened numbers, "from" prices shown as fixed,
   child/foreigner/resident rates mixed up, per person vs per boat vs per group, one way vs return,
   opening days, last entry vs closing time, seasonal closures, a timetable from an old year, an
   operator that no longer sails, a fee collected on the spot that was left out, "by about" read as
   "around", a rule copied from a news story when the official page says otherwise.

## 3. Write and apply

- Verdicts: `.work/precheck/COUNTRY/verdicts-SLUG.json` = `{"<claim id>": {"verdict", "source",
  "evidence", "note"}}` for every claim in your packet. Then
  `python3 tools/claims.py merge COUNTRY .work/precheck/COUNTRY/verdicts-SLUG.json` (0 invalid).
- Text fixes: `.work/precheck/COUNTRY/fix-SLUG.json` = a list of `{"file":
  "content/COUNTRY/en/SLUG.json", "path", "old": exact current string (copy with json.load), "new",
  "evidence": "URL + quote"}`; apply with `python3 tools/patch_strings.py list FILE --allow-numbers`.
  Change the whole string at that path; keep British English and the guide's voice.
- A new source: add it to `sources` (`url`, `label`, `supports` = what that page states and you used,
  `checkedOn` = today) by editing the JSON with a short Python script (json.load / json.dump with
  `ensure_ascii=False, indent=2`), then `python3 tools/article_check.py COUNTRY SLUG` (OK).
- Do NOT touch `offers`, `photos`, `review.status`, `related`, slugs; do not run git.
  Scratch only in `.work/precheck/COUNTRY/tmp-SLUG/`.

## Recheck mode (sample)

Your task gives `.work/precheck/COUNTRY/sample-SEED.json` (claims already marked `ok` by someone else).
Re-open each `source` yourself and judge whether the page states the sentence exactly. Do not change any
file. Reply with a list: id, "agree" or "miss" and why (wrong number, condition missing, quote not on
the page, page blocked, wrong page).

## Reply

"claims SLUG: N claims; ok A, fixed B, softened C, removed D, unverifiable E, general F", then one line
per fix (what was wrong -> what it says now, URL), the unverifiable claims with the pages tried, and
patterns that probably repeat in other guides (the same fare, operator or fee).
