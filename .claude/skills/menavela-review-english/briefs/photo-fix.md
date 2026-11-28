# Brief: fix listed photo problems

Your task names COUNTRY and a list of photo tasks. Read `CLAUDE.md` (photo non-negotiables) and
the docstring of `tools/photos.py` first. Do not run git.

- Replace: `MENAVELA_SCRATCH=.work/review/COUNTRY/photos python3 tools/photos.py search COUNTRY <slug> "query1" "query2"`,
  open EVERY contact sheet, then `python3 tools/photos.py approve COUNTRY <slug> "<n>|place|<alt>|<caption>"`.
  Choose only location-verifiable, commercially licensed, bright, natural photos with no
  watermark, no overlaid text and no identifiable close-up faces as the subject. Approval appends
  the id and refuses duplicates. Open the converted `-800.webp` afterwards.
- Remove: delete the id from the article's `photos`, its entry in `content/COUNTRY/photos.json`
  and both files `site/assets/photos/COUNTRY/<id>.webp` and `<id>-800.webp` (with a script; keep
  the JSON indent). Each article keeps at least 4 photos.
- Hero: the first id in `photos` is the hero; reorder to put a bright representative image first.
- Recaption: edit `alt`/`caption` in `photos.json` so they describe what the image shows.

Then `python3 tools/make_thumbs.py` (card thumbnails) and `python3 tools/article_check.py COUNTRY <slug>` for every article you touched. Reply with
one line per task: what you did (new ids, removed ids, new hero).
