---
name: menavela-precheck-english
description: Check and fix a country's drafted English MenaVela guides before the independent review - mechanical gate, a claims ledger in which every checkable sentence is verified against an official page with a quote, booking-critical checks, a reader-voice rewrite, a consistency sweep and a self-measured sample. Use when you (any agent that did not write the guides) are asked to verify, check or fix the English written by Codex or another writer.
---

# Precheck a drafted English edition (before the independent review)

> **Stay22 only (Yuki, 1 December 2026).** Viator, GetYourGuide, Klook and 12Go were removed from the site, its
> tools and its policy pages. Skip every step below about Viator offers, GetYourGuide or Klook searches, Klook
> tickets or eSIMs and 12Go routes; write no `offers` or `searchQuery`, and never point the body at a tour "below".
> `validate.py` rejects them. The only booking boxes are the generated Stay22 ones.

Pipeline: writer (Codex) -> **precheck (you)** -> the independent review -> translation -> translation precheck ->
the translation review -> publish. You are the first independent reader. Your job is to hand the reviewer
an edition with no error you could have found: every checkable sentence checked against an official
page, every booking step complete, the voice fixed. The reviewer then samples your work; if the sample finds
more than a few misses, the edition comes back to you. You must not be the agent that wrote the guides.

What "done" means here is measurable: `claims.py check` passes, `edition_lint` shows 0 errors and no
voice warnings on these guides, and your own re-check of a random 40 claims finds at most 1 miss.

## 0. Read first, every time

1. `CLAUDE.md` (Non-negotiables) and `AGENTS.md`.
2. `docs/english-edition-rules.md`: sections 1-12 (facts, numbers, names, itineraries, booking
   completeness by guide type, boxes, photos, writing for translation) and **section 14 (reader voice)**.
3. The country's plan and writing brief (e.g. `docs/philippines-rebuild-2026-10.md`); its overrides,
   advisory text and guide table win over the house rules.
4. `docs/editions/<country>.md`: branch, head commit, open items, blocked domains.
5. Each article's `review.notes` (the writer's own list of gaps and blocked pages).
6. A reviewed model of the same kind, to calibrate depth and voice: AsiaVela's reviewed Bohol (`git show origin/philippines-rebuild:asiavela/content/philippines/en/bohol.json` in the reference repository YukiIkemori/mononippon; read only),
   AsiaVela's `asiavela/content/japan/en/beppu.json`, `asiavela/content/indonesia/en/nusa-penida.json` (same repository; MenaVela guides replace these models once reviewed).

## 1. Branch

Work on `<country>-precheck`, created from the writer's head. When the writer pushes more guides, merge
the writer's branch into yours (`git merge origin/<writer-branch>`; never rebase, never force-push).
Check only guides the writer has committed as finished. Commit and push after every guide or packet, so
the work survives an interruption. Never push to `main`.

## 2. Mechanical gate (fix everything first)

```bash
for s in <slugs>; do python3 tools/article_check.py <country> $s; done   # each prints OK
python3 tools/edition_lint.py <country>          # 0 errors; voice warnings are fixed in step 5, not explained
python3 tools/edition_lint.py <country> --urls   # a source that does not answer 2xx: replace it or note it
```

## 3. Claims ledger (the main work)

```bash
python3 tools/claims.py extract <country> <slugs>    # docs/precheck/<country>/english-claims.json
python3 tools/claims.py todo <country> <slug>        # what is still open for one guide
```

Every sentence of reader copy with a number, price, time, date, day, month or rule word becomes a claim
(about 100-140 per guide). Give each guide to one worker with `briefs/claims.md`. The worker opens the
cited page for each claim, sets a verdict, and copies the words from the page that carry the fact into
`evidence`. A wrong claim is marked `fixed` and the sentence is rewritten; a claim with no official
support is softened (exact detail dropped, advice kept) or removed. After the fixes:

