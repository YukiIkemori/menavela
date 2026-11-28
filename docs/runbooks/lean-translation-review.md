# Lean translation review (Phase 7): how to run it without burning the quota

Read this before any Phase 7 (translation review), and before any long review run. It applies to every agent;
it was written after Codex used most of a week of quota on India Phase 7 (17-18 October 2026) and still did not
finish. `AGENTS.md`, "Evidence and cost limits", holds the hard limits; this page explains why and gives the steps.

## What went wrong on India (the causes)

1. **Proof bookkeeping instead of reading.** Every reader wrote per-row coverage, witness and proof files, and
   helper scripts (`collect-findings.py`, `crosscheck-evidence.py freeze/packet/verify`,
   `merge-authored-crosschecks.py`) re-validated them. 2,552 files (186 MB) were committed. Writing, committing and
   re-checking that evidence cost more than reading the translations.
2. **A cross-check list that never stopped growing.** Every sentence any worker touched went into a central
   inventory (410 items), and every item had to be re-read in all 14 languages (5,740 reads). Each new finding
   re-opened items that were already closed ("late items"), so the work kept starting over.
3. **Rescoring finished samples.** After a judge had scored a sample, later readers re-opened it and kept "known"
   counts (for example cs 3/150 PASS became "known 14/11 FAIL"). That called for extra targeted rounds and new
   judges that the runbook does not ask for.
4. **Repository too big for the container.** The large evidence commits filled the disk and broke git
   (pack cache moved by hand, automatic maintenance turned off). Then push failed on authentication, unpushed work
   could not be recovered, and part of the reading was done again from scratch.
5. **Thread and role bookkeeping.** A worker-role ledger, reassignment of "eligible" actors, and a thread-count
   limit made the coordinator spend turns on who may do what.

## The lean procedure (per edition)

Per language, in this order, with fresh workers who did not translate that language:

| Step | Who | Effort | Output that is committed |
|---|---|---|---|
| 1. Full read of every string against the English, fixing real errors | 2-3 workers (split by guides) | medium (high only for entry, transport and itineraries) | the content fixes only |
| 2. Second read of strings of 120+ characters | 1-2 new workers | medium | the content fixes only |
| 3. 150-row sample (`tools/translation_sample.py`, new seed) | 1 new judge, strongest model | high | `<LANG>-phase7-<SEED>.json` |
| 4. If it fails: one fix round on the failing patterns, then one new sample with a new judge | new workers | high | second sample record |
| 5. If that fails too: close by checklist (flagged rows fixed, booking-critical items cross-checked, minor errors logged) | coordinator | - | a line in the edition log |

Then, once per edition:

- **Booking-critical cross-check.** Only errors that a reader or judge actually found as booking-critical (price,
  time, date, day, direction, condition, required/recommended, operator, route). Usually 10-30 English sentences.
  One worker per language checks those paths. Write the list once, in `phase7-crosscheck.md`, and add an item
  only when it is a new booking-critical error. Never re-open a language for a non-booking finding.
- Mechanical checks: `translation_check` 0 errors; `translation_qa.py` short, lang and dup with false positives
  noted in one line.
- Mark reviewed, update the edition log, commit, push, PR.

## Rules that keep the cost down

- Coverage files, packets, worker reports and scripts live in `.work/` (git-ignored). Do not commit them, do not
  write validators for them. A worker's reply ("N of M rows read, F fixed") is the record.
- A sample result is final when the judge writes it. Later finds are fixed, not re-scored.
- Commit and push after each language. If push fails, stop and report; do not keep working on local commits.
- Before sending a pattern note to other workers ("this sentence was misread"), check it against the English.
  On Nepal two wrong notes were applied in several languages and had to be undone.
- Budget: about 5-6 worker runs per language (2-3 full, 1-2 long, 1 judge), plus one cross-check run. If a
  language needs more, stop and report to Yuki rather than adding rounds.
- No more than 30 new committed files and 2 MB of docs per edition per phase, besides the sample records.

## Reference runs that stayed lean

- Nepal Phase 7 (Claude, 18 October 2026): 14 languages, all passed on the first sample, one cross-check of 11
  booking-critical sentences, about 45 committed docs files in total.
- India close (Claude, 18 October 2026): the 1,464 pending cross-check reads done in one pass by 19 workers.
