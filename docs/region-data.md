# Region data: calendar, entry table, Americas columns, country photos, 12Go, stay boxes

Produced and checked on 2026-11-29 for the six countries (uae, oman, jordan, egypt, morocco, turkey), in English
first and then in the 14 other site languages. The scratch files of that work (`.work/region/`) are not in the
repository; from now on the site files below are the only source and are edited directly.

## Which file holds what

| File | Content |
|---|---|
| `site/calendar.json` | `rows`: 120 festival and holiday rows for 2027 (`id`, `country`, `start`, `end`, `status`, `busy`, `where`, `name` in 15 languages, `source` list of `{url, label in 15 languages, checkedOn}`, optional `guide`). `langs`: the page copy. |
| `site/event-markup.json` | Row ids that get schema.org Event markup (14). |
| `site/entry-table.json` | `rows`: one per country (`kind` free / visa / mixed, `visa`, `before`, `passport` in 15 languages, `official`, `checkedOn`, `yours`: per language `{text, checkedOn, sources}`, the line for that language's own passports, shown on the country's entry guide and in the table). `langs`: the page copy. |
| `site/entry-americas.json` | `cells` for US, CA, MX, BR, AR, CL, CO passports (kind `k`, days `d`, notes `n`), `langs.<lang>.notes` and `checked`. Research: `docs/research/entry-americas-2026-11-29.md`. |
| `site/image-licenses.json`, `site/photo-copy.json` | Country photo, author, licence and source; captions per language. Files: `site/assets/photos/<country>/*-480.webp`, `site/assets/og/<country>.jpg` (`tools/make_og.py`). |
| `site/twelvego.json` | 12Go boxes: guide, section, routes. Place names must be in `TWELVEGO_PLACES` in `site/generate.py`. |
| `site/stay-boxes.json` | Festival hotel buttons (`events`), arrival city per country, short place names. |
| `site/klook.json` | Klook boxes (one, Dubai). |

## How the data was produced

1. Per country, one producer wrote the calendar rows, the entry row with its 14 `yours` lines and the extras
   (event markup, Klook) from the reviewed country guides and their sources, and opened the official page for
   every row. A page counts as a source only if it was opened that day and supports the row; `checkedOn` is the
   day it was opened. Pages behind a 403 or bot wall were not used.
2. Per country, an independent verifier (who did not produce the rows) opened every source again, compared the
   entry row sentence by sentence with the entry guide and the official pages, and corrected the files. Rows no
   opened page supported were downgraded (confirmed to expected, full date to month only) or removed.
3. The Americas cells were researched separately from each destination's official list (Canada's travel advice
   for Canadian passports). A cell without an official length of stay carries the note `unconfirmed`, never a guess.
4. One integrator merged the six countries, unified names across countries and adapted `generate.py` and
   `validate.py` (rows of hidden countries allowed; calendar page and CSV list public countries only; only
   English required before the first public country, all 15 languages from then on).

## Status policy for Islamic dates

- Türkiye: Diyanet's published 2027 list is the official calendar, so Ramadan and both bayrams are `confirmed`.
- The other five countries announce moon-dependent days shortly before: they are `provisional` on Diyanet's
  calculated 2027 dates (Ramadan 8 February to 8 March, Eid al-Fitr from 9 March, Day of Arafah 15 May, Eid
  al-Adha from 16 May), with the country's own law, decree or holiday page as second source for which days are
  holidays. A page that only says "on or around" a date is not a source for a day.
- A holiday whose day off is announced later says so in the name ("day off to be announced").
- Fixed-date holidays are `confirmed` only when the 2027 list is published, otherwise `expected` on the usual
  date; festivals without 2027 dates are `expected` with a month (`YYYY-MM`), never a guessed day.
- `busy` only where a guide or an official source says rooms or transport are in high demand.

## Translation

The English strings were given stable ids (event name, source label, entry cells, `yours` lines, Americas notes,
captions: 223 per language). One translator per language wrote them using the wording of that language's
reviewed country guides; one independent checker per language read all 223 against the English and fixed errors.
A script checked ids, placeholders, numbers, currency and dates (`tools/translation_check.text_checks`, strict)
before writing into the site files. One exception was allowed by hand: in the hu label of the Muscat Eat source
the number check misreads the Hungarian order of "Season 9" and the date range; the string is correct.

English changed after the check (the translations already said this): Jordan `visa` now reads "get the Aqaba
special economic zone visa free of charge"; Turkey `visa` reads "(British citizen passports)". Page copy: fr
"Aïd el-Adha", it "carta di sbarco", cs "příjezdové karty", as the guides of those languages write.

English wording the checkers found unclear and that was left, because a change would go beyond the translations:
Turkey `passport` ("exempts citizens ..." does not say from which rule: the 150-day rule); Egypt `visa` ("valid
for up to 30 days" means the stay; Switzerland is on the e-visa list but not in the visa-on-arrival sentence);
Oman `passport` ("your departure date": from Oman) and `visa` ("single entry of up to 30 days"); the Mawazine and
Gnaoua names are English in the row and French in the source label; "Al Jabel" in one Experience Oman label
follows that page's own spelling.

## Maintenance

- Change a date, status or source: edit the row in `site/calendar.json`, open the source page first and set its
  `checkedOn`; set the file's `checkedOn` and `modifiedAt`. A changed English name or label must be changed in
  all 15 languages in the same edit (no machine translation; follow the wording of the language's guides).
- Change an entry rule: edit the country's entry guide first (skills `menavela-write-english` onward), then the
  row in `site/entry-table.json` including the 14 `yours` lines and their `checkedOn` and `sources`.
- New year: add the 2028 rows when official lists appear; keep the status policy above.
- Checks: `cd site && python3 generate.py --origin https://menavela.com && python3 ../tools/validate.py --origin
  https://menavela.com` (calendar sources, labels in all languages, entry rows per public country, numbers in
  translated cells) and `python3 -m unittest discover -s tools -p 'test_*.py'` (`tools/test_calendar_sources.py`
  covers the calendar, entry and 12Go rules).
- The calendar and entry pages exist only when a country is public. To read them before launch, build a scratch
  copy with the countries set to `public` in `site/country-policy.json` and dummy IDs in `site/partners.json`;
  never commit that copy.