```bash
python3 tools/claims.py extract <country> <slug>     # rewritten sentences come back as new claims: verify them
python3 tools/claims.py check <country>              # must exit 0
```

Rules for verdicts:
- `ok` only when the page itself states it (not a search snippet, not a blog, not another guide).
  `evidence` is a quote from that page, copied from `readpage.py` output, never paraphrased.
- `unverifiable` is for a true gap (blocked page, no official page). Keep these under 15% per guide;
  above that, find official pages or cut claims. Each needs a `note` saying what was tried.
- `general` only for sentences with nothing checkable (a day number, a cross-reference).
- A number that a page gives with a date ("on 2 February 2026 the post listed...") keeps its date in the text.

What the first review of a precheck found (Philippines, 7 guides, 13 October 2026; 3 of 40 sampled claims
wrong, the precheck went back). Do not repeat these:
- **A fix must not hide a published number.** "Priced by the resort for your booking" replaced a rates page
  that states PHP 4,000 return per boat; the FAQ "How much is the boat?" then had no answer. Softening is
  only for a detail no official page states. When the page states it, keep the number with its date.
- **Rewrites must not drop published facts**: a timetable's frequency (14 sailings a day), a dated festival
  example, an office address, the local dishes and where to eat them. Cebu lost all of these and its food
  box ended with souvenirs.
- **Evidence is the words that carry the fact**, at most a few sentences (`claims.py check` refuses an `ok`
  with more than 600 characters of evidence). Not a whole page, not the start of a JSON file, not the
  wrong block.
- **A blocked or rate-limited page** (403, bot wall, 429) that you did read once: say in `note` how and when
  you read it and save the text under `.work/precheck/<country>/pages/`; otherwise the verdict cannot be
  checked and counts as a miss.
- **Interpretation is not `ok`.** The guide's own comparison or advice ("narrower than a guarantee", "ask
  whether...") is `general`; only what the page states is `ok`.
- **A derived total keeps who it applies to** (PHP 2,300 + PHP 500 is per person, subject to minimum
  numbers; never next to a per-boat price without saying so).
- **No research narrative in rewrites either**: "not established here", "remains unverified", "not verified
  here", "intentionally a sequence rather than a timetable" (`edition_lint` now warns). Give the fact, or one
  plain sentence about the gap.
- **The `general` verdict was overused (47% of all claims in the 21 guides).** A sentence with a number,
  fee, time or rule is never `general`. The reviewer audits a random 30 of them.
- **Do not add hedges while fixing.** Softening a claim must not leave "confirm", "ask", "if the property
  confirms" or a repeated "checked on" behind; the editorial read (October 2026) scored the prechecked
  guides 5-6.5/10 mostly for hedging. Your job is the facts; the reviewer finishes the voice, so leave the
  sentence plain and correct rather than cautious.
- **One caution once**: the dive-to-flight interval appeared five times in one guide, the allergen caution in
  every food item. Keep each in the one place where it changes a booking.

## 4. Booking-critical pass

Per guide, with the checklist in `docs/english-edition-rules.md` section 8 and the plan's own rules:
- **Answer box**: nights, where to sleep, what to book first, in the first sentences.
- **Every crossing or transfer**: operator, port or terminal, every fee (fare, terminal, environmental,
  permit), how to book, and that weather cancels sailings; consistent with every other guide that
  mentions the same route (e.g. Cebu-Bohol in both `cebu` and `bohol`).
- **Deadlines and conditions** exact: "by about 09:00" means at the latest; keep only / at least /
  unless / until further notice / per person / per day.
- **Itineraries**: N days = N-1 nights everywhere (title, duration, answer, bullets, FAQs, hotel notes);
  every day's transfer exists in that season.
- **Advisories**: the plan's text, once; no reader, hotel base, offer or transfer inside an advised-against
  area; no advisory stretched to a place it does not name.
- **Entry, permits, closures**: the current official rule with its date; nothing "required" that is only
  recommended, and the reverse.

