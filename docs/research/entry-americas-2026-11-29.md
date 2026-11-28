# Entry table, Americas passports (US CA MX BR AR CL CO) — report, checked 2026-11-29 (Asia/Tokyo)

Data: `site/entry-americas.json` (proposal: `.work/region/entry-americas.json`, not committed) (42 cells, 6 countries x 7 passports; top-level keys as in `site/entry-americas.json`,
`langs.en.notes` = the 5 note keys used, `_translate` = what still needs the 14 other languages). Saved pages: `.work/region/americas-src/`.
The generator needs a cell for every public country x nationality (KeyError otherwise), so doubtful cells are filled with the
confirmed kind and the existing note `unconfirmed` instead of being left out.

## Sources opened today
- Oman: fm.gov.om/en/visitors/entry-visas/ (updated 22 Sep 2026). First group: US, Canada, Brazil, Argentina, Chile, Colombia,
  14 days. Mexico is in the second group (needs a US/Canada/Australia/UK/Schengen/Japan visa or residence, or GCC residence).
- Türkiye: mfa.gov.tr/visa-information-for-foreigners.en.mfa. US, Canada: exempt up to 90 days in any 180-day period. Argentina,
  Brazil, Chile, Colombia: exempt up to 90 days. Mexico: visa required, "30-day single-entry e-visas via www.evisa.gov.tr".
- Jordan: moi.gov.jo restricted list (Americas: Belize and Cuba only) + international.visitjordan.com/page/21/border-crossing/
  ("visa upon arrival ... 40 JDs for single entry valid for one month"). All seven: visa on arrival, 1 month.
- Morocco: consulat.ma visa-exempt list (FR and EN) names all seven without a shorter limit; visitmorocco.com/en/useful-information/
  entry-formalities (ONMT): "For all nationalities, the maximum duration of the tourist trip is 90 days."
- Egypt: visa2egypt.gov.eg/eVisa/FAQ lists all seven for the e-visa. egyptconsulate.co.uk/visas/ lists USA and Canada (not the
  five Latin American countries) for the visa on arrival. travel.gc.ca/destinations/egypt: "30-day tourist visa on arrival".
- UAE: mofa.gov.ae/en/visa-exemptions-for-non-citizen marks all seven "Visa Free" (no length of stay). uae-embassy.org/visas-us-citizens
  and travel.gc.ca/destinations/united-arab-emirates: 90 days within 180 for US and Canadian passports.

## Gaps
- UAE, MX/BR/AR/CL/CO: length of stay NOT confirmed. The government portal's visa-on-arrival page (beta.government.ae and
  government.ae) serves a certificate for *.tdra.gov.ae, so it could not be opened securely; via WebFetch the page came back
  without its country lists. u.ae's page has no list; gdrfad.gov.ae reset the connection; visitdubai.com 403 (not retried).
  Cells are `free` + note `unconfirmed`. Sharjah Airport's own list is visibly old (no Latin American country) and was not used.
- Egypt, MX/BR/AR/CL/CO: the portal pages opened give no length of stay for the e-visa -> `evisa` + `unconfirmed`. Whether
  these passports can also buy the visa on arrival was not found on an official page.
- Egypt, US: the 30 days rests on the reviewed guide (entry-egypt) and Canada's page for the same visa; no page opened today
  states 30 days for US passports specifically (travel.state.gov returned 403).
- Latin American governments' own advice was not opened (cancilleria.gov.co 403; guessed gob.mx / gov.br / chile.gob.cl URLs 404).
  The `checked` sentence in the page copy says "and the travellers' own government advice": true today only for Canada and the US embassy page.

## Doubts
- Jordan: Canada's page says "Tourist visa: required and valid for 3 months"; Jordan Tourism Board says one month (used; same as the guide).
- Oman/Mexico is shown as `free` 14 days with the condition in a note; `evisa` with the note reversed would be the stricter reading.
- Morocco: the 90 days comes from the national tourist office, not the foreign ministry list (which gives limits only for exceptions).
- `site/entry-americas.json` `langs.*.notes` still carry AsiaVela notes (Japan, K-ETA, India); they are unused with this data.
- `research` points at this report; no `docs/research/entry-americas-*` folder exists in MenaVela yet.
