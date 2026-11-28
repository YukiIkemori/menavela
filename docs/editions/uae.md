# UAE edition log

- Stage: english-drafted (2026-11-28)
- Branch: claude/project-thread-2cf5sj (draft PR #6)
- Articles: 21 (docs/uae-plan.md), all `review.status: drafted`, no factCheckedOn.
- Country state: hidden. Site: noindex.
- Gate: edition_lint 0 errors, 2 warnings (official names BurJuman, UnionPay); article_check only
  "published without review.factCheckedOn"; generate + validate pass; unit tests pass.
- Next stage: precheck by a separate Claude thread ("Verify English articles for 4 countries"), skill
  menavela-precheck-english; fixes come back as docs/precheck/uae/fix-<slug>.json.
- Blocked domains: u.ae (proxy drop; some pages read via WebFetch), visitdubai.com, burjkhalifa.ae,
  louvreabudhabi.ae, travel.state.gov, gdrfad.gov.ae, mohap.gov.ae (script), etihadrail.ae (script).

## Open items
- No blind editor score (skill section 3) on any guide yet.
- Area maps not built: dubai (city), first-trip-uae / best-time-uae / where-to-stay-uae (regions-uae spec).
- content/uae/routes.json not written. first-trip-uae route map not rendered.
- Budgets without room prices: liwa, fujairah-and-east-coast, abu-dhabi, al-ain, uae-7-days, uae-10-days,
  first-trip-uae; dubai is mid-range only. Dated booking-site rates for named hotels are allowed (rules).
- Etihad Rail wording differs between guides (fares AED 39/109 vs 55/120; Al Dhafra dates). Align.
- Advisory claims to confirm: Germany against non-essential travel, Australia "reconsider" (entry, health).
- Closures from news only: Museum of the Future galleries, Burj Al Arab (dubai).
- festivals-and-events-uae needs re-tensing after January 2027.
