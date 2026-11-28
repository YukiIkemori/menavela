# Brief: reader-voice rewrite of one guide (English precheck)

You edit an MenaVela English guide so it reads like a well-informed friend helping someone book, not a
legal notice. You do not research new facts: every fact you keep is already in the guide and its
sources. Repository: the menavela checkout (absolute paths). Read `docs/english-edition-rules.md` section 14,
then the model guides AsiaVela's reviewed Bohol (`git show origin/philippines-rebuild:asiavela/content/philippines/en/bohol.json` in the reference repository YukiIkemori/mononippon; read only) and AsiaVela's `asiavela/content/japan/en/beppu.json`.

Your task names COUNTRY and SLUG.

1. Run `python3 tools/edition_lint.py COUNTRY | grep SLUG` and read the whole guide aloud in your head.
2. Rewrite, string by string:
   - **Each caution once**, at the booking it changes: weather cancellations at the crossing, refund
     terms at the booking, "bring cash" where the cash is paid. Delete the repeats elsewhere.
   - **Facts first**: the fare, time, frequency, distance or opening hours the guide already has go at
     the start of the paragraph, before advice.
   - **Gaps in one plain sentence** ("No official fee table is published; carry pesos for the jetty.").
     Delete research narrative: "we found no page", "the page does not say", "the post calls itself",
     "not presented as current", "for example ... gives its address as ... rather than a recommendation".
     Move what matters for the reviewer into `review.notes` (one line each).
   - **No instructions to demand things** from operators ("require an itemised total in writing").
     Say what is included, what is not, and what is unknown.
   - **Law in one sentence** plus the source name; no paragraph of legal reading.
   - **Sights described**: what the reader sees and why it is worth the day (from the sources: dates,
     sizes, what is inside), then the access facts.
   - **Food**: 4-5 distinct dishes or specialities of the area. If several items are one shop's
     products, keep one and replace the others with dishes the sources already name; if the sources
     name none, keep fewer items and say so in `review.notes`.
   - **Contacts**: no personal mobiles or e-mail addresses of guides, owners or staff; an office's own
     published line may stay, named as the office's.
   - **Do not delete facts while cutting cautions**: keep published frequencies (sailings a day), dated
     examples (festival dates), addresses, local dishes and where to eat them. Cut the repeated caution,
     not the number next to it. Phrases like "not established here" or "remains unverified" are research
     narrative too.
   - **Answer box**: nights, base, what to book first, the key fare or fee, in plain sentences.
   - **Budget and journey times**: if the guide refuses a budget or a duration ("no official
     price list, so no budget", "we give no hours"), flag it in your reply: the claims worker adds a
     dated model budget from published prices, and durations from timetables or distance (rules
     section 14). You do not research them yourself.
   - **Headings**: no section title that repeats the food or hotel box heading; in itineraries the
     food box comes after the day-by-day sections.
3. Keep: every number and condition (only, at least, unless, until further notice, per person, per day),
   the dates attached to dated figures, `**bold**` names, British English, and body length inside the
   plan's range (check with `python3 tools/article_check.py COUNTRY SLUG`).
4. Write `.work/precheck/COUNTRY/voice-SLUG.json` (patch list: `file`, `path`, `old` copied with
   json.load, `new`) and apply with `python3 tools/patch_strings.py list FILE` (add `--allow-numbers`
   only if you deliberately removed a duplicated number). Then `edition_lint` must show no
   caution-count or research-note warning for SLUG, and `article_check` prints OK.

Do not run git; do not touch `offers`, `photos`, `sources`, `related`. Reply: "voice SLUG: N strings
rewritten; cautions X -> Y; research notes removed Z; food changes ...; notes moved to review.notes ...".
