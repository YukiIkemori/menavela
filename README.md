# MenaVela

Source-checked travel guides to the Middle East and North Africa (UAE, Oman, Jordan, Egypt, Morocco, Turkey)
in 15 languages. Planned at https://menavela.com.

Built the same way as AsiaVela (YukiIkemori/mononippon, `asiavela/`): one Python generator (`site/generate.py`),
JSON articles (`content/`), Firebase Hosting, deployed only by GitHub Actions from `main`.

- Working rules: `CLAUDE.md` and `AGENTS.md`. Progress and launch checklist: `STATUS.md`.
- Build and check:
  `cd site && python3 generate.py --origin https://menavela.com && python3 ../tools/validate.py --origin https://menavela.com`
- Unit tests: `python3 -m unittest discover -s tools -p 'test_*.py'`
