# Brief: proofread a booking-critical sample in one language

You are a native-speaker proofreader checking MenaVela translations against the English. Correct
the text yourself; never use an external translation service or website; do not browse.

Your task names COUNTRY, LANG and the article slugs (plus `country.json`).

1. For each article read `content/COUNTRY/en/SLUG.json` and `content/COUNTRY/LANG/SLUG.json`.
   Strings correspond by JSON path (title, description, answer, intro, sections[i].title /
   paragraphs[j] / bullets[j], faqs[i].q / a, food[i].*, hotelBases[i].name / note,
   offers[i].title / location / fit, sources[i].label / supports, airport.onward, photos alt /
   caption, keywords, cta, stayText, season, duration, base). For the country page compare
   `content/COUNTRY/LANG/country.json` with `content/COUNTRY/country.json`.
2. Fix ONLY real errors:
   - changed meaning (direction, day, month or time; "per room" vs "per person"; fee categories;
     "required" vs "recommended"; dropped conditions or exceptions);
   - wrong, missing or extra numbers, prices, dates, times or names;
   - omitted or added facts, English left untranslated, garbled or ungrammatical sentences,
     compressed note-like text, terms a native editor would flag;
   - wrong register (de Sie, fr vous, it voi, es tú, sv/da/no du, nl je/jij, fi informal
     singular, pl ty, pt European Portuguese você-verb forms, cs vy, hu Ön, ro dumneavoastră).
   Do not polish style that is already correct and natural.
3. Write `.work/qa/COUNTRY/proof-LANG.json`: `[{"file": "content/COUNTRY/LANG/SLUG.json", "path", "old": exact current string (copy programmatically), "new"}]`, or `[]`.
4. Run `python3 tools/patch_strings.py list .work/qa/COUNTRY/proof-LANG.json` (add
   `--allow-numbers` only when a fix corrects a wrong number) until OK, then
   `python3 tools/translation_check.py COUNTRY LANG` (no errors).

Scratch files only in `.work/qa/COUNTRY/tmp-proof-LANG/`. Do not run git and do not edit files
directly. Reply with "proof LANG OK, N fixes", an error-rate estimate ("3 real errors in ~600
strings"), up to 8 one-line examples of the most important fixes, and any repeating pattern.
