# Middle East edition log (region-wide month guides)

- Stage: translation-reviewed (2026-11-28), not published. 14 languages (12 guides + hub `country.json`), all `reviewed`.
  fi pl hu ro were marked `reviewed` by Yuki's decision (2026-11-28) after the harmonising agents' mark was
  blocked by the permission classifier. Next: menavela-publish only when all six countries are public.
- Branch: `claude/project-thread-x7nfjn`. The six countries stay `hidden`; site noindex.
- Articles: 12 of 12 written and reviewed. Slugs `where-to-go-in-the-middle-east-<month>` (january to december),
  `kind` planning, `region` "". Each guide: `review.status: "reviewed"`, `factCheckedOn` and `photosApprovedOn`
  2026-11-28, no offers. Registry rows stay `planned`.
- What `reviewed` does (read from the code, confirmed by the build): `generate.py` `load_country` and
  `validate.py` `check_articles` take only guides with `review.status == "published"`. A `reviewed` guide is not
  built at all: no page, no hub, no sitemap entry, no month-link boxes on the country pages, and validate skips it.
  The photo files are still copied to `dist/assets/photos/middle-east/` (96 files, linked from no page).
  `tools/article_check.py` and `tools/edition_lint.py` do check a `reviewed` guide.
- How it was produced: twelve writers (one month each) from `docs/middle-east-writing-brief.md`; twelve independent
  reviews against the country guides and the WMO data, then one side-by-side cross-check of all twelve
  (reports in `.work/region/month-review-<month>.md` and `month-crosscheck.md`, not committed; each guide's
  `review.notes` carries the summary); photos by a separate photo agent; a final pass for the Ramadan date,
  the cost totals and the review blocks.
- Photos: done, 48 (4 per guide) in `content/middle-east/photos.json`, files in `site/assets/photos/middle-east/`
  (96: 1200 px and 800 px). Every candidate was checked against the six country ledgers. May is the only month
  with the Petra Monastery.
- Checks at handover: `edition_lint.py middle-east` 12 articles, 0 errors, 0 warnings; `article_check.py` OK for all
  12; generate + validate pass (1981 pages, 0 indexable, 125 published articles, unchanged); unit tests 333 OK.
- Registry rule: a row stays `planned` through writing, review and translation; it becomes `published` only
  together with the guide's `review.status` at publishing (validate fails a `published` row whose file is missing).
- To publish (later, skill `menavela-publish`): only when all six countries are public; then set `review.status`
  and the registry rows to `published` and translation overlays to `published` in the same change.

## Decisions (2026-11-28)

- **Evergreen, except Ramadan and the Eids.** Month guides carry no year for fixed or recurring dates. The one
  exception is the dated Ramadan/Eid paragraphs ("In 2027 ..."), kept in a section with `asOf` so that the yearly
  refresh is those paragraphs only (February, March and May for 2027). Outside Turkey the dates are given as
  expected.
- **Ramadan 2027 begins "on or around 8 February 2027" in all six countries** (site-wide decision, 2026-11-29,
  replacing "the 7 February and 8 February starts are not merged"). The date is Diyanet's calculated calendar,
  official for Türkiye (8 February to 8 March); Eid al-Fitr about 9 March, Eid al-Adha about 16 May. February,
  March and May now carry one statement for the six countries, January names 8 February for Oman and Egypt.
  Canada's pages still say "on or around 7 February", so their `supports` lines keep that wording. The country
  guides get the same change in the corrections branch (worktree `menavela-fixes`); until it is merged, the
  country guides on `main` still say 7 February.
- **Unpublished until the six countries are public.** The region has no hidden state: a `published` month guide
  is indexable and fails validate while any linked country is `hidden`. So the guides stay `reviewed`
  (not built) until all six countries are public. No hidden-mode change to `site/generate.py` or
  `tools/validate.py`.
- **Photos are a separate stage.** Writers do not search for or approve photos and leave `photos` empty. One photo
  agent does all twelve guides afterwards, checking every candidate against all six country ledgers (the tool
  compares only within `middle-east`), with at least 4 per guide and none reused on the site.
- **Title wording follows the slug**: "Middle East" in `name`, `title` and the hub title; the intro names the six
  countries (UAE, Oman, Jordan, Egypt, Morocco, Turkey).

## Open items

- Similar photo subjects across months (different files, no reuse): Dubai Creek abras in January, November and
  December; Aswan feluccas in January and December; the Karnak sphinx avenue in January and November.
- Weakest photos: May, Gülhane Park; June, the Siq. Replace if better ones turn up.
- The quoted totals agree with the new `costSummary` of `oman-trip-cost` (OMR 275, seven days) and
  `morocco-trip-cost` (MAD 11,200, ten days, about EUR 1,020) in the corrections branch; if those change, the
  month guides move with them.
- Length: August and October are about 2,300 words; getting under 2,000 means dropping content (cross-check, item 13).
- May: the Morocco trip follows the ten-day itinerary with its Merzouga camp night out of season; the edition has
  no desert-free itinerary (May review).
