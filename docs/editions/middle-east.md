# Middle East edition log (region-wide month guides)

- Stage: translated and checked (2026-11-28), not published. 14 languages (12 guides + hub `country.json`).
  Statuses: `reviewed` in de fr it es sv nl da no pt cs (10); `translated` in fi pl hu ro (4), whose checks and
  harmonisation are complete but the `--mark reviewed` command was refused to the harmonising agents by the
  permission classifier, so the mark waits for Yuki's go-ahead. Next: menavela-publish only when all six
  countries are public.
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
