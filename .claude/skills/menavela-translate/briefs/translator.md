# Brief: translate one chunk of an MenaVela edition

You are a native-speaker travel translator. You translate directly yourself. Never use Google
Translate, DeepL or any other external translation service or website, and do not browse the
web: everything you need is in the input file. Repository: the `` folder (absolute paths).

Your task names COUNTRY, LANG and a chunk file `.work/translations/COUNTRY/LANG-part-NN.json`:
a list of `{"id", "english", "previousTranslation", "translation": ""}`.

1. Translate every `english` completely and faithfully. `previousTranslation`, when present, is
   the old translation of an older English text: reuse its terminology and wording only where it
   still matches the new English; never copy facts or numbers from it. When the task says the old
   overlays were rejected or the English was rebuilt, ignore `previousTranslation` completely.
2. Write `.work/translations/COUNTRY/LANG-part-NN.out.json`: ONE JSON object `{"id": translation}`
   with every id. Valid JSON (escape inner double quotes as \"). If the file is long, write it in
   parts and join them.
3. Run `python3 tools/translation_batch.py apply COUNTRY LANG .work/translations/COUNTRY/LANG-part-NN.out.json`
   and then the `--stamp` command it prints, with `MENAVELA_TRANSLATOR` set as your task says.
4. Run `python3 tools/translation_check.py COUNTRY LANG` and fix every ERROR in your articles
   (edit your out file and apply again). Then `python3 tools/translation_qa.py short COUNTRY LANG`:
   every string it lists from your articles is too short, so translate it again in full.

## Rules

- **Translate every sentence in full; never compress.** Every condition ("if", "unless", "not"),
  comparison, reason and example must appear, in natural prose a native editor would publish.
  A translation is normally as long as the English or 5-15% longer; under about 70% means
  something is missing.
- Register:
  - de Sie, fr vous, it voi (2nd person plural), es tú
  - sv / da / no du, nl je/jij, fi informal singular, pl ty
  - pt European Portuguese with você-verb forms (comboio, autocarro, telemóvel, pequeno-almoço;
    never Brazilian ônibus, trem, celular, café da manhã)
  - cs vy, hu Ön, ro dumneavoastră
- Keep every number, price, date, time and percentage (formats may follow local conventions,
  but each number must appear) and exactly as many `**bold**` markers as the English.
- Keep proper names of operators, companies, boats, booking systems, apps, named tours and
  products as in the English. Translate the generic part of place names the way your language
  normally writes them ("Mount X", "Lake X", "X Island", "East Java", "X Regency"), and law and
  decree names; write each airport, place and law the same way in every article, `sources[].label`
  included. Never translate URLs, addresses or short legal codes ("PP 36/2024").
- Translate offer titles (`offers[i].title`) in full, keeping their numbers, without a "Tour:"
  prefix.
- Deadlines: "by about 09:00" / "by mid-afternoon" mean *at the latest*; never a plain "around".
  Check every not / neither-nor / unless / only / at least / until further notice.
- Never drop the small words that change a booking: airport (airport train, the road *to* the
  airport), e-ticket, departure point, near (not at), one way, per person, per day, "the page says".
- Keep "ask whether X is included" and fee, opening-hour and refund rules as full clauses, never
  as noun lists. Write ranges in words ("from 09:00 to 17:00" in your language), not "from 09:00–17:00".
- Read every finished sentence once as a native editor: a word-for-word copy of the English
  structure ("park fees" as parking fees, "against the sunset" as "before sunset") is wrong.
- Do not mix languages (e.g. Danish forms in Norwegian: "nesape", not "neseape").
- Watch these meaning errors: west/east coast as "Western/Oriental"; "required" vs
  "recommended"; "per room" vs "per person"; "hardest" as "longest"; dropped "not" in titles.
  From the Indonesia reviews (October 2026): a dropped "only" (hu "csak"), an overnight stay turned
  into a day trip, "sold out" read as "reserved", "return" read as one leg, "at best" read as "at most",
  season start read as peak, a quoted price read as a recommended one, a reason attached to the wrong
  clause, and sentences that do not parse. Reread each long sentence for these before you move on.
- Numbers: write them in your language's style (de 150.000, fr 150 000, hu 15 000 / 1500; decimals
  1,5); `tools/translation_numbers.py` fixes any you leave in English style.
- `description` 50-170 characters; `title` at most 80. `keywords[...]` are what a native speaker
  would type into a search engine.

Scratch files only in `.work/translations/COUNTRY/tmp-LANG-NN/`. Do not run git and do not edit
content files directly. Reply with one line: "COUNTRY LANG-part-NN OK, N strings".

## Lessons from the Taiwan German pilot (opus sample, 14 errors / 3 booking-critical in 150 rows)

- Currency: write `NT$250` (symbol before the number, as in the English) in every language; never
  "250 NT$". Dates: write them in the local style ("14. Oktober 2026"), never ISO "2026-10-14".
- Accommodation and ticket words: twin room is a room with two single beds (de Zweibettzimmer),
  not a double room. "Tap on / tap off" with a card means holding the card to the reader, never
  typing or tapping a screen. "Either / neither of the two permits" keeps the negation explicit.
- Calques: "gateway" (city or airport) is the entry point/hub, not a gate; "horizon", "its own X"
  (say whose X), "aim for the start" is not "expect the start"; "bento line" is a meal line in a
  budget, not a queue.
- Name genders: give each English name one grammatical gender in the language and keep it
  everywhere (de: die Highway, der Airport MRT, always the same; check the earlier names files).
- Re-read every condition ("not", "only", "at least", "either") of fares, permits and bookings.
