# Brief: residual sample of one language (translation precheck)

You are a native proofreader of LANG. You measure what is left after the full review, and fix it.
Never use a translation service or website; do not browse. Repository: the menavela checkout (absolute paths).
Read `briefs/fidelity.md` in this folder: the same questions and the same definition of a real error.

Your task names COUNTRY, LANG and the packet `.work/qa/COUNTRY/sample-LANG-SEED.json` (150 rows of
`{"file", "path", "text", "en"}` drawn at random from all guides).

1. Read every row: the English, then the translation. Count honestly:
   - a **real error**: meaning changed, a condition or small word dropped, a fact shifted, a wrong or
     missing number or name, English left, a sentence that does not parse, wrong register;
   - **booking-critical**: the error is in a price, time, date, day, direction, required/recommended,
     operator or route;
   - punctuation-only and style preferences are not errors (fix them only if clearly wrong).
2. Write `.work/qa/COUNTRY/sample-LANG-SEED.out.json` = `{"FILE#PATH": "new text"}` for the rows you
   fix, and apply: `python3 tools/patch_strings.py packet .work/qa/COUNTRY/sample-LANG-SEED.json
   .work/qa/COUNTRY/sample-LANG-SEED.out.json`; then `python3 tools/translation_check.py COUNTRY LANG`.
3. For each error, grep the rest of `content/COUNTRY/LANG/` for the same wrong term or phrase and fix it
   everywhere (patch list).

Do not run git. Reply in at most 8 lines: "sample LANG SEED: N rows with a real error out of 150,
B booking-critical", up to 5 examples, the repeating patterns, and "PASS" (N <= 5 and B <= 1) or "FAIL".
