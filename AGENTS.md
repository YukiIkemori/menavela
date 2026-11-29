# MenaVela: instructions for every agent (Codex, Claude and others)

Read these before any MenaVela work. MenaVela was copied from AsiaVela (`YukiIkemori/mononippon`, `asiavela/`)
on 2026-11-28; AsiaVela is reference only and is never written to. Country names in the examples below are
AsiaVela's. They are shared by every agent; Claude reads the same
files through `CLAUDE.md` and `.claude/skills/`.

1. `CLAUDE.md` - project layout, recipe and **Non-negotiables**. Despite the file name, every
   rule there applies to every agent.
2. `docs/editions/<country>.md` - the edition log: which stage a country is at, which branch and
   commit to start from, and the open items left by the previous agent.
3. The skill for your task (below). Open its `SKILL.md` and follow it step by step; files in its
   `briefs/` folder are ready-made instructions for parallel workers.

Countries (Yuki, 2026-11-29): `uae`, `oman`, `jordan`, `egypt`, `morocco`, `turkey`,
`saudi-arabia`, `qatar`, `bahrain`.

## Skills (paths relative to the repository root)

| Task | Usually done by | Skill file |
|---|---|---|
| 1. Write or rebuild a country's English guides (or add new guides) | Codex (effort high) | `.claude/skills/menavela-write-english/SKILL.md` |
| 2. Precheck the drafted English: claims ledger, fixes, voice, sweep | dots | `.claude/skills/menavela-precheck-english/SKILL.md` |
| 3. Review the English: sample the precheck, deep checks, finish the voice (editing pass to 8/10) | Claude | `.claude/skills/menavela-review-english/SKILL.md` |
| 4. Translate an edition into the 14 languages, or refresh stale translations | dots | `.claude/skills/menavela-translate/SKILL.md` |
| 5. Precheck the translations: full independent review, self-measured sample | dots | `.claude/skills/menavela-precheck-translation/SKILL.md` |
| 6. Review the translations (fresh residual sample per language) | Claude | `.claude/skills/menavela-review-translation/SKILL.md` |
| 7. Publish a reviewed edition (redirects, policy, deploy, live check) | Claude | `.claude/skills/menavela-publish/SKILL.md` |

Rules for every stage: `docs/english-edition-rules.md` (sections 1-12 and 14 English, 13 translation).

**The basic English workflow** is `docs/english-workflow.md`: one agent (Codex or Claude) writes the
English and stops; the other does the full-text acceptance, fixes, closes by checklist and merges, without
sending the edition back. Stage 2 is optional in that workflow.

## Working together

- Stages run in the order of the table: written -> prechecked -> reviewed (merged) -> translated ->
  translation prechecked -> translations reviewed -> published. The agent that checks a stage must not
  be the one that produced it. A precheck hands over measured results (claim counts, sample results
  with seeds); the review samples them and sends the stage back when the sample fails.
- Translations start only from the reviewed, merged English commit. For a country that is already
  live and being rebuilt (Thailand, Taiwan), translate on the rebuild branch instead, and merge English and
  translations together with the redirects (rules section 13, "Replacing a live country").
- Roles can move between agents when one runs short (Claude may translate; Codex or Claude may review).
  The one rule that never moves: the agent that checks a stage did not produce it. Within one agent, use
  fresh workers that did not touch that guide or language.
- Every stage starts with the cheap measurement (a mechanical gate, a sample, a blind score). For the
  English, the acceptor then fixes and closes the edition itself (`docs/english-workflow.md`); for the
  translations, a failed sample still goes back for one fix round. At most two editing rounds per guide or
  language.
- Model use (cost): the coordinator and most workers run on the standard model (research, claims
  verification, writing and fixes, translation drafting, mechanical sweeps). Only judging runs on the
  strongest model: blind scoring, audit judgments, the checklist check and translation sampling. On
  Taiwan the coordinator on the strongest model was the largest avoidable cost.
- Long unattended runs use a runbook in the repo, a progress file updated after every guide or
  language, and a resume command; a stopped run restarts from the progress file. Overrides go in the
  resume prompt, not in edits to a branch another run is pushing to.