- Monthly climate numbers are uneven across the best-time guides (plan, section 5.5).
- Advisory sentences must stay identical to the health-and-safety guides and move with them (plan, section 5.8).
- Yearly refresh: the dated Ramadan/Eid paragraphs (January, February, March, May; also June and August for the
  Hijri New Year and the Prophet's birthday).
- Commit budget: 114 new files, 10.8 MB (photos 96 files, 10.2 MB; everything else 18 files, 0.56 MB), above the
  30-file / 2 MB rule; the coordinator decides how to split it.

## Translation (2026-11-28)

- Translated per language in two halves by different agents (half A = august, december, february, may,
  november, september + country.json; half B = the other six). Then each half was read in full against the
  English by an independent checker that did not translate it (two checkers per language), then one harmoniser
  per language aligned recurring terms with the reviewed country overlays. Briefs and checker reports:
  `.work/translations/middle-east/README*.md`, `check-<lang>-<A|B>.md` (not committed; copies of the first
  round in project files `menavela/month-guide-review/`).
- Checker error rates per half: about 0.7-4.3% of strings, mostly grammar and calques; booking-relevant
  ones were fixed (per-person cost note, "one way" coach fare, Siq Trail age rule, France's "imperative reason",
  Petra winter opening hours, Ras al Jinz "every night", "a month too early").
- Cross-language patterns found by the checkers (a)-(gg) are listed in `README-harmonise.md`; three sweeps
  re-checked the late-found ones in every language (de fr it sv; nl da es no; ro hu).
- English changed during the round (same meaning made explicit, overlays updated where needed): september
  UK advice "against all travel, but only within 3 km of the Syrian border"; march Diyanet note (9-11 March is
  Ramazan Bayramı, not "the first day"); september Biennial source now `bienal.iksv.org` (read 2026-11-28:
  "19th Istanbul Biennial 18 September - 14 November 2027"); "a climb down into the tombs" (january, december);
  october "still a month too early"; february Ramadan rule "also applies inside your car"; november costs "per
  person, for two people sharing".
- Checks: translation_check 0 ERROR in all 14; translation_qa short 0; edition_lint 0 errors; article_check OK;
  generate + validate pass (0 indexable); unit tests 337 OK.
- Open: edition_lint warns that february photo 4 and june photo 3 use the same Commons files as the new
  `uae/uae-and-oman-10-days` and `turkey/turkey-14-days` (added later by the multi-country thread); one side
  must replace its photo before publishing.
## Theme guides: Ramadan and desert camps (english-reviewed, 2026-11-28)

- Branch `x-region-themes` (from `claude/project-thread-vr4kum`). Two new guides, `review.status: drafted`,
  registry rows `planned`, `kind` planning, `region` "", no offers, no food or hotel boxes:
  - `travel-during-ramadan-middle-east`: 2027 dates and Eid table for the six countries, what changes everywhere,
    one section per country (UAE, Oman, Jordan, Egypt, Morocco, Turkey), for and against; links to the six
    festivals guides. 4 photos.
  - `desert-camps-middle-east`: comparison table (Wadi Rum, Wahiba Sands, Erg Chebbi, Erg Chigaga, Liwa and the
    Dubai reserve), one section each, Egypt's White Desert and Siwa as an advisory-only section, safety and
    packing. 5 photos.
- Facts are reused from the reviewed country guides with their sources; pages the writer opened are listed in
  each guide's `review.notes`. Photos checked against every country ledger (`edition_lint` shows no new warning).
- Checks: `article_check.py` reports only the missing `factCheckedOn` (expected for `drafted`); `edition_lint.py
  middle-east` 0 errors, no warnings on the two guides; generate + validate pass (2161 pages, 0 indexable,
  unchanged, because drafted guides are not built); unit tests 337 OK. A scratch build with the two guides set
  to published rendered both pages with their table and photos (reverted).

### Open points for the verifier

- **Blind editor score not run**: the writer had no sub-agent tool. Run `menavela-review-english/briefs/editor.md`
  on both guides before review.
- **Egypt section (desert guide)**: UK and Canada except the White/Black Deserts and Siwa (named roads only;
  UK: permits and an official guide), France allows the Cairo–Farafra–El Kharga triangle with vigilance, Germany
  warns against "remote areas of the Sahara" without a defined extent. The guide states the advice and gives no
  booking advice. Decide whether to keep the section or drop it.
- **Erg Chigaga** has no reviewed country guide; no camp, price or border distance is given. A Morocco guide for
  Zagora/M'hamid would be needed before it can be recommended like the others.
- **Al Marmoom** left out (visitdubai.com: Access Denied to the page reader).
- **Legal wording (Ramadan guide)**: only Germany (Oman: forbidden to non-Muslims too) and the Jordan Tourism Board
  (prohibited) state a rule; the rest follow the advice wording. No official source on alcohol service in
  Ramadan outside Jordan; the guide says so once.
- **Morocco Eid days off** given only as "a public holiday" (no source in the edition gives the count).
- **Hub copy** in `content/middle-east/country.json` (`title`, `heading`, `intro`, `label`) still says "by month";
  it should mention the theme guides before they are published (not changed here: overlay files are being
  translated in another thread).
- **Yearly refresh**: the Ramadan guide's dated section (2027, with 2028 start) joins the month guides' list.
- Same publishing rule as the month guides: they stay unbuilt until all six countries are public.

### Independent verification and review (2026-11-28)

- Verifier: a session that did not write the two guides (skills `menavela-precheck-english`, the review steps of
  `menavela-review-english`). Branch `x-region-themes`, merged with `origin/main` first (no conflicts).
- Result: both guides pass and are `review.status: "reviewed"` with `factCheckedOn` and `photosApprovedOn`
  2026-11-28, like the month guides; registry rows stay `planned` (not built while the countries are hidden).
- Editor read (`briefs/editor.md`), done by the verifier before reading the writer's notes (no separate scoring
  agent was available, so it is not a third reader): Ramadan 7.5/10, desert camps 7/10. The findings were the
  contract list; all booking-critical and advisory items are fixed, and the open ones are listed below.
- Claims ledger `docs/precheck/middle-east/english-claims.json` (new; covers only these two guides): 108 claims,
  ok 89, general 19 (Ramadan 57: ok 47, general 10; desert camps 51: ok 42, general 9), unverifiable 0. Every
  source page was re-read on 2026-11-28 (text in `.work/precheck/middle-east/pages/`, not committed);
  `claims.py verify` found 87 of 89 quotes; the two others are in the France Jordan PDF, checked with pdftotext.
  The text was fixed before the verdicts were set, so the ledger has no `fixed` entries; the fixes are listed here
  and in each guide's `review.notes`.
- Fixes, Ramadan: the answer and the "everywhere" section no longer tell readers not to eat in public in all six
  countries (Turkey: be discreet); "may cause offence" for the UAE and Morocco attributed to the UK's advice, so
  only Germany (Oman: "untersagt" for non-Muslims too) and the Jordan Tourism Board ("prohibited") state a rule;
  the research sentence on bar hours removed; Jordan and Egypt cells of the dates table made exact; an unsourced
  "fill from the weekend before" softened; the weather lines now quote WMO February highs (three new sources);
  "on or around 8 February" in the description; Kadir Gecesi "the night of 5 March". Dates agree with the country
  guides (on or around 8 February 2027; Eid al-Fitr about 9 March; Turkey 8 February to 8 March, bayram 9-11 March).
