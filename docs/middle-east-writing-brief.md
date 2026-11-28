# Middle East month guide: writing brief (2026-11-28)

> Superseded on two points (2026-11-29, see `docs/editions/middle-east.md`): Ramadan 2027 is now "expected to begin on
> or around 8 February 2027" for all six countries (not 7 February for five), and `oman-trip-cost` and
> `morocco-trip-cost` now have a `costSummary`. The text below is kept as written on 2026-11-28.

You write ONE guide: `content/middle-east/en/where-to-go-in-the-middle-east-<month>.json`, English only. It
answers "where should I go in the Middle East and North Africa in <Month>, and where not?" for MenaVela's six
countries: the UAE, Oman, Jordan, Egypt, Morocco and Turkey. Another agent fact-checks it afterwards, so record
honestly what you could and could not verify.

## Read first

1. `CLAUDE.md` (Non-negotiables) and `docs/english-edition-rules.md`: sections 1-6, 9-12, 14, 15 and 16. Where
   section 16 says `asia`, read `middle-east`.
2. `docs/middle-east-plan.md`: section 3 has your month's row (what to recommend, what to steer away from, and
   the guide each claim rests on) and the travel advice you must respect.
3. Your material, for all six countries: `content/<country>/en/best-time-<country>.json` and
   `festivals-and-events-<country>.json` in full; `health-and-safety-<country>.json` (the section on where
   governments draw the lines); `<country>-trip-cost.json` (answer box); the `season` field and the opening of
   each destination guide you name.
4. Shape only, never facts: two AsiaVela month guides,
   `/home/user/mononippon/asiavela/content/asia/en/where-to-go-in-asia-april.json` and `...-august.json`
   (read-only; never write under `/home/user/mononippon`).

## Ownership

- You own your guide's JSON file, your photos (through the tool) and your notes in
  `.work/research/middle-east/<month>.md`. Do not edit `registry.json`, `country.json`, any country guide,
  anything under `site/` except through `tools/photos.py`, or another month's file.
- If `content/middle-east/registry.json` does not exist yet, stop and tell the coordinator: the checks need it.
- Do not commit or push. Do not set `review.status` to `published` and do not set `factCheckedOn`.
- If a country guide looks wrong, do not correct it and do not copy the doubtful fact: report it.

## The JSON file

Every field below is required unless marked optional.

| Field | Rule |
|---|---|
| `slug` | `where-to-go-in-the-middle-east-<month>` (lower-case English month) |
| `region` | `""` |
| `name` | "Where to go in the Middle East in <Month>" |
| `kind` | `"planning"` |
| `title` | at most 75 characters: "Where to go in the Middle East in <Month>: " plus the month's two hooks |
| `description` | 50-170 characters: the countries in season, the event or holiday, what to skip |
| `intro` | one paragraph, about 80-110 words; its first sentence names the countries the month suits and the page covers the UAE, Oman, Jordan, Egypt, Morocco and Turkey |
| `answer` | the answer box, 90-130 words: where to go (bold each place once), the one or two dates that change a booking, the mid-range cost of a day where a figure exists, where not to go and the number that says why |
| `duration` | for example "One country for 7-10 days." |
| `base` | the bases of the trips you recommend, as the itineraries name them |
| `season` | one sentence: the month and what it means north and south |
| `airport` | `{iata, name, address, onward}`: the gateway of your lead trip, copied from that country's first-trip or itinerary guide; `onward` says the other trips' guides name their own airports |
| `cta` | one sentence: choose, book the scarce thing first, follow the itinerary |
| `related` | six `country/slug` strings, one per country where possible: the best-time guide, or the festival or destination guide the month turns on |
| `province` | `"Middle East and North Africa"` |
| `searchIntent` | one sentence describing the query the page answers |
| `keywords` | five or six phrases |
| `sections` | 6-8 objects `{title, paragraphs: [], bullets: [], asOf?}`; see "Structure" |
| `faqs` | five `{q, a}`; no link in `q` |
| `sources` | at least 3 with `checkedOn`; expect 20-40; `{label, url, supports, checkedOn}` |
| `publishedAt`, `modifiedAt` | the day you write, `YYYY-MM-DD` |
| `food`, `offers` | `[]` (a practical guide carries no food box, hotel box or Viator offer; no `hotelBases`) |
| `photos` | filled by `tools/photos.py approve`; at least 4 |
| `review` | `{"status": "drafted", "notes": [...]}` |

