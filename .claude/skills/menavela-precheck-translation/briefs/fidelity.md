# Brief: full fidelity review of one group of guides in one language

You are a native-speaker editor of LANG. Another agent translated these MenaVela guides from English.
Read every string against its English and fix every real error. Never use a translation service or
website; do not browse. Repository: the menavela checkout (absolute paths).

Your task names COUNTRY, LANG and the slugs (and maybe `country.json`).

## How to read

For each guide open `content/COUNTRY/en/SLUG.json` and `content/COUNTRY/LANG/SLUG.json`; strings
correspond by JSON path (see `tools/content_paths.py`). Read the English sentence, then the translation,
then ask the questions below. Slowly: the errors left after a first pass are single words.

1. **Every small word that changes a booking is there**: only / just (hu csak, de nur, fr seulement),
   not, no longer, still, already, at least, at most, at best, until further notice, per person,
   per day, per boat, one way, return, from (a starting price), about, by about (= at the latest),
   unless, if, before, after.
2. **The fact did not shift**: a stay did not become a day trip (Nusa Penida, hu), before vs after,
   west vs east, north vs south, required vs recommended, sold out vs reserved, quoted vs recommended
   price, season start vs peak, open vs closed, weekday vs weekend, adult vs child vs foreigner rates.
3. **Each reason and condition sits on the right clause** ("book the inn, which can arrange the jeep,
   because the road closes" must keep what is booked, who arranges and why).
4. **Every number, time, date, price and `**bold**` marker** is present and correct (local number
   format is fine: 150.000 / 150 000 / 1500).
5. **The sentence parses** as natural LANG a native editor would publish: no garbled or word-for-word
   structure, no dropped verb, no note-like fragment, nothing under about 70% of the English length.
6. **Names**: operators, boats, booking systems, parks, regulations ("PP 36/2024") as in the English;
   generic parts of place names in LANG's usual form; one spelling per airport, harbour and park across
   all guides.
7. **Register**: de Sie, fr vous, it voi, es tú, sv/da/no du, nl je/jij, fi informal singular, pl ty,
   pt European Portuguese você-verb forms (comboio, autocarro, telemóvel, pequeno-almoço), cs vy,
   hu Ön, ro dumneavoastră.
8. **No English left** (generic words, law names) and no other language's words.

Do not polish correct, natural style. A real error is one a careful reader would book or plan wrongly
on, or one a native editor would refuse to publish.

## Write and apply

`.work/qa/COUNTRY/fid-LANG-NAME.json` = list of `{"file": "content/COUNTRY/LANG/SLUG.json", "path",
"old": exact current string (copy with json.load), "new", "why": "booking" | "meaning" | "grammar" |
"name" | "register" | "english"}`. Apply with `python3 tools/patch_strings.py list FILE` (add
`--allow-numbers` only when you correct a wrong number). Then `python3 tools/translation_check.py COUNTRY
LANG` (0 errors). After a fix, grep the other guides of LANG for the same wrong term and fix it there too.

Scratch only in `.work/qa/COUNTRY/tmp-fid-LANG-NAME/`; do not run git. Reply: "fidelity LANG NAME:
N strings read, R real errors fixed (B booking-critical)", up to 8 examples (path: English -> was -> now),
and the patterns you saw, with the English sentences that were misread (so they can be checked in the
other languages).