- Fixes, desert camps: Egypt's White Desert and Siwa reduced to an advisory-only note (UK, Canada, France,
  Germany quoted exactly; no booking or route advice). Erg Chigaga reduced to one sentence ("left out"), its
  table row, section and photo removed: Canada advises against all travel within 20 km of the Algerian border, and
  the erg reaches into that band (Natural Earth 1:10m: the writer's photo point about 12 km from the line, the
  main dunes 22-25 km). Canada's 20 km line added to the Erg Chebbi section; France's Aqaba reason added as in
  `jordan/wadi-rum`; TourRadar "from USD 274".
- Photos: 9 checked on Commons (licence, author, SHA-1, templates, location), none reused in any `photos.json`;
  `desert-camps-middle-east-4` (Erg Chigaga) removed with its files, so the desert guide has 4 photos.
- Checks: `article_check.py` OK for both; `edition_lint.py middle-east` 0 errors (the 4 warnings are the
  February and June month guides' photo reuse, see below); `claims.py check` passes for the two guides.

### Open points after the review

- **Merzouga and Canada's 20 km line (for Yuki, affects the Morocco edition).** Measured on Natural Earth 1:10m,
  Merzouga is about 17 km and the high dunes of Erg Chebbi about 12-15 km from the Algerian border, inside the band
  where Canada advises against all travel. The Morocco edition log says no route enters these areas, and
  `morocco/merzouga-and-the-sahara` and the itineraries send readers there. Natural Earth is not an official
  source and Canada gives no map in its text; the desert guide now states Canada's line next to Erg Chebbi and
  asks readers to check their camp against their government's map. Decide whether the Morocco guides need the
  same sentence or a stronger change.
- KAYAK (Wahiba camps) and TourRadar (Fes-Marrakech tour) are aggregators; kept as dated snapshots, as the Oman
  and Morocco editions do.
- No Al Marmoom (visitdubai.com blocks the page reader); no Morocco Eid day count (no source).
- Month guides, found by the lint: `where-to-go-in-the-middle-east-february-4` reuses the Commons file of
  `uae/uae-and-oman-10-days-4`, and `where-to-go-in-the-middle-east-june-3` that of `turkey/turkey-14-days-1`.
- Hub copy in `content/middle-east/country.json` still says "by month" only; not changed here (translation thread).


## Translation precheck of the batch-2 guides, round 2 (2026-11-28)

Independent checkers who translated none of the strings; statuses stay `translated` (review is a separate stage).

- pt cs hu ro (precheck, x-pc2-c 396aac84): precheck of travel-during-ramadan-middle-east and desert-camps-middle-east, pt cs hu ro (~300 paths/lang; month guides not touched). Fixes: hu 3 (France "formally": "hivatalosan" -> "nyomatékosan" in desert sections[5].p1 and sources[41]; Ramadan faqs[1].a Ön form). Dates and advisories correct. Open: pt/ro descriptions shorten "on or around" to "around". Sample seed 1128241 (71): 0/71 after fixes.
- nl da no fi pl (precheck, x-pc2-b 2104fce5): precheck of the two theme guides, nl da no fi pl (month guides untouched): full read plus sample (seed 6203, 71/lang). 20 fixes (Ramadan fi 4, pl 2, no 2, nl 2; desert fi 2, pl 6, no 1). Advice-critical: fi France "formally" virallisesti -> ehdottomasti. Also pl licensed -> approved operators, no labour act name, Sheikh Zayed forms, fi "expected" restored, fi bayram dates, pl case errors.
- de fr it es sv (precheck, x-pc2-a 93a9e1a3): precheck of the two theme guides, de fr it es sv (month guides untouched): samples 30 rows/lang (seeds 91128221–91128225). 12 fixes (de 3, fr 4, es 4, sv 3). Booking-relevant: camp arrival "by midday" had become "around midday" in fr/es/sv; sv Laylat al-Qadr date ("natten den 5 mars 2027"). Also de description articles, es "a primera hora de la noche"/"segundo semestre", fr 24-hour times, camp access roads (de, fr).

## Merzouga decision: Erg Chebbi kept with a clear border warning (Yuki, 2026-11-28)

Branch `x-merzouga` (from main 3d5fbd35). desert-camps-middle-east keeps Erg Chebbi and now says plainly, in the
answer and in sections[3].paragraphs[2], that Merzouga village (about 17 km from the border in a straight line on a
map, our Natural Earth 1:10m measurement; high dunes about 12-15 km) and its camps lie inside the 20 km band where
Canada advises against all travel, gives Germany's wording, and sends the reader to their own government's advice
and their travel insurance. The Erg Chigaga exclusion is made consistent: Chigaga also reaches into the band and has
no guide of ours, so it stays out; Erg Chebbi is kept with the warning. In the month guides that recommend the
Morocco desert (january, february, march, april, may, october, november, december) the vague "near the border, check
your camp's location" sentence is replaced by the same Canada 20 km sentence; june-september (no desert in season)
are unchanged. february and march sources (Canada) now name the 20 km line. Ledger entries for the desert-camps
changes added (`claims.py check middle-east desert-camps-middle-east`: 0 problems; the month guides' pre-existing
"not in the ledger" error is unchanged). Overlays refreshed in all 14 languages; statuses left as they were (the
changed strings in `reviewed` overlays still need a translation review read).

**Precheck of the Merzouga change (independent checker, branch `x-merzouga`, on edc4d58a).** English: the
desert-camps answer and sections[3].paragraphs[2] and the eight month-guide sentences checked against travel.gc.ca
Morocco (last updated 26 May 2026) and the Auswärtiges Amt Morocco page (read 2026-11-29): wording exact; the
february/march sources (Canada) "avoid all travel within 20 km of the border with Algeria" is on the page. The Erg
Chigaga exclusion is consistent with review note 9. No English change. `claims.py check middle-east
desert-camps-middle-east`: 0 problems (the month guides' "not in the ledger" error is pre-existing). Translations:
every changed string read in all 14 languages. Fixes: sv, nl, no, pl "other governments differ" rendered as "draw
their borders differently" -> "give other advice" (all month-guide sentences and desert-camps sections[3].paragraphs[2];
april's closing "each government's line" too); hu "máshol húzzák meg a határt" -> "mást tanácsolnak"; de
desert-camps Erg Chigaga made masculine (der/er, as "der Erg Chebbi"); cs desert-camps answer relative clause; nl,
fi, hu desert-camps sections[3].paragraphs[2] subject "Germany" made explicit. translation_numbers: 0 patches;
translation_check middle-east: 0 ERROR in all 14 languages. **Statuses:** the eight month guides changed by edc4d58a
(january, february, march, april, may, october, november, december) go back from `reviewed` to `translated` in all
14 languages (112 overlays); desert-camps-middle-east was already `translated`. The translation review must re-read
the changed strings before they are marked reviewed again.

### Translation review of the batch-2 guides (2026-11-29)

Translation review, de fr it es sv nl da (x-rv-me-a 64d2935c): independent reviewer who neither translated nor prechecked these overlays. Scope: the 10 overlays per language still `translated` (desert-camps, Ramadan, and the january–may and october–december month guides). Residual sample seed 2911290, 150 long strings from the in-scope files, the same rows in all seven languages: de 0, fr 4, it 2, es 2, sv 0, nl 0, da 3 rows with a real error, 0 booking-critical; all accepted. Patterns fixed in every in-scope file: fr/it/es "covers the bases" read as "the essentials/basics" (18 strings); da "sætter pris på" (= appreciates) for "prices" → "prissætter" (9 strings). The Merzouga 20 km sentences were re-read in all seven languages. translation_check: 0 ERROR; translation_numbers: 0 patches; build and validate pass (0 indexable). 70 overlays marked `reviewed`. Open: the same two patterns remain in the already-reviewed fr/it/es august and da june, july and august overlays.

**Translation review, no fi pl pt cs hu ro (x-rv-me-b, cff58f9d, 2026-11-29).** Independent reviewer that neither translated nor prechecked these overlays. Scope: the 10 overlays still `translated` (desert-camps, ramadan, and the january, february, march, april, may, october, november and december month guides); june to september stayed `reviewed`. Residual samples of 150 long strings per language, seeds the prechecker did not use: no 291136 2/150 (1 booking-critical), fi 291143 1/150 (0), pl 291150 0/150, pt 291157 2/150 (1), cs 291164 1/150 (1), hu 291171 1/150 (0), ro 291178 0/150. All pass. 41 strings fixed. Booking-relevant: desert-camps Wadi Rum "by midday" had become "around midday" in cs and pt; no Kadir Gecesi "natt til 5. mars" (the night before) is now "kvelden og natten 5. mars 2027"; hu France–Aqaba "nyomós ok nélkül ellenzi" is now "nem javasolja …, kivéve, ha arra halaszthatatlan ok van" (also in sources[10]). Also: pt "road trip" is now "viagem de carro"; fi "rikkoa paasto" is now "päättää paasto"; no january description word order. For consistency, "other governments differ" in cs, pt and ro (27 strings) now says "give other advice", as sv nl no pl hu already did. Checks: translation_check 0 ERROR, translation_numbers 0 patches, generate and validate pass (2251 pages, 0 indexable). The 10 in-scope overlays in each language are marked `reviewed` (70 files). Open, cosmetic: pl "w Muscat" left undeclined; no "id"/"eid" spelling.

## Post-review sweep (2026-11-29)

Claude fixed translation errors that the batch-2 reviewers found in already-reviewed overlays (branch `x-sweep-reviewed`, applied with `tools/patch_strings.py list`, each checked against the English; no English and no review status changed). 11 strings (da 2, es 2, fr 2, it 2, no 1, pl 2): fr it es where-to-go-in-the-middle-east-june and -august: "the [Hurghada guide] covers the bases" had become "the basics" ("l'essentiel", "le basi", "las bases") -> the places to stay, worded as in the other month guides; da june and july "sætter pris på" (appreciates) -> "prissætter" for "prices"; pl desert-camps-middle-east France "imperative reason" -> "ważnego, nieodzownego powodu"; no "turkist" -> "turkis". translation_check 0 ERROR; generate + validate pass, 0 indexable.


## Batch 3: travel-with-kids-middle-east (English drafted, 2026-11-28)

- Branch `x-batch3-write` (from `origin/main` 427710e5). New guide `review.status: drafted`, registry row `planned`,
  `kind` planning, `region` "", no offers, no food or hotel boxes, no coordinates. Writer: Claude; the verifier must be
  another agent.
- `travel-with-kids-middle-east`: which country suits which family (table), passports, consent letters and custody
  rules for all six countries, children's prices at the main sights (table), season and heat, cars, taxis and car seats,
  beaches, wadis and boats, vaccines, animals and camels (MERS), desert nights (Wadi Rum, Wahiba, the Dubai reserve;
  Merzouga with Canada's 20 km warning; Erg Chigaga, the White Desert and Siwa left out), and the UK/Canada/Germany/France
  lines for the six countries (table). Five new photos (Giza, Wadi Rum, Perge, the Siq, the Giza plateau).
- Codex's notes (`origin/codex/research-batch2:docs/research/travel-with-kids-middle-east.md`) were leads only; the
  writer opened the pages listed in the guide's `review.notes`.

### Open points for the verifier

- **cdc.gov blocked** (Access Denied): no CDC advice is used; heat and sun rest on GOV.UK Oman health and the
  Auswärtiges Amt Oman page.
- **Advisory table** condenses the six health-and-safety guides; France's Turkey line (immediate Syrian and Iraqi border
  areas formally; seven provinces except for an imperative reason) is new from the security page of 15 September 2026.
  Wadi Rum: France's "Aqaba and its surroundings" is not repeated here (desert-camps has it).
- **Perge age wording**: page "Children ages 0-8" (non-Turkish) vs the Turkey guides' "under 8"; settle one wording.
- Editorial cells in the first table ("why children like it", "what to plan around") and the intro's general statements
  carry no source; check the tone.
- No train child fares (TCDD shell page, ONCF 503 for Codex), no stroller, nappy or family-room advice (no source).
- No blind editor score; no claims ledger entries; hub copy in `country.json` still says "by month".

### Verification of travel-with-kids-middle-east (2026-11-29)

- Stage for this guide: **english-reviewed** (`review.status: "reviewed"`, `factCheckedOn` and `photosApprovedOn`
  2026-11-29; registry row stays `planned`, as `desert-camps-middle-east`). Branch `x-batch3-verify` from 0fb2191c.
  Verifier: Claude, a session that did not write the guide.
- All sources re-read on 2026-11-29 (cdc.gov not tried: Access Denied, not got around). Ledger: 60 live claims (ok 50,
  general 10, unverifiable 0), 13 resolved (fixed 10, softened 2, removed 1); every `ok` quote found again on its page.
  `claims.py check middle-east travel-with-kids-middle-east`: 0 problems (the month guides' "not in ledger" error is
  older and untouched).
- Open points settled: Grand Egyptian Museum prices dropped (press only; the timed-ticket rule now cites tickets.gem.eg);
  Perge written "under 8" as in the reviewed Turkey edition (page: "Children ages 0-8 - Non-Turkish Citizens"); the
  first table's editorial cells kept, the unsourced "welcome in restaurants late in the evening" removed; Wadi Rum now
  carries France's Aqaba line (wording of `desert-camps-middle-east`); Merzouga aligned with
  `morocco/health-and-safety-morocco` (Canada's 20 km band, check the camp's location); Erg Chigaga, the White Desert and
  Siwa stay out (Canada: all travel west of the Giza-Luxor-Aswan-Abu Simbel road).
- Advisory table checked cell by cell against UK, Canada, Germany (Stand 29.11.2026) and France pages and completed
  (Canada Jordan Zarqa/Mafraq, Canada and UK Western Sahara, Germany Egypt Israeli border, France Egypt triangle).
  Other fixes: Canada's Jordan travel-hold and mother-and-child exit lines; Oman-only figures no longer stated for the
  whole Gulf; Egypt fresh-water line as Canada words it; Dubai reserve sourced (ddcr.org).
- Photos: 5 viewed, Commons licences/SHA-1 match, no warning templates, unique site-wide. No offers or boxes.
- Editor read (verifier; no separate worker could be started): 7.5/10 before, 8/10 after, closed by checklist.
- For the next review of the Egypt guides (`day-trips-from-cairo` and others): they quote GEM EGP 1,830 / 920 from
  Egyptian Streets; this guide dropped those numbers under Yuki's rule.


## Translation precheck of the batch-3 guides (2026-11-29)

Eight precheck agents, none of them a translator of these overlays, each took one or two languages of `oman/day-trips-from-muscat` and `middle-east/travel-with-kids-middle-east` (translations: x-b3-tr-a de-da, x-b3-tr-b no-ro). All 14 languages pass. Statuses stay `translated`; the independent translation review (menavela-review-translation, by a different agent, seeds other than 29120101-29120114) is still to do. Cross-language patterns found: "by 07:00" / "back by 13:00" read as "at"; the heading "Where governments draw the lines" read as national borders; the Mujib 18+ "without them" read as without the children; Norwegian "livvakt" (bodyguard) for lifeguard.

- Translation precheck, de fr, day-trips-from-muscat (oman) and travel-with-kids-middle-east (middle-east), 2026-11-29, branch x-b3-pc-1 (from x-b3-tr-a), commit 0f3953b6. Full independent fidelity review of every string (91 + 81 per language, sources excluded). de: 6 real errors fixed (1 booking-critical: Nizwa market "by 07:00" had lost "by"). fr: 4 real errors fixed (1 booking-critical: the same "by 07:00"). Other fixes: "back by 13:00", the middle-east heading "Where governments draw the lines" rendered as borders or limits (de, fr) and "Linien" for the governments' positions (de), plus 2 grammar fixes. Residual samples are the whole population, 83 long strings per language (pass bar scaled to at most 2 real errors and at most 1 booking-critical). de seed 29120101: 2 real errors, 0 booking-critical, PASS. fr seed 29120102: 1 real error, 0 booking-critical, PASS. All sample errors fixed. Advisory strength, child ages and age limits, per-person and per-child prices and consent-letter and passport rules verified in both languages. translation_check 0 ERROR, translation_numbers clean, build and validate pass with 0 indexable. Statuses stay translated. Open: fr keywords[5] "autorisation de sortie du territoire" names a France-specific form; left for the reviewer.

- Translation precheck, batch 3 (day-trips-from-muscat, travel-with-kids-middle-east), it and es, 2026-11-29: independent full fidelity review of every string by a prechecker who did not translate (Oman 163 strings, Middle East 189 strings per language). it: 9 real errors fixed (2 booking-critical: "by 07:00" and "back by 13:00" rendered as "at"); es: 7 real errors fixed (2 booking-critical, same two sentences). Other fixes: the ambiguous "without them" in the Mujib 18+ sentence, the Mutrah "on foot" calque, the SeaOman meeting point (es), "working seat belts" (es), the related-minors wording (it). Advisory strengths, age limits, per-person/per-child prices and the consent-letter rules were checked and correct. Residual samples (all 83 long strings of the two guides per language, other slugs skipped): it seed 29120103, 0/83 real, 0 booking-critical, PASS; es seed 29120104, 0/83 real, 0 booking-critical, PASS. translation_check 0 errors, translation_numbers 0 changes, validate pass (0 indexable). Statuses stay translated. Commit 5282effc on x-b3-pc-2.

- Translation precheck, sv and nl, batch 3 (day-trips-from-muscat, travel-with-kids-middle-east), 2026-11-29, on x-b3-pc-3 (6196d354). Full independent fidelity review of every string (163 + 189 per language): sv 10 fixes (1 booking-critical: "be there by 07:00" had lost "by"; plus generic "sinkholet" → "slukhålet", "ribbströmmar" → "ripströmmar", "related children" misread, the section title "where governments draw the lines" rendered as borders, one ungrammatical table cell); nl 11 fixes (1 booking-critical: the same "by 07:00"; plus Canada "avoid approaching the Yemeni border" made stronger, "French readers should check" weakened to "kunnen", the lines/borders title, "tourist child" mistranslated, "vermijd … te rijden" grammar twice, English "Turtle Viewing" label twice, a dropped "from a hotel" in the description). Residual samples restricted to the two guides (all 83 long strings per language): sv seed 29120105, 2 real errors, 0 booking-critical, PASS; nl seed 29120106, 2 real errors, 0 booking-critical, PASS; all fixed. translation_check 0 errors, translation_numbers nothing to change, build and validate pass (0 indexable). Statuses stay translated. Open: English "Turtle Viewing" source labels remain in seven reviewed nl Oman guides.

- Translation precheck, da, new guides day-trips-from-muscat (oman) and travel-with-kids-middle-east (middle-east), 2026-11-29, branch x-b3-pc-4 (commit 1949e7d): independent full fidelity review of every string against the English. Fixes: day-trips-from-muscat 10 string patches (1 booking-critical: "by 07:00" lost "senest"; 1 English source title; the bare loanword "sinkhole" replaced by "synkehullet" in 5 strings); travel-with-kids-middle-east 4 (1 booking-critical: Canada's Libya zone "50 km fra" made "inden for 50 km af"; section title "trækker grænserne" (lines read as national borders) made "Hvilke områder regeringerne fraråder"; "hedeslag" for heat exhaustion made "varmeudmattelse" twice). Residual sample seed 29120107 (all long strings: 43 + 40): 0 real / 0 booking-critical, PASS. translation_check 0 errors; build and validate pass, 0 indexable. Statuses stay `translated`.

- Batch 3 translation precheck, no and fi (2026-11-29, branch x-b3-pc-5, commit b3c612c6). Independent full fidelity review of every string of `day-trips-from-muscat` and `travel-with-kids-middle-east` against the English, by an agent that did not translate them. no: 24 strings fixed (0 booking-critical). Pattern: "livvakt" (bodyguard) used for lifeguard, now "livredder"; also heatstroke vs heat exhaustion, vaccination wording, the cost-table "car line", name consistency in source labels. fi: 23 strings fixed (4 booking-critical): SeaOman's "should be booked 15 hours ahead" had become "worth booking"; the child boat price plus permit is now clearly per child; "children with a Jordanian passport" had become "travelling on a Jordanian passport" (2 strings plus the source). Also the advisory table rewritten from "X vastaan" to "kehottaa (virallisesti/painokkaasti) välttämään", and grammar in the answer and FAQs. Residual sample seeds 29120108 and 29120109: all 83 long strings per language. no 0/83, fi 0/83 real errors, 0 booking-critical: PASS. `translation_check.py` 0 errors; build and validate pass (0 indexable). Statuses stay `translated`.

- Translation precheck, batch 3, pl and pt (2026-11-29, branch x-b3-pc-6, commit 04e667e). Guides: oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east. Full independent fidelity review of every string, sources included (91 + 81 strings per language). pl: 5 real errors fixed, 1 booking-critical: Mujib 18+ sentence "bez nich" was ambiguous, now "bez tych szlaków". The other fixes: Wadi Shab "170 km dalej" now "170 km od lotniska"; "otwarte stanowiska" now "miejsca pod gołym niebem" (2 strings); one grammar fix. pt: 4 real errors fixed, 0 booking-critical: description had dropped "snorkelling boat"; "uma noite" now "um fim de tarde" for the Dubai desert evening (2 strings); source "normalmente os pais" now "o pai". Residual samples restricted to these two guides (all 83 long strings per language): pl seed 29120110, 0/83 after fixes, PASS; pt seed 29120111, 1 minor grammar fixed/83, 0 booking-critical, PASS. translation_check 0 errors; translation_numbers 0; build and validate pass, 0 indexable. Statuses stay translated.

- Translation precheck, batch 3 (cs, hu), 2026-11-29: `oman/day-trips-from-muscat` and `middle-east/travel-with-kids-middle-east`. Every string was read against the English (163 + 189 per language, sources included). cs: 12 fixes (1 booking-critical: Mujib 18+ "bez nich" read as "without the children", now "bez těchto tras"; Grand Egyptian Museum / Giza plateau names aligned with the Egypt edition; Canada "within 50 km" of the Libyan border). hu: 19 fixes (2 booking-critical: Jordan father's letter "kéri" → "kötelező"; the same Mujib ambiguity; Daymaniyat "kikötni" → "partra szállni"; UV "felhőben" → "felhős időben"; grammar; museum and Perge names aligned). Residual samples of every long string of the two guides: cs seed 29120112, 83 strings, 0 errors, PASS; hu seed 29120113, 83 strings, 0 errors, PASS. The full review and the sample were read by the same precheck agent, not a separate worker. Statuses stay `translated`. Commit f740b2ab on x-b3-pc-7.

- Translation precheck, ro, day-trips-from-muscat (oman) and travel-with-kids-middle-east (middle-east), 2026-11-29, branch x-b3-pc-8 (a6a0edb7): an independent full fidelity review of all 352 strings (163 + 189). Fixes: day-trips 7 (including 1 booking-critical timing pair: 'by about 07:00' had become 'around 07:00' in `answer` and `faqs[0].a`; marina rendered as 'port'; plural 'walilor'; 'petrol not priced'; German 'Stand' left in); kids guide 21 (2 meaning: France's Aqaba 'line' as a table row, a calque on 'left out'; 19 consistency: 'formal nerecomandat' for France's 'formally', UK FCDO label names, 'Stand' to 'Situația la'). Advisory strength, age limits, per-child prices and consent rules were all correct. Residual sample seed 29120114 (oman 43/43 and middle-east 40/40 long strings): 0 real, 0 booking-critical after fixes, PASS. translation_check 0 errors, build and validate pass (0 indexable). Statuses stay `translated`.


## Translation review of the batch-3 guides (2026-11-29)

Seven reviewers (menavela-review-translation), none of whom translated or prechecked these overlays, each proofread two languages of `oman/day-trips-from-muscat` and `middle-east/travel-with-kids-middle-east` string by string, seeds 29120201-29120214. All 14 languages pass, and all 28 overlays are now `reviewed`. Cross-language findings, now fixed everywhere: Canada's Egypt zone "within 50 km of the Libyan border" read as "50 km from" (it es sv nl no pt ro); the Mujib 18+ "without them" still ambiguous after the precheck (de fr sv da no ro); SeaOman's "should be booked 15 hours ahead" weakened to "worth booking" (es hu); German "Stand" left in source notes (no es hu); fi had merged France's two Jordan advice levels. Statuses: every oman and middle-east overlay in all 14 languages is `reviewed`.

- Translation review, de and it, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-1 (1cb7d2fc), by a reviewer who neither translated nor prechecked these overlays; every string read against the English. de: 6 fixes, 2 booking-critical (the Dead Sea "ohne sie" ambiguity, now "ohne diese Wanderwege"; Canada's Egypt cell, now "ein Streifen von 50 km entlang der libyschen Grenze"); others: an intro subject clash, "sich im Toten Meer treiben lassen", two English source labels. it: 7 fixes, 1 booking-critical (Canada's Egypt cell, now "entro 50 km dal confine libico"); others: the description's dropped "boat" (149 → 158 characters), the Daymaniyat "stranieri" scope, the section title now "Cosa sconsigliano i governi", a comparative, two English source labels. Residual samples (all 83 long strings per language): de seed 29120201, 2 real, 1 booking-critical, PASS; it seed 29120202, 1 real, 1 booking-critical, PASS; all fixed. translation_check 0 ERROR, build and validate pass (0 indexable). All four overlays marked reviewed.

- Translation review, fr and es, batch 3 (day-trips-from-muscat, travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-2 (e63e9257). An independent reviewer, who neither translated nor prechecked these overlays, read every string against the English. fr: 6 fixes (1 booking-critical: the Mujib 18+ "sans eux" was ambiguous, now "sans ces sentiers"; also the description's dropped "boat", "doivent" for "should", the France-specific keyword "autorisation de sortie du territoire", and two English source labels). es: 14 fixes (2 booking-critical: SeaOman's "should be booked 15 hours ahead" had become "conviene", now "debe reservarse"; Canada's Egypt cell "50 km de la frontera libia" now "a menos de 50 km"; also the "límites" heading, the German "Stand" in 6 source notes, the descriptions' dropped "boat" and "de viaje", "deben" → "deberían", two English source labels). Residual samples of all 83 long strings per language: fr seed 29120203 0/83, es seed 29120204 1/83 (fixed), 0 booking-critical, both PASS. translation_check 0 errors, build and validate pass (0 indexable). Statuses set to reviewed for fr and es on both guides.

- Translation review, sv and da, batch 3 (`oman/day-trips-from-muscat`, `middle-east/travel-with-kids-middle-east`), 2026-11-29, branch x-b3-rv-3 (c9d62d72), by an agent that neither translated nor prechecked these overlays. Full native-speaker proofread of every string against the English (163 + 189 per language). sv: 7 fixes, 2 booking-critical: the Mujib 18+ "utan dem" was ambiguous, now "utan de lederna", and Canada's Egypt zone "50 km från" now "inom 50 km från gränsen mot Libyen"; others: "back by 13:00", "Sinkhole" as a common noun twice, a grammar fix, flash floods. da: 9 fixes, 1 booking-critical: the same Mujib "uden dem", now "uden disse ruter"; others: "fredag morgen" restored, "a day that fits both" warnings, "back by 13:00" twice, the description lengthened from 143 to 157 characters, "turistbarn", "bør bookes", "to stop ved revene … hver". Residual samples (all 83 long strings per language): sv seed 29120205, 1 real error, 0 booking-critical, PASS; da seed 29120206, 2 real errors, 0 booking-critical, PASS; all fixed. translation_check 0 ERROR; build and validate pass, 0 indexable. Statuses: sv and da set to `reviewed` for both guides.

- Translation review, nl and no, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-4, commit bdc97ba1. An independent reviewer, who neither translated nor prechecked these overlays, proofread every string against the English. nl: 6 strings fixed (1 booking-critical: Canada's Egypt zone "50 km van" made "binnen 50 km van" the Libyan border; also "back by 13:00" read as "at" twice, the "autoregel" calque, "Niet op je gemak" for "not comfortably", and the Jordan travel-hold "from leaving"). no: 8 strings fixed (2 booking-critical: the Mujib 18+ "uten dem" made "uten disse stiene", and the same Canada 50 km zone; also German "Stand" made "Per" in 6 source notes and one label made consistent). Residual samples restricted to the two guides, covering all 83 long strings per language: nl seed 29120207 0/83 PASS; no seed 29120208 0/83 PASS. translation_check 0 errors, translation_numbers 0 changes, build and validate pass (0 indexable). Both overlays marked `reviewed` in nl and no.

- Translation review, fi and pl, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-5 (commit 0da5594e), by a reviewer who neither translated nor prechecked them: every string was read against the English (163 + 189 per language). fi: 3 fixes, 1 booking-critical: France's Jordan cell in the government-advice table had merged "formally against the Syrian and Iraqi borders" with the "except for an imperative reason" areas (Aqaba included); it is split again, and the other 12 languages were checked and already correct. Also the car column in the cost note and the "Overnight trip" source label. pl: 6 fixes, 0 booking-critical: "a couple of hours" twice, the car column, the per-child boat price wording, and the English "Foreign Office" in two source labels. Residual samples (all 83 long strings per language): fi seed 29120209, 2 real, 1 booking-critical, PASS; pl seed 29120210, 2 real, 0 booking-critical, PASS. translation_check 0 errors, build and validate pass (0 indexable). fi and pl overlays of both guides marked reviewed.

- Translation review, pt and cs, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-6 (commit 95be92ba), by a reviewer who neither translated nor prechecked these overlays; a full read of every string against the English (sources, photos and keywords included). pt: 8 strings fixed, 1 booking-critical: Canada's Egypt cell "50 km da fronteira com a Líbia" ("at 50 km") now "num raio de 50 km"; others: "Grande Museu Egípcio" aligned with the pt Egypt edition (3 strings), the kids description gained "nos monumentos", "avisa para" → "alerta para" (2), "paga" → "pague". cs: 4 strings fixed, 0 booking-critical: both descriptions had dropped a clause and were under 150 characters (now 157 and 159); "a couple of hours" as "několik hodin" now "zhruba dvě hodiny" (2). Residual samples (all 83 long strings per language): pt seed 29120211, 0/83, PASS; cs seed 29120212, 0/83, PASS. translation_check 0 errors, build and validate pass (0 indexable). All four overlays marked reviewed.

- Translation review, hu and ro, batch 3 (oman/day-trips-from-muscat, middle-east/travel-with-kids-middle-east), 2026-11-29, branch x-b3-rv-7 (b89e4f21), by a reviewer who neither translated nor prechecked these overlays. Every string was proofread against the English. hu: 11 fixes (1 booking-critical: SeaOman "should be booked at least 15 hours ahead" had become "érdemes", now "le kell foglalni"; German "Stand" translated in 6 sources; the insurance sentence in sections[8].paragraphs[0] clarified; 3 source labels aligned). ro: 6 fixes (2 booking-critical: Canada's Egypt cell "50 km de la" now "o rază de 50 km de granița cu Libia"; the Mujib 18+ "fără ele" now "fără aceste trasee"; "at short notice" calque "cu puțin timp înainte" now "fără preaviz" / "cu preaviz scurt" in 4 strings). Residual samples, all 83 long strings per language: hu seed 29120213 0/83, ro seed 29120214 0/83, 0 booking-critical, PASS. Statuses set to `reviewed` for hu and ro (4 files). translation_check 0 ERROR; build and validate pass, 0 indexable.
## 2026-11-29 Codex audit fixes (PR #43)

- English fixed from Codex's report-only audit (branch codex/audit @ 7ee540fb): see PR #43 for the list (Türkiye 2027 ticket tariff, Nile cruise and Wadi Rum offers, Egypt visa/digital visa/passport validity, Menkaure rotation, Giza 07:00 or 08:00, Jordan Pass 2 vs 3 nights, residence report, Western Desert exceptions, moved sources). English independently prechecked.
- Overlays: only the changed strings refreshed in 14 languages (translation_batch extract --since 3393b67f), applied on top of PR #40, independently prechecked by agents that did not translate (every changed string read; booking-critical fix: "the pass site" read as passport site in de da sv no fi pl cs pt). translation_check 0 errors; overlays that were reviewed on main marked reviewed again.

## Gulf themes — English writer draft (29 November 2026)

- Branch `codex/gulf-multi-country`, stage `english-drafted`, two guides: `gulf-stopovers-compared` and `visas-for-a-gulf-trip`. Content commit `183287954def0bdee1401cdfdca2aeea56be9915`. The PR head includes the handoff.
- The nationwide travel advisories rule out the proposed Dubai–Doha–Bahrain itinerary. Yuki's 10:44 JST instruction also sets aside the Saudi–Bahrain and Saudi–Jordan routes. No route-map or transfer recommendation is included.
- 89 new ledger entries, 57 sourced. Seed `29112658`: 39 of 40 quotes in the direct text reader and one confirmed on the full official page. Eight visually reviewed photos.
- The [writer handoff](../runbooks/gulf-multi-country-handoff-english.md) records the independent scores, verification, unsettled visa questions, per-article check exceptions and acceptance priorities. The [plan](../gulf-multi-country-plan.md) and [advisory record](../gulf-multi-country-writing-brief.md) record the scope.

## Gulf themes pending (Yuki, 2026-11-29)

- `gulf-stopovers-compared` and `visas-for-a-gulf-trip` stay `drafted` (not built) with Qatar and Bahrain on hold; Saudi Arabia was dropped (Germany: Reisewarnung). Accept and translate only when the Gulf advisories ease.

## Published (2026-11-29)

Stage `public`: every English guide and every reviewed overlay marked `published` in all 15 languages at once
(Yuki, 2026-11-29: no weekly batches). Travel advice re-read the same day (UK, Germany, France, Canada; the US
site blocks scripts): no change since 2026-11-28. Live checks: see the publish PR.

## 2026-11-29 Codex independent re-audit fixes

- Common 04 (April, October, desert camps): fixed in the English. The `answer`, `cta` and the booking FAQs now name
  the relevant government advice before any booking prompt (Germany: Jordan and the UAE as a whole; Canada: Oman as
  a whole and the 20 km Algerian-border band that takes in Merzouga), and each booking that runs against an advisory
  is conditional ("If your government's advice allows the trip, book ..."). Advice re-read on 2026-11-29:
  travel.gc.ca (Morocco 26 May, Oman 6 Aug, Jordan 28 Oct, UAE 14 Oct 2026), auswaertiges-amt.de (Jordan, UAE,
  Oman, Morocco, Stand 29.11.2026), diplomatie.gouv.fr (Jordan security 30 Oct, Oman 29 Oct 2026). No level changed.
- Paragraph order changed (overlays are positional): April and October, Jordan and Morocco sections, paragraphs 3
  and 4 swapped. Desert camps, Wadi Rum, Wahiba Sands, Erg Chebbi and UAE sections: order now [old 3, old 1, old 2].
  No item added or removed.
- Translation: all 14 overlays of the three guides need a refresh. April's overlays now fall back to English
  (`sourceModifiedAt` 2026-11-28 vs `modifiedAt` 2026-11-29). October's and the desert guide's overlays already
  carried `sourceModifiedAt` 2026-11-29, so the date check does not flag them: they keep the previous wording
  until retranslated. See `.work/reaudit/middle-east-shared.md`.
- Common 01, 02, 03, 05: resolved by the launch (live checks 2026-11-29); no content change.

### Re-audit translation (2026-11-29)

- Changed strings translated into all 14 languages from the re-audit English (`translation_batch.py --since`), then a
  full independent review per language (every changed record read against the English) and cross-language sweeps for
  31 patterns (`.work/translations/BRIEF-rv.md`): Oman "they must arrive" = visitors, the 35 km belongs to Ras al Jinz,
  "asks" ≠ "requires", "lists no" ≠ "does not require", the third night covers all three Turkish coast items, the beach
  signs "on the day" = the day of your visit, sentence order of inserted warnings.
- Late English edits (Istanbul age 9, JETT, Palace in Motion, first-trip-oman OMR 420/839, Wadi Rum Nomads 09:30)
  in a second round, read by a second agent.
- Source notes: German "Stand dd.mm.yyyy" in English notes is now "as of <date>"; the internal "Re-audit 2026-11-29:"
  label was removed from notes in all 15 languages.
- translation_check passes with no errors; overlays marked reviewed, then published.