- At the end of every stage: commit, push the branch, update `docs/editions/<country>.md`, and
  report the branch, commit, checks and open items. The next agent starts from that log alone.
- Merge to `main` only through a pull request. Never push to `main` directly.
- Never use an external machine-translation service; never invent prices, hours or rules; never
  get around a 403 or bot wall; never put personal data or credentials in files or requests.

## Evidence and cost limits (Yuki, 18 October 2026)

India Phase 7 committed 2,552 evidence files (186 MB) and used most of a week of Codex quota on proof
bookkeeping instead of reading. Before any translation review, read `docs/runbooks/lean-translation-review.md`
(the causes and the lean procedure). For every agent and every phase:

- **Commit only the summary record:** the sample records (`<LANG>-phase7-<SEED>.json`), one cross-check
  summary per edition (`phase7-crosscheck.md` plus at most one short `crosscheck-<LANG>.md` per language),
  the handoff and the edition log. Coverage files, packets, per-row proofs, witness ledgers, worker
  reports and helper scripts stay in `.work/` (git-ignored) and are never committed.
- **At most 30 new files and 2 MB of docs per edition per phase, not counting the sample records.** If you need more, stop and report.
- **A sample result is final when the judge writes it.** Do not keep "known" rescoring addenda, do not
  re-open a finished sample because a later reader found something, and do not build validators that
  re-verify proofs. Later finds are fixed and logged as fixes.
- **The booking-critical cross-check list holds only errors actually found as booking-critical** (a wrong
  price, time, date, direction, condition or required/recommended), usually 10-30 items per edition. It
  is not an inventory of every sentence that was touched.
- **Budget for Phase 7 per language:** one full read, one long-string read, one 150-row sample (a second
  only after a failed first), one cross-check pass. Stop and report rather than add rounds.
- Check a pattern note against the English source before sending it to other workers.

## Shared tools (all in `tools/`, run from the repository root)

| Tool | Use |
|---|---|
| `article_check.py COUNTRY SLUG` | one English article's structure |
| `edition_lint.py COUNTRY [--urls]` | finish gate for an English edition |
| `photos.py search/approve/show` | Wikimedia Commons photos |
| `readpage.py URL "regex"` | read an official page as text |
| `translation_batch.py extract/split/apply` | bulk translation by stable IDs; `apply` rebuilds the overlay from the English slots (`content_paths.py`), so a new translatable block must be added there or `apply` drops it (the `experience` note, fixed 2026-11-29) |
| `claims.py extract/todo/merge/check/sample/verify COUNTRY` | English claims ledger (`docs/precheck/COUNTRY/english-claims.json`) |
| `translation_check.py COUNTRY [LANG]`, `--stamp`, `--mark` | translation structure and status |
| `translation_numbers.py COUNTRY OUT LANG...` | local number formats (patch list for `patch_strings.py list`) |
| `translation_sample.py COUNTRY LANG [N] [SEED]` | residual sample of long strings (packet for `patch_strings.py packet`) |
| `translation_compare.py COUNTRY SLUG PATH` | one string in English and all 14 languages |
| `translation_qa.py [short/register/lang/dup] COUNTRY` | compressed text, register, wrong language |
| `patch_strings.py list/packet` | apply reviewed string fixes safely (parallel-safe) |
| `redirects.py COUNTRY [--write]` | 301 rules for old URLs, with collision checks |
| `area_map_preview.py COUNTRY SLUG [LANG...] [--mobile]` | render a city guide's area map to SVG/PNG with layout warnings (rules 7a) |
| `city_geo.py fetch/build/point` | OSM coast and water for area maps; an OSM object's coordinates |
| `freshness.py [--today D]` | expired / due-soon deadlines and stale check dates in every English article (`docs/freshness/<date>.json`, `.md`); read-only |
| `validate.py --origin https://menavela.com` | release gate, after building with `python3 site/generate.py --origin https://menavela.com` (run both from `site/`) |

Scratch work goes in `.work/` (not committed). Nothing important may live only there.
