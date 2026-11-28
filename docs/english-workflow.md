# The basic English workflow: one agent writes, the other accepts and fixes

This is the standard way to produce a country's (or destination's) English edition. Either Codex or
Claude can take either role; Yuki assigns them per run. The rule that never moves: the agent that
accepts the English did not write it.

| Role | What it does | Skills | Ends with |
|---|---|---|---|
| **Writer** | plan, shared facts, English guides, claims ledger, self-check | `menavela-write-english` | a handoff file, then STOP |
| **Acceptor** | full-text acceptance of every guide, fixes, close, mark reviewed, merge | `menavela-review-english` (and `menavela-precheck-english` briefs for the claims work) | the English merged to `main`, then STOP |

A separate prechecker (formerly dots) is optional. Without one, the acceptor does the precheck work
inside its full-text pass.

## 1. Writer

Follow the runbook phases up to the self-check (for example Phases 0-4 in
`docs/runbooks/hong-kong-macau-2026-10.md`):
- plan, shared facts, one writer per guide
- claims ledger with 0 problems
- `article_check`, `edition_lint`
- a 40-claim sample
- one blind score per guide, one fix round to the scorer's list, a fresh checklist check

Then write `docs/runbooks/<run>-handoff-english.md` with:
- per guide: the score, the fixed list (closure file) and every open item
- the seeds and sample results
- the advisory record and anything not yet confirmed

Commit, push, STOP. A failed checklist is not a reason to keep editing: hand it over with the open items.

## 2. Acceptor: full-text acceptance, fixes, close

The acceptor does **not** send the edition back to the writer, even if the writer's checks failed.
It measures, then fixes, then closes. This replaces the send-back in `menavela-review-english` step 1b,
which cost extra rounds on the Philippines, Taiwan and Cambodia + Laos.

1. **Measure** (skill step 0b), with new seeds:
   - `claims.py check`, `verify` and a 40-claim recheck
   - 30 `general` claims
   - 10 shared facts identical everywhere
   - the advisory and wording sweep

   The misses show which patterns to fix. They are not a verdict.
2. **Mechanical pass** (step 1).
3. **Full-text fact check of every guide** (step 2):
   - packets of 3-5
   - booking-critical guides (entry, transport, cross-border, itineraries, safety) a second time, deeper
   - a pattern found once is fixed in every guide
4. **Close by the writer's checklist** (step 2b): the closure files are the contract.
   - Every booking-critical item is fixed from an official page, or stated in one plain gap sentence.
   - At least 80% of the other items are fixed.
   - At most two editing rounds, no re-scoring. Open items go to the edition log.
5. **Advisory**: complete the strictest-of-three record. If one government's page cannot be read, write
   no looser than the other two and record the gap.
6. **Unverifiable claims**: confirm each one, or soften or remove it.
7. **Photos, offers and boxes** (step 3).
8. **Mark reviewed** (step 4). The country stays `hidden`. Build and validate, open a PR, merge.
9. **Hand back** (step 5):
   - update `docs/editions/<country>.md` with the stage `english-reviewed`, the merged commit (translation
     starts from it), fix counts by kind and open items
   - report to Yuki in Japanese
   - STOP

## Models and workers

- The coordinator and most workers run on the standard model.
- Only deep fact-checks of booking-critical guides and judgments (checklist check, sample verdicts) run on
  the strongest model.
- At most 6 workers, with one owner per file.
- Commit and push after every guide.

## Prompt for the acceptor (fill in the brackets)

```
YukiIkemori/menavela の  で作業してください。ブランチ [branch] の英語版（[destination]、[N]本）を、docs/english-workflow.md の「Acceptor」の手順で最後まで仕上げてください。
先に読むもの：CLAUDE.md、AGENTS.md、docs/english-edition-rules.md、docs/english-workflow.md、[runbook]、[handoff-english]、各ガイドの closure ファイル。
Writer には差し戻さず、測定 → 全文の事実確認 → チェックリストでのクローズ → reviewed → PR → main へのマージ、まで進めてください。
[この回だけの指示：例 advisory の未確認箇所、unverifiable の扱い]
ガイドごとにコミットとプッシュをしてください。完了したら editions に記録し、日本語で報告して止まってください。
```

## Effort ceiling (all agents)

Never use the highest effort setting (max/ultra) for any session or worker. The ceiling is xhigh. (Yuki, 17 October 2026)

## Evidence and cost limits (all agents)

See `AGENTS.md`, "Evidence and cost limits": commit only summary records (at most 30 files and 2 MB of docs, besides the sample records, per
edition per phase), keep coverage and proofs in `.work/`, treat a judged sample as final, and keep the booking-critical
cross-check list to errors actually found. (Yuki, 18 October 2026)