## 5. Reader voice (rules section 14)

Give each guide to a worker with `briefs/voice.md`. It rewrites, without adding unsourced facts:
each caution said once at the booking it changes; facts first; a gap in one plain sentence; no research
narrative; sights described; 4-5 distinct local dishes; business pages only for that business; no
private contacts. Then `claims.py extract` + verify the new sentences, and `edition_lint` shows no voice
warning on the guide. Keep body length inside the plan's range.

## 6. Consistency sweep (across the edition)

With `briefs/sweep.md`: one fact, one value, everywhere. List every operator, fare, fee, ferry time,
opening hour, distance and place spelling that appears in more than one guide and make them agree (the
correct value from its official page). Check `related` slugs, `hotelBases` against the text,
`staySection` / `foodSection`, and that photos' captions say what the image shows (open each
`site/assets/photos/<country>/<id>-800.webp`; the hero is bright and natural).

## 7. Sentences that will be hard to translate

The same ambiguous English sentence was misread in all 14 languages in Indonesia (a booking order,
"which your inn can arrange, because...", a double negation). Rewrite such sentences now: one idea per
sentence, the reason next to what it explains, no negation inside a negation, no "it" with two possible
antecedents. List the ones you rewrote and any you had to keep in the edition log (step 9): the
translation precheck checks them in every language.

## 7c. Editorial gate, if your brief has one (G3)
- Write a must-cover list for each guide first, and check the guide against it.
- Score blind: the worker sees only the guide and `briefs/editor.md`. The pass mark on your own scoring is
  8.5.
- Score once, fix the list, check the list. Two fix rounds at most per guide; then log what is left and
  move on. Thailand's 7-day guide ran six rounds without passing.
- Work on the guides nobody has reviewed before revisiting the ones that failed.

## 8. Measure yourself before handing over

```bash
python3 tools/claims.py sample <country> 40 <new seed>   # .work/precheck/<country>/sample-SEED.json
python3 tools/claims.py verify <country> 40 <seed>       # re-opens the pages and looks for each quote
```

Give the sample to a fresh worker that did not verify those guides (`briefs/claims.md`, "recheck" mode):
it re-opens each page and judges each `ok` again. At most 1 of 40 may be wrong; otherwise the guides
with misses go through step 3 again and a new sample is drawn. Every CHECK line from `verify` is
opened by hand (script-rendered pages and PDFs often need it); a quote that is not on the page is a miss.

## 9. Hand over to the reviewer

- Each article: one `review.notes` line "Prechecked by <agent> on DATE: N claims (ok X, fixed Y,
  softened Z, removed W, unverifiable U); voice rewritten; open: ...". Keep `review.status: drafted`;
  never set `factCheckedOn`, `photosApprovedOn`, `offersCheckedOn` or `published`.
- `docs/editions/<country>.md`: stage `english-prechecked`, and a section "English precheck": branch and head commit, guides
  checked, claim counts by verdict, fixes by kind (wrong fact, missing fee, condition, voice, consistency),
  the sample result with its seed, the hard-to-translate sentences, blocked domains and every open
  question for the reviewer or Yuki.
- Commit (`MenaVela <Country>: precheck <slugs>`) and push. Reply with the same summary.

## Never

Invent a fact, fare, time or rule; get around a 403, Cloudflare page or bot wall; fetch antaranews.com;
cite Wikipedia, Wikivoyage, blogs, Viator, Klook, 12Go, Bookaway, Booking.com, Agoda or TripAdvisor as a
fact source; use a machine-translation service; copy personal mobiles or e-mail addresses; put research
notes in reader copy.

## Effort

High for every worker; one worker owns one guide's claims end to end. The booking-critical guides
(entry, transport, the main islands and boats, permits and climbs, itineraries) get a second worker for
step 4. Parallel workers are fine: `patch_strings.py` refuses a fix if the text changed meanwhile.
