---
name: menavela-review-translation
description: Review and fix a country's 14-language MenaVela translations before they go live - structural checks, compressed-string retranslation, register and wrong-language scans, a native-speaker proofread of the booking-critical guides in every language, then mark overlays reviewed. Use when another agent has delivered translations for a country and asks for a check, or before publishing translations.
---

# Review an edition's translations

The reviewer must not be the agent that translated. Fix real errors; do not polish correct style.

## 0. Read first

`docs/english-edition-rules.md` section 13, `docs/editions/<country>.md` (translation branch,
the English commit it started from). Confirm that commit is the reviewed English (stage
`english-reviewed`); if the translations started from older English, stop and tell Yuki. Work on
a review branch from the translator's head (e.g. `<country>-translation-review`).

## 0b. If the translations were prechecked (skill `menavela-precheck-translation`)

Read the "Translation precheck" table in the edition log (full reviews, sample results, seeds). Run the
mechanical checks (step 1) and go straight to the residual sample (step 3b) with
`python3 tools/translation_sample.py <country> <lang> 150 <seed>`, using a seed the prechecker did not
use. A language whose precheck sample failed or is missing goes back before you sample it.

## 1. Mechanical checks

```bash
python3 tools/translation_check.py <country>      # every language; 0 ERROR lines
python3 tools/translation_qa.py <country>         # summary: short / register / other-language / identical
python3 tools/translation_qa.py lang <country>    # strings that look like another language
python3 tools/translation_qa.py dup <country>     # long strings identical in two languages (mixed-up files)
```

## 2. Retranslate compressed strings, fix register

```bash
python3 tools/translation_qa.py short <country> --build 30000      # .work/qa/<country>/short/LANG-NN.json
python3 tools/translation_qa.py register <country> --build 30000   # .work/qa/<country>/register/LANG-NN.json
```

Give each short packet to a worker with `briefs/retranslate.md`, each register packet with
`briefs/register.md`. Workers write `LANG-NN.out.json` next to the packet and apply it with
`tools/patch_strings.py packet IN OUT`, which checks numbers and bold against the English and
rejects text that is still too short. Rerun `translation_qa.py` until `short` is near 0
(the rest must be complete translations that happen to be short) and register candidates are
all false positives.

## 3. Proofread a booking-critical sample in every language

Pick 5-6 guides: entry / first trip, transport, the main permit or climb guide, islands or
boats, one itinerary, the capital, plus `country.json`. One worker per language with
`briefs/proofread.md`. Ask each for its error rate and repeated patterns; a pattern seen in
several languages is checked across all articles (write a scan, fix by packet).

## 3b. Residual sample (measure what is left)

When the translator has already self-reviewed every string, proofread a random sample instead of
every guide: 150 long strings (120+ characters, not source lines) per language drawn from all
guides with `tools/translation_sample.py` (a packet `{"file","path","text","en"}` for
`patch_strings.py packet`; brief `menavela-precheck-translation/briefs/sample.md`). Count rows with a
real error and the booking-critical ones (price, time, date, day, direction, required/recommended,
operator, route). Accept a language when at most 5 of the 150 rows (about 3%) have a real error
and at most 1 is booking-critical, after fixing the sampled rows; check each booking-critical
string you found in every other language too (the same English sentence is often misread
everywhere). Otherwise the translator reviews the whole language again and a new sample is drawn.
Reference (Indonesia, October 2026): fr without self-review 12% (5% booking-critical) -> full
proofread of all guides; after self-review sv 5/150 and es 4/150 -> accepted; it 8/150 and
nl 8/150 -> second review (nl then 3/150, accepted); it, no and da needed two or three reviews
(final samples 5/150, 3/150 and 4/150, each with one or two ambiguity-level booking errors that
were fixed and checked across languages) -> accepted.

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

## 4. Mark reviewed

When `translation_check.py` reports no errors:

```bash
for l in de fr it es sv nl da no fi pl pt cs hu ro; do
  python3 tools/translation_check.py --mark reviewed <country> $l $(ls content/<country>/$l | grep -v country.json | sed 's/.json//')
done
```

Build and validate, commit, push, PR into `main`. If Yuki asked for publication in the same
step, continue with skill `menavela-publish`; otherwise update `docs/editions/<country>.md`
(stage `translation-reviewed`, fix counts, error rates, open items) and report to Yuki.

## Effort

Proofreading and retranslation: medium effort per worker, one worker per language or packet.
