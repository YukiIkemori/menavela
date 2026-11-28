---
name: menavela-precheck-translation
description: Check and fix a country's 14-language MenaVela translations before the independent review - mechanical checks, local number formats, an independent full fidelity review of every string, cross-language checks of the hard sentences, and a self-measured residual sample that must pass the reviewer's acceptance rule before handover. Use when translations exist (by any translator) and must be verified before they go to the reviewer.
---

# Precheck an edition's translations (before the independent review)

Pipeline: English reviewed (merged) -> translation -> **translation precheck (you)** -> the
translation review -> publish. The reviewer accepts a language only when a random sample of 150 long strings
has at most 5 rows with a real error and at most 1 booking-critical error. Your job is that the reviewer's
first sample passes in every language. In Indonesia (October 2026) languages without an independent
full review came back two or three times; that cost more than doing it once properly.

The reviewers in step 3 must not be the workers that translated those strings: a translator does not
see its own misreading. Use fresh workers (new contexts) with the brief, never "review your chunk".

## 0. Read first

1. `docs/english-edition-rules.md` section 13 (rules and recurring errors).
2. `.claude/skills/menavela-translate/briefs/translator.md` (house rules per language).
3. `docs/editions/<country>.md`: the English commit the translation started from (it must be the
   reviewed, merged English) and the **hard-to-translate sentences** listed by the English precheck.
4. Previous lessons: the residual-sample results in the other countries' edition logs
   (`docs/editions/indonesia.md`, section "Translation review").

Work on the translation branch (`<country>-translation`). Commit and push after each language.

## 1. Mechanical checks (per language, all must be clean)

```bash
python3 tools/translation_check.py <country> <lang>        # 0 errors
python3 tools/translation_qa.py short <country> <lang>     # nothing listed: retranslate every listed string in full
python3 tools/translation_qa.py lang <country>             # strings that look like another language
python3 tools/translation_qa.py dup <country>              # long strings identical in two languages (mixed-up files)
python3 tools/translation_qa.py register <country> <lang>  # register candidates; fix the real ones
```

## 2. Local number formats

```bash
python3 tools/translation_numbers.py <country> .work/qa/<country>/numbers.json de fr it es sv nl da no fi pl pt cs hu ro
python3 tools/patch_strings.py list .work/qa/<country>/numbers.json
```

Then `translation_check.py` again (0 errors). Run it again at the end if later fixes added numbers.

## 3. Independent full fidelity review (every string)

Split each language into about 4 groups of guides (`country.json` in one of them). One fresh worker
per group with `briefs/fidelity.md`. It reads every string against the English, fixes real errors with
`tools/patch_strings.py list`, and reports: strings read, real errors, booking-critical errors, and
patterns. A worker that reports fewer than 1 fix per 200 strings on a first review has probably skimmed:
draw its group's sample (step 5) at once.

## 4. Cross-language checks

- Every sentence listed as hard to translate (edition log), and every booking-critical error found in
  any language in step 3: look at the same path in all 14 languages and fix each one that is wrong:
  `python3 tools/translation_compare.py <country> <slug> "<path>"`.
- One term per airport, operator, harbour, park and law across all guides of a language
  (`grep` the variants).

## 5. Measure yourself: residual sample per language

```bash
python3 tools/translation_sample.py <country> <lang> 150 <seed>    # .work/qa/<country>/sample-<lang>-<seed>.json
```

A fresh worker that did not review that language proofreads the sample with `briefs/sample.md`, fixes
the rows and reports the count. Pass = at most 5 rows of 150 with a real error and at most 1
booking-critical. A language that fails gets another full review (step 3, new workers, with the patterns
found) and a new sample with a new seed. Write every seed you used in the edition log: the reviewer draws with
a different one.

### Sampling rules learned on the Philippines (October 2026)
- Sample the riskiest languages first: the ones with the most corrections or the most booking-critical
  corrections (Philippines: cs, pl, ro, de).
- A language that fails gets a full independent review of every string by fresh workers, then one new
  sample. Do not keep re-sampling: Norwegian failed twice by sampling, then passed 0/150 after a full
  review. Stop and report only if a language fails after its full review.
- A sampling worker must not have fixed that language.
- A language that passed and then changed in more than about 100 strings (for example a name
  localisation) is sampled again with a new seed.
- Fix each pattern you find in every language, not only in the one where you found it.

## 6. Hand over to the reviewer

- Statuses stay `translated` (`translation_check.py --stamp` done by the translator); never mark
  `reviewed` or `published`.
- `docs/editions/<country>.md`: stage `translation-prechecked` (when every language passed), and a section "Translation precheck", one row per language: strings,
  fixes in each full review (real / booking-critical), sample result and seed, open questions.
- Commit (`MenaVela <Country> <lang>: translation precheck`) and push after each language; report the
  head commit and the table.

## Never

Use Google Translate, DeepL or any other translation service or website; translate from a
`previousTranslation` the task says was rejected; change English files, photos or code; push to `main`.

## Effort

Medium-high for fidelity workers (they must read every string slowly); high for the sample worker.
Run languages in parallel; one language's groups can run in parallel too (`patch_strings.py` is
parallel-safe).
