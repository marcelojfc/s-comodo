# T01 — Editorial Inventory & Quality Gate

Baseline: 1788d72db31eca1a9ebec99bd0cbfddd9349ea9b, audited 2026-12-14. 35 distinct article IDs, 45 editions (IT 32, ES 10, EN 3), 105 target, 60 missing. Two trilingual, six bilingual, 27 monolingual. Baseline records exact paths; the live generated report reads front matter and titles. SC007 and SC008 remain distinct IDs until a human editorial comparison authorizes any change.

## Contract
Run `ruby scripts/test-trilingual-contract.rb` and `SCOMODO_INVENTORY_REPORT=quality-reports/editorial-inventory.json ruby scripts/trilingual-contract.rb`. The latter blocks duplicate editions, unapproved posts, missing ID/lang/title, invalid explicit permalinks and newly incomplete groups. New editions require an explicit language-correct permalink. Historical omissions are enumerated individually; when adding a reviewed translation remove exactly its exception. Never expand debt or change the historical baseline. The baseline permits maintenance of current posts, not publication of unapproved translations. The PR workflow additionally compares the baseline and debt against the target commit: the baseline cannot be rewritten and paid-down debt cannot be reintroduced. A review of the exception diff is required when merging. The existing publication and SEO checks remain in force.

All five Playwright CI workflows now avoid the failing apt path. Accessibility CI no longer runs Playwright's apt dependency installer on the hosted Ubuntu runner; browser launch is explicitly tested. Lighthouse uses the same downloaded Chromium and runs even when axe reports violations; the job remains failing if axe fails. This is a proposed repair, not a Lighthouse score or WCAG certification. PR workflows do not deploy.

Skill: editorial/international-2/skill-extension.md is a project-specific addendum to the existing commercial 1.0.0 package. No Agensi listing, prices, or commercial package changed. No articles translated in T01.

Acceptance: validate real metadata and ten regression tests, CI build/SEO/axe/Lighthouse on PR, review source diff. Do not merge automatically. T02 begins only after editorial review; 60 translations need explicit approval. SEO/GEO measurements remain T03/T04.
