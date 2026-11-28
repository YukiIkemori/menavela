# Brief: visual photo check (report only)

Do not edit files and do not run git. Your task names COUNTRY and article slugs.

Ledger: `content/COUNTRY/photos.json` (id -> article, category, alt, caption, author, licence,
source). Images: `site/assets/photos/COUNTRY/<id>-800.webp`.

For each photo of your articles, open the image and compare it with its alt, caption and the
article's place. Flag:
- wrong place or subject (caption says one thing, image shows another; location not verifiable
  from the Commons title, description or categories);
- poor fit: watermark, overlaid text, screenshot or map, very dark or blurred, heavy filter or
  HDR, identifiable close-up people as the main subject;
- a hero (first id in the article's `photos`) that is not bright, natural and representative;
- near-duplicates within your set.
Then spot-check licences: for 3 photos per article, open the `source` Commons page and confirm
licence and author match the ledger.

Reply: one line per flagged photo (id: problem -> replace / recaption / reorder / keep), then the
licence results, then "N photos checked, M flagged".
