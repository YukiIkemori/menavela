---
name: menavela-translate
description: Translate a country's reviewed English MenaVela edition into the 14 site languages (de fr it es sv nl da no fi pl pt cs hu ro) in bulk by stable IDs, or update overlays after the English changed. Use when asked to translate, localise or "14-language" a country, or to refresh stale translations. The translator writes directly; no machine-translation service is ever used.
---

# Translate an edition into 14 languages

## 0. Before you start

- The English must have passed review (`docs/editions/<country>.md` stage `english-reviewed`,
  merged into `main`). Start from that merged commit, never from an unreviewed branch: an English
  error otherwise spreads to 15 languages.
- Read `docs/english-edition-rules.md` section 13 (translation rules: no compression, length,
  registers, recurring errors). Work on a branch `<country>-translation`.
- Never use Google Translate, DeepL or any other external translation service or website. The
  translator (you or your workers) writes every string directly.

## 1. Extract (per language)

```bash
python3 tools/translation_batch.py extract <country> <lang>            # new or stale overlays
python3 tools/translation_batch.py extract <country> <lang> --since <rev>   # only strings changed since <rev>
python3 tools/translation_batch.py split <country> <lang> 6            # whole-article chunks for workers
```

Records live in `.work/translations/<country>/<lang>-result.json` (or `-part-NN.json`), each with
`english`, `previousTranslation` (reuse its terminology where it still fits) and an empty
`translation`. Translate in the largest batches possible (Yuki's standing instruction): never
article by article with a check in between.

## 2. Translate

Give each chunk to a worker with `briefs/translator.md` (or do it yourself following it). Fill
every `translation`. Register per language, names, numbers and bold markers: see the brief.

## 2b. Precheck before handover (required)

After a language is applied, run skill `menavela-precheck-translation` on it: mechanical checks,
local number formats (`tools/translation_numbers.py`), a full review by workers that did NOT translate
those strings (about 4 groups per language, brief `menavela-precheck-translation/briefs/fidelity.md`),
cross-language checks and a self-measured residual sample that must pass before the reviewer sees
the language. In the Indonesia edition an independent full review cut the residual error rate from about 12% of long strings (French, no self-review) to 3-5%
(Italian, Dutch, Swedish, Spanish), with almost no booking-critical errors left. Report per
language: strings read, real errors fixed, booking-critical errors.

## 3. Apply, stamp, check

```bash
python3 tools/translation_batch.py apply <country> <lang> .work/translations/<country>/<lang>-part-01.json
MENAVELA_TRANSLATOR="<who translated, e.g. ChatGPT (Codex) or Claude>" python3 tools/translation_check.py --stamp <country> <lang> <slugs...>
python3 tools/translation_check.py <country> <lang>     # 0 errors before handover
python3 tools/translation_qa.py <country>               # short / register / other-language counts
```

`apply` prints the exact `--stamp` command. It resets each overlay it touches to `translated`
(a refreshed published page shows the English fallback until it is marked `reviewed` and
`published` again), so refresh, review and re-publish in one go. Fix every translation_check ERROR. Then retranslate
every string `translation_qa.py short` lists (compressed text) and look at the register
candidates (`translation_qa.py register <country> <lang>`, many are false positives); fix real
ones with the packets described in skill `menavela-review-translation` step 2.

## 4. Hand over

- Statuses stay `translated` (the reviewer marks `reviewed`, the publisher `published`).
  Exception: when Yuki explicitly asks the translator to publish, follow skill `menavela-publish`
  after the review.
- Commit AND push after each language (a commit that is not pushed is invisible to the reviewer
  and lost if the session stops), update
  `docs/editions/<country>.md` (stage `translated`, branch, head commit, the English commit you
  started from, `translation_qa.py` summary), and reply with the same summary.

## Effort

Translation is volume work: a medium reasoning effort per worker is enough; run languages in
parallel. Spend extra effort only on the booking-critical guides listed in section 13.
