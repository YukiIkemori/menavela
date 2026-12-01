---
name: menavela-review-english
description: Independently review a country's drafted English edition of MenaVela before it is translated - mechanical lint, fact-check against official sources, photo check and fixes, then mark the articles reviewed and hand over for translation. Use when another agent (or an earlier session) has delivered English guides for a country and asks for a check, review or fact-check.
---

# Review a drafted English edition

> **Stay22 only (Yuki, 1 December 2026).** Viator, GetYourGuide, Klook and 12Go were removed from the site, its
> tools and its policy pages. Skip every step below about Viator offers, GetYourGuide or Klook searches, Klook
> tickets or eSIMs and 12Go routes; write no `offers` or `searchQuery`, and never point the body at a tour "below".
> `validate.py` rejects them. The only booking boxes are the generated Stay22 ones.

The reviewer must not be the agent that wrote the articles. Fix clear errors yourself; report
judgement calls to Yuki. Never invent a fact to fill a gap: soften or remove the claim instead.

## 0. Read first

`CLAUDE.md` (Non-negotiables), `docs/english-edition-rules.md`, `docs/editions/<country>.md`
(branch, commit, open items, blocked domains), and the writer's `review.notes` in each article.
Work on a review branch from the writer's head commit (e.g. `<country>-english-review`).

## 0b. If the English was prechecked (skill `menavela-precheck-english`)

Read the edition log's "English precheck" section, then measure it instead of redoing it:

```bash
python3 tools/claims.py check <country>                 # must pass; a failing ledger goes back to the prechecker
python3 tools/claims.py verify <country> 60 <seed>      # quotes found on their pages; open every CHECK line
python3 tools/claims.py sample <country> 40 <seed>      # a different seed from the prechecker's
```

Re-check the 40 sampled claims yourself (or with `menavela-precheck-english/briefs/claims.md`, recheck
mode). More than 2 misses of 40, or quotes that are not on their pages, means the claims work is redone
across the edition in step 2 (fix the patterns yourself, see `docs/english-workflow.md`). When it passes, spend the review on what a ledger cannot catch: the booking-critical guides
in full (step 2, deepest effort), the unverifiable claims, judgement (is the plan sensible, is anything
important missing), voice, offers and photos.

## 1. Mechanical pass (fix everything it finds first)

```bash
python3 tools/edition_lint.py <country>
python3 tools/edition_lint.py <country> --urls
for s in $(ls content/<country>/en | sed 's/.json//'); do python3 tools/article_check.py <country> $s; done
```

## 2. Fact check (the main work)

Split the articles into packets of 3-5 and check each with `briefs/fact-check.md`. Every packet
writes a fix list and applies it with `tools/patch_strings.py list ... --allow-numbers`, which
refuses a fix if the text changed meanwhile, so packets can run in parallel.

- Broad pass: every article, reasoning effort high.
- Booking-critical articles (entry / first trip, transport, permits and climbs, islands and
  boats, safety advisories, the capital) get a second, deeper check at the highest effort.
- Look for repeated patterns across packets (one wrong fee or operator name usually appears in
  several articles) and fix them everywhere.

