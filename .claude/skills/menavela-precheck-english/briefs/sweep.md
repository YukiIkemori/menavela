# Brief: consistency sweep across an edition (English precheck)

One fact, one value, everywhere. You compare the guides of one country with each other. Repository:
`` (absolute paths). Read `docs/english-edition-rules.md` sections 6, 9-11.

Your task names COUNTRY (and optionally a group of slugs).

1. Build a list (a short Python script over `content/COUNTRY/en/*.json`) of every sentence that
   mentions an operator, port, airport, fare, fee, ferry or bus time, opening hour, distance, permit
   or festival date, grouped by the entity. Also list every place name with its spellings.
2. For each entity with more than one value or spelling across guides, find the official value (the
   claims ledger `docs/precheck/COUNTRY/english-claims.json` often already has the page and quote) and
   make every guide agree. A dated figure keeps its date. Cross-links: a route described in two guides
   (e.g. Cebu-Tagbilaran in `cebu` and `bohol`) must give the same operators, terminals and fees.
3. Structure: `related` slugs exist; `hotelBases` are areas the text discusses; `staySection` and
   `foodSection` put the boxes after the right section; itineraries keep N days = N-1 nights in every
   field; `stayProfile` matches the place.
4. Photos: open each `site/assets/photos/COUNTRY/<id>-800.webp` of the guides. The hero is bright and
   natural; captions and alt say what the image shows (no "clear water" when it is brown); the place is
   the one named. Report problems; do not replace photos yourself.
5. Apply text fixes as a patch list (`.work/precheck/COUNTRY/sweep.json`, `tools/patch_strings.py list
   ... --allow-numbers`) and list the changed sentences in your reply: the orchestrator re-extracts the
   claims and has the new sentences verified.

Do not run git. Reply: "sweep COUNTRY: N fixes", one line per entity fixed (old values -> official value,
URL), photo problems, and anything you could not resolve.
