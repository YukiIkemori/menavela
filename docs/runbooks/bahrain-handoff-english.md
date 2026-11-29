# Bahrain English handoff

Writer: Codex. Acceptor: Claude. Branch `codex/bahrain-english`; stage `english-drafted`. The eleven guides are hidden drafts with no review stamp or translations. Canada and France discourage non-essential journeys throughout Bahrain, and Germany strongly advises against travel. There is no three-day itinerary, route map, hotel recommendation or suggested causeway crossing. The detailed five-country record, including source dates and quotations, is in [the writing brief](../bahrain-writing-brief.md) and [the ledger](../precheck/bahrain/english-claims.json).

## Independent scores and closure

Blind editorial scoring was performed on the original manuscripts, followed by one writer fix round and a separate checklist reader. Scores are final for that blind read and were not increased after fixes.

| Guide | Blind score | Fix or open item |
|---|---:|---|
| bahrain-food | 8.7 | Added the named seasonal Eid menu for harees and consolidated allergy advice. Muhammar remains in the body. A menu described the fish preparation but its restaurant could not be identified, so it was excluded from the named food box. |
| best-time-bahrain | 8.5 | Directed existing ticket holders to cancellation and rescheduling terms. |
| entry-bahrain | 8.2 | Named the three countries in the current German advice and those covered by the temporary UK-reported entry restriction. Added the yellow fever certificate condition and a specific Canadian citation for Saudi air-only visas. Airport customs returned 403; no cash threshold supplied. |
| festivals-and-events-bahrain | 8.4 | Added the April 2026 La Fontaine exhibition, the organiser’s pause and expected return. National Day is qualified as the 2026 two-day holiday in the aviation circular. No future show promised. |
| first-trip-bahrain | 8.4 | Added one worked Muharraq daily range for an adult with family-provided room/internet. The amount includes three meals, drinks, two paper bus tickets and 10% extras. Paid lodging and airport transfer need their own quote. |
| health-and-safety-bahrain | 8.8 | Removed a duplicate emergency line and separated the Ramadan rule from ID, alcohol and drugs. |
| manama | 8.4 | Clarified usual reception hours versus current access. The mosque’s own page was unavailable; the Bahrain Film Commission supplied the usual window. Limited access language to existing appointments. |
| money-bahrain | 8.9 | Named Wyndham Grand Manama as the source of its specific hotel rate conditions. |
| muharraq | 8.7 | Scoped boat questions to existing ticket holders and interior access to existing appointments; removed the repeated leisure warning in the answer. |
| transport-bahrain | 8.5 | Changed the lead to prearranged pickup, gave the Canadian causeway source explicit coverage and kept any car crossing conditional. |
| where-to-stay-bahrain | 8.0 | Added the Seef Mall landmark and Juffair’s Al-Shabab Avenue with local sources, and retained the absence of lodging recommendations. |

## Measured checks

- 294 current claims, 226 sourced and 68 editorial labels, questions and recommendations. `claims.py check bahrain` reported zero problems. Five guides exceeded the general-claim ratio because the extractor includes booking questions and recommendations. They have been retained as general where they assert no specific fact.
- Seed `29112602` selected 40 of 219 sourced claims in the pre-fix ledger. The reproducible source verifier found 40/40 evidence quotations. The writer also read the sample against its source material. Changed sentences have new evidence; the original sample was not rescored.
- 11 guides, 44 approved photos, 88 WebP derivatives. All individual Commons file pages and deletion flags were inspected before approval, and the converted files were visually checked. The archive dates are named in captions. No duplicate title, SHA-1 or perceptual near-match was found by the photo worker against the existing editions. No freedom of panorama for Bahrain.
- `edition_lint.py bahrain` returned zero errors and zero warnings. URL probes returned HTTP 406 for Bahrain Film Commission and Uber after successful first reads. Both are recorded in the affected articles. The separate first-party mosque site timed out; exact current admission is not promised. The airport customs site and transport ministry taxi page returned 403 and were not retried.
- `article_check.py` invokes the release checker on draft articles. All eleven report missing `review.factCheckedOn`, which is reserved to the independent acceptor. Manama and Muharraq additionally report absent hotel bases and food boxes, and those two guides and first-trip lack a bookable airport module: the generator renders a flight sales link for destinations and first-trip if populated. Those travel recommendations are inappropriate under the nationwide warning. The other eight practical guides contain factual airport metadata with no generated sales box. No gate was weakened or status inflated.
- The separate checklist found a yellow fever requirement and existing-appointment wording to tighten; both changes are in the draft. Keep the date-dependent restricted-origin list, border conditions and mosque visitor access on the acceptor’s live recheck. Do not add an arrival hotel box while the present nationwide advisories apply.

- Integrated on main `26482b48ff8e8455af330542cdfab2e3ffa183a3`. Site build and validation passed for 2,311 pages, 0 indexable, with three pre-existing Czech entry-table warnings. Unit tests ran 346 with 2 skips and no failures. Bahrain remains hidden and each of the 11 English drafts is absent from the generated output.