## 1b. Audit first, fix later (when another agent wrote and self-reviewed the edition)
Before any edit, run the cheap audit:
- a 40-claim recheck with a new seed (at most 1 miss)
- 30 random `general` claims (at most 2 that hold a number, fee, time or rule)
- 5 random guides scored blind with `briefs/editor.md` (each at least 8, and no more than 1 point below
  the writer's own score)
- 10 facts shared between guides (each identical everywhere)
- the mechanical gate: article_check for every guide and edition_lint with 0 errors

Record each miss and the pattern it shows in `docs/precheck/<country>/audit.md`. Do not send the edition
back to the writer: under the basic workflow (`docs/english-workflow.md`) the reviewer fixes the patterns
across every guide itself (step 2), then closes by the writer's checklist (step 2b). Send it back only if
Yuki's run instructions say so.

**Blind scoring.** The scoring worker gets only the guide and `briefs/editor.md`, never the fix list or
earlier scores. It first writes its own must-cover list for the topic (places, experiences, transport),
then scores. On Taiwan the writer's self-scores ran 1-2 points above the blind ones twice in a row.

## 2b. Finish the voice (the reviewer's editing pass)

The writer drafts and the prechecker verifies the facts; the reviewer finishes the guide. Give each guide
to a fresh worker with `briefs/editor.md` and score it. Every guide below 8/10 gets an editing pass by the
reviewer: de-hedge (no "checked on" in the sentence; the section `asOf` note carries the date), describe the sights, 4-5 local dishes, a budget that
follows the recommended trip, two key prices in the answer box, one wording for shared routes, advisories
once. New facts come from official pages, and their sentences get verdicts in the claims ledger
(`claims.py extract`, `todo`, `merge`). Read and score again; record the scores in the edition log.
Reference (Philippines, October 2026): the prechecked guides scored 5-6.5/10 before this pass.

**Stop rule (the editing pass must converge).** The Philippines polish ran five rounds: every fresh editor
found new faults, the 7.5 guides were re-scored 6-7, and the cost far exceeded the gain. So:
- Score once with fresh workers. That list of findings is the contract for the guide.
- Edit to the list, then **check the list** (each finding fixed or stated as open), not a new open read.
- At most two editing rounds. Then close: record the open findings in the edition log and move on.
- Fix in the pass only what a reader would notice: a budget that contradicts the recommended route, a total
  that another guide quotes differently, a wrong fact. Food counts, extra journey times and descriptions are
  polish and go to the log if the two rounds are spent.
- **Close by checklist, never by re-scoring.** A new blind score after edits always finds new faults (Taiwan,
  October 2026: after one fix round 13 of 26 were still "below 8", each scorer listing different items).
  After the fix round, a fresh checker verifies only each item on the contract list (fixed / open) and
  looks for nothing new. The guide passes when every booking-critical item is fixed (fare, time, route,
  booking step, safety) and at least 80% of the other items are fixed; the rest go to the edition log.
- **A score is not a publish gate.** Do not hold back or unpublish a guide for its score; a guide that
  passes the checklist ships. Only a wrong fact, a missing booking-critical item or an advisory breach
  holds a guide.

## 3. Offers, photos, boxes

- Viator: `briefs/offer-check.md` (report only), then fix or remove mismatched offers yourself.
  viator.com blocks automated access: search snippets tying the product code to the title are the
  evidence; record that in `review.notes`. Products you cannot confirm go to Yuki as open items.
- Photos: `briefs/photo-check.md` (report only, opens every image), then `briefs/photo-fix.md`
  for replacements, hero reorders and recaptions. Keep at least 4 photos per article.
- Hotel/food boxes: each `staySection`/`foodSection` must place the box after the section it
  continues (`docs/english-edition-rules.md` section 9).
- Practical guides (`kind: planning`) have no hotel or food box, except a stay guide's hotels and a food
  guide's food (same section). Remove any other one.

## 4. Mark reviewed

For each article that passes: set `review.factCheckedOn`, `review.photosApprovedOn`,
`review.offersCheckedOn` to today, add one `review.notes` line saying what was checked and what
could not be (blocked domains, search-only Viator checks), bump `modifiedAt` to today if the text
changed, and set `review.status: "published"` (and the article's `status` in
`content/<country>/registry.json`). Nothing goes public yet: the country stays `hidden`
(noindex, not in the sitemap) until the publisher switches it (skill `menavela-publish`).
An article that does not pass stays `drafted` and is listed as an open item.

Then: `python3 site/generate.py --origin https://menavela.com && python3 tools/validate.py --origin https://menavela.com`,
commit, push, open a PR into `main` (title "MenaVela <Country>: review the English edition"),
merge when checks pass (Yuki's standing choice). Translation starts from the merged commit.

## 5. Hand over

Update `docs/editions/<country>.md`: stage `english-reviewed`, the merged commit (translations
must start from it), fix count by kind, open items for Yuki (unconfirmed products, photo
decisions). Reply to Yuki in Japanese with the summary and the open items.

## Effort

Orchestrate from one agent; give packets to cheaper workers where possible (fact-check broad
pass: high; critical articles: highest; offer and photo checks: high; photo fixes: high).