Leave out `coordinates`, `hotelBases`, `staySection`, `foodSection`, `costSummary` and `experience`.

### Structure

Length: 1,300-1,900 words of reader text (AsiaVela's run 1,850-2,450 for 24 countries; six countries need less).

1. **"<Month> at a glance"**: two sentences, then one table (a paragraph string with `|` rows): Trip | <Month>
   weather | Holidays and events | Mid-range day, per person. Then one paragraph saying where the cost figures
   come from.
2. **One section per recommended trip** (three or four; in July and August two may be all there is, and the
   guide says so). Title names the trip ("Jordan: Petra and Wadi Rum in spring"). In this order:
   the month's climate with its numbers and whose numbers they are; what the month is good for there; the
   itinerary to follow and one more guide, linked; the cost sentence; the dates that change a booking; the
   country's travel advice, once (below).
3. **Ramadan and the Eids** as a section of its own only in February, March and May; other months mention a
   moving holiday inside the country section it affects. Set `asOf` on this section.
4. **"Also possible in <Month>"**: one line of introduction, then bullets for the plan's "possible with
   conditions" places, each with its condition and a link.
5. **"Where not to go in <Month>, and why"**: one line, then bullets, each with the number or rule that makes the
   case and the months to choose instead, linked to that country's best-time guide.

Titles must not repeat a box heading and carry no links.

## Facts: where they may come from

1. **The MenaVela country guides are your first source.** A climate number, a date, a price or an opening time
   goes into the month guide only if (a) a country guide states it and its `sources` list supports it, or (b) you
   opened an official page yourself today.
2. For (a): copy the sentence's numbers exactly (no rounding, no widening: 22.6°C stays 22.6°C). Copy the source
   entry too: same `label` and `url`, the country guide's `checkedOn` kept as it is, and a `supports` line that
   lists only what you use from that page. Do not move a `checkedOn` forward unless you reopened the page.
3. For (b): read the page with `python3 tools/readpage.py URL "regex"`; `checkedOn` is today; `supports` lists
   exactly what the page states. Use the same body the country guide uses, so the series agrees with itself:
   WMO World Weather Information Service city pages (UAE, Oman, Jordan, Egypt), the Turkish State Meteorological
   Service (MGM), Morocco's Direction Générale de la Météorologie and Visit Morocco, NOAA Coral Reef Watch for the
   Red Sea. Never a weather website, a blog, a tour operator's "best time" page or a booking site.
4. A month the country guide does not quantify (plan, section 5: February in Jordan, most months in Morocco,
   eight months in the Egypt and Turkey tables) gets either the guide's own wording without a number, or a number
   from (b). Never interpolate between two months and never average.
5. A blocked page (403, bot wall, TLS error) is not read: do not claim it and do not get around it. Use the
   country guide's sourced wording or drop the claim, and note it in `review.notes`.
6. No invented prices, timetables, opening hours, entry rules, visits, reviews or ratings. No statement about
   crowds or price levels beyond what a country guide sources (plan, end of section 3).
7. Name whose numbers they are, once per place ("the Jordan Meteorological Department's averages give Amman
   9.5-22.6°C in April"). After that, state the fact plainly.

### Dates

- Fixed dates carry no year: "National Day on 2 December", "the sun festival on 22 February and 22 October".
- Events that move or are announced each year: give the usual timing and link the country's festivals guide,
  which holds the dates ("the Jerash Festival, usually at the end of July and the start of August").
- An announced edition may be given with its year only when the trip is built around it and the festivals guide
  states it from the organiser (at most two per guide), in a sentence that still reads correctly afterwards.
- Ramadan and the Eids are the exception to "no year", because they decide the month: write them with the year,
  in the country guides' words. "In 2027 Ramadan is expected to begin on or around 7 February"; in Turkey
  "Ramadan runs from 8 February to 8 March 2027"; Eid al-Fitr "about 9 March 2027" (Ramazan Bayramı 9-11 March);
  Eid al-Adha "about 16 May 2027" (Kurban Bayramı 16-19 May). Say once that outside Turkey the dates can move by a
  day or two with the moon. Do not merge the 7 and 8 February dates into one.
- No relative time ("this winter", "next month", "recently"), and no "checked on" or "when we checked" in the
  body: the section's `asOf` and the sources carry the date.

### Costs

- Quote a mid-range day only as `tools/theme_data.cost_row` gives it (the trip-cost guide's mid-range total,
  divided by its euro rate and its days, rounded to EUR 5), in the same sentence on every month page:
  "In Jordan, a day costs about **EUR 115 per person** mid-range, all-in, from our
  [Jordan trip-cost guide](jordan/jordan-trip-cost)." Today's figures: UAE EUR 105, Jordan EUR 115, Egypt EUR 165
  (a ten-day route with a Nile cruise), Turkey EUR 180. Recompute before you write:
  `python3 -c "import json,sys; sys.path.insert(0,'tools'); import theme_data; c=sys.argv[1]; print(theme_data.cost_row(c, json.load(open(f'content/{c}/en/{c}-trip-cost.json'))))" jordan`
- Oman and Morocco have no `costSummary` yet. If the command fails for them, quote the trip-cost guide's own
  total and days as written (Oman: OMR 275 mid-range for seven days; Morocco: MAD 11,200, about EUR 1,020, for ten
  days), derive no daily figure, leave the table cell as that total, and note it in `review.notes`.
- Say once, in section 1, what the figure covers and that only the international flight is extra, as each
  trip-cost guide states it. No other price is needed; if you quote one (a ticket that changes on the festival
  day), copy it with its source.

### Travel advice (plan, section 3)

- Recommend only places that have a MenaVela guide and that the country edition routes people to. Never: Aqaba
  as a base or a Red Sea stay in Jordan, the desert castles, Azraq or Mafraq; Sinai, Siwa or the Western Desert;
  south-eastern Turkey; Salalah, Musandam or Duqm as a lead recommendation; Western Sahara.
- Where a government advises against non-essential travel to a whole country you recommend (Germany for Jordan
  and for the UAE, Canada for Oman), say so once in that country's section, in the wording of its best-time or
  health-and-safety guide, add that governments differ, and link `<country>/health-and-safety-<country>`. Cite the
  government pages as sources with the country guide's `checkedOn`, or reread them today.
- Summer guides may mention the khareef in Dhofar only together with France's advice against the Salalah region
  and the sentence that our itineraries do not include Salalah, as `oman/best-time-oman` does.
- Plan no night driving anywhere (Jordan, Egypt, Oman). The Abu Simbel sun festival means a night in Abu Simbel.
- State each warning once, where it changes a booking. No general "stay safe" paragraph.

## Links

- Syntax `[anchor text](country/slug)`, body text only (paragraphs, bullets, FAQ answers, `answer`, `intro`,
  `cta`, `airport.onward`); never in a title, heading, FAQ question, `name` or `description`.
- At most 2 links per paragraph, bullet or answer; the same guide once per section; descriptive anchors ("our
  Jordan in 7 days itinerary", "the Egypt festivals guide"), never "here".
- Each recommended trip links its itinerary (`<country>/<country>-7-days` or `-10-days`) and one of: best-time,
  festivals, a destination guide. Each "where not to go" bullet links that country's best-time guide. Use the
  exact slugs in `content/<country>/registry.json`.
- Do not link other month guides: the hub and the generated month box do that. No external URL in the text.

## Voice

Rules sections 14 and 15: help, do not hedge; facts first; a gap is one plain sentence; no research narrative.
Write for translation (section 11): one spelling per place name, the country guide's spelling; plain numbers
(`22.6°C`, `09:00-17:00`, `EGP 1,200`); each fact in one place. Use "Turkey", "the UAE", "Ramazan Bayramı" and
the other names exactly as the country guides do. Be decisive: a month guide that calls everything "possible"
has failed; say which trip you would book.

## Forbidden

- Any number or date not covered by "Facts" above; rounded, averaged or interpolated figures.
- Food box, hotel box, `hotelBases`, Viator or other affiliate offers, affiliate pages as sources.
- A place under the advisories listed above as a recommendation.
- A photo already used in any country guide, or nearly the same as one (below).
- Sentences telling the reader to "check", "confirm" or "verify" in general; research notes or instructions in
  reader copy; private contacts.
- "Best", "cheapest", "quietest" without the sourced fact that makes it so.
- Editing a country guide, the registry, `site/` data, or setting `published` / `factCheckedOn`.

## Photos

At least 4, plan 4 or 5: one per recommended country, the first (hero) bright, natural and showing the month's
lead trip. Location must be verifiable from the Commons title, description or categories. The photo must not
contradict the month, and the caption claims a season only if the Commons date supports it.

```bash
cd /home/user/menavela
MENAVELA_SCRATCH=.work/photos python3 tools/photos.py search middle-east <slug> "query 1" "query 2"
```

Open every contact sheet (`.work/photos/middle-east/<slug>/sheet-*.jpg`). The tool compares candidates only with
`content/middle-east/photos.json`, not with the 634 photos of the country guides, so before approving run:

```bash
SLUG=<slug> MENAVELA_SCRATCH=.work/photos python3 - <<'EOF'
import glob, json, os
used = {}
for f in glob.glob('content/*/photos.json'):
    for pid, p in json.load(open(f)).items():
        used[p['sourceTitle']] = used[p.get('sourceSha1')] = f.split('/')[1] + '/' + pid
rows = json.load(open(f"{os.environ['MENAVELA_SCRATCH']}/middle-east/{os.environ['SLUG']}/candidates.json"))
for r in rows:
    hit = used.get(r['title']) or used.get(r['sha1'])
    if hit: print(f"{r['n']:>2} USED by {hit}: {r['title']}")
EOF
```

Never approve a candidate it lists. Also look at the country guide of the same place
(`site/assets/photos/<country>/<slug>-*-800.webp`) and reject a candidate that shows the same view.

```bash
MENAVELA_SCRATCH=.work/photos python3 tools/photos.py approve middle-east <slug> \
  "<n>|place|<alt text>|<caption>" "<n>|place|<alt>|<caption>" ...
```

The guide's JSON file must exist before `approve`. Then open each `site/assets/photos/middle-east/<id>-800.webp`.

## Checks before handover

```bash
cd /home/user/menavela
python3 tools/article_check.py middle-east <slug>
python3 tools/edition_lint.py middle-east
python3 tools/freshness.py --out .work/freshness && grep -n "<slug>" .work/freshness/*.md
```

- `freshness.py` lists dated sentences that have expired or expire soon; rewrite any of yours it lists so the
  sentence stays true after the date (rules, "Writing dates that do not age").

- `article_check.py`: the only error allowed on a draft is "published without review.factCheckedOn".
- `edition_lint.py`: 0 errors; fix every warning on your slug. Treat "uses the same Commons file as" and "looks
  near-identical to" as errors: replace the photo.
- A draft is not built: `generate.py` loads only `published` guides, so the normal build and validate
  (`cd site && python3 generate.py --origin https://menavela.com && python3 ../tools/validate.py --origin https://menavela.com`)
  must pass exactly as before your work (1981 pages, 0 indexable while every country is hidden). Run it once to
  prove your photos and file broke nothing.

### Local preview of the page (scratch copy; never change the status in the repository)

```bash
cd /home/user/menavela
P=.work/preview-region && rm -rf $P && mkdir -p $P
tar cf - --exclude=./site/dist content site tools | tar xf - -C $P
cd $P && python3 - <<'EOF'
import glob, json
for f in glob.glob('content/middle-east/en/*.json'):
    a = json.load(open(f)); a['review']['status'] = 'published'
    json.dump(a, open(f, 'w'), ensure_ascii=False, indent=1)
EOF
cd site && python3 generate.py --origin https://menavela.com
# read dist/en/middle-east/<slug>/index.html (table, links, photos, sources)
python3 ../tools/validate.py --origin https://menavela.com | grep middle-east
```

In the preview, validate reports these errors, which are expected while the countries are hidden and are not
yours to fix: "indexable page links to non-public country", "broken link /en/middle-east/", "broken link
/en/editorial-policy/" and "published without review.factCheckedOn". Any other line that names your slug is yours.
`.work/` is git-ignored; delete the copy when you are done.

Then reread the guide and ask: would a reader know which trip to book this month and which nights to book
first? Is every number traceable to a source that states it? Does anything contradict the country guide it
links to?

## Handover

`review.notes` lists: the country guides each section rests on; every page you opened yourself and every page
you could not open; months for which a country guide gave no number and what you did; cost figures and how they
were derived; anything in a country guide that looked wrong. Report to the coordinator: slug, result of the two
checks, word count, number of photos and sources, open items. The coordinator updates
`docs/editions/middle-east.md`.
