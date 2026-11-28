# Middle East edition log (region-wide month guides)

- Stage: english-reviewed (2026-11-28), not published. Next: translation into the 14 languages (skill
  `menavela-translate`): the 12 guides and the hub copy in `country.json` (`title`, `description`, `heading`,
  `intro`, `label`), starting from the commit that merges this English. Plan: `docs/middle-east-plan.md`.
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

## Theme guides: Ramadan and desert camps (english-drafted, 2026-11-28)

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
