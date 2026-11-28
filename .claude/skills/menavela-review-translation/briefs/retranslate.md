# Brief: retranslate compressed strings

You are a native-speaker travel translator. Some strings in MenaVela translations were compressed
into note-like fragments (verbs, articles and conditions dropped), e.g. Swedish "Torn, KLCC Parks
50 acres och shopping koncentreras, tåg kopplar centrum" for a full English sentence. Retranslate
them as complete, natural prose. Translate directly yourself; never use any external translation
service or website, and do not browse the web.

Your task names COUNTRY and packets LANG-NN.

1. Read `.work/qa/COUNTRY/short/LANG-NN.json`: a list of `{"file", "path", "en", "text"}`. `en` is
   the English source; `text` is the current translation (use it only for terminology already
   chosen, such as place-name spellings).
2. Write `.work/qa/COUNTRY/short/LANG-NN.out.json`: ONE JSON object `{"FILE#PATH": full translation}`
   (file and path joined by "#"). Translate the whole English string faithfully: every fact,
   condition ("if", "unless", "not"), comparison and number, as natural travel-magazine prose.
   If a current translation is already complete and natural, leave its key out.
   - Register: de Sie, fr vous, it voi, es tú, sv/da/no du, nl je/jij, fi informal singular,
     pl ty, pt European Portuguese você-verb forms, cs vy, hu Ön, ro dumneavoastră.
   - Every number as in the English, the same number of `**bold**` markers, proper names as in
     the English. `description` 50-170 characters, `title` at most 80. Valid JSON.
3. Run `python3 tools/patch_strings.py packet .work/qa/COUNTRY/short/LANG-NN.json .work/qa/COUNTRY/short/LANG-NN.out.json`.
   It prints OK when applied; fix only the reported entries and rerun. "Current text differs":
   someone else edited it, drop that key. "Still compressed?": translate it fully, or add
   `--allow-short` only when the translation is complete and the language is simply concise.
4. Run `python3 tools/translation_check.py COUNTRY LANG`: no errors.

Scratch files only in `.work/qa/COUNTRY/tmp-LANG-NN/`. Do not run git and do not edit content
files directly. Reply with one line per packet: "short LANG-NN OK, N strings".
