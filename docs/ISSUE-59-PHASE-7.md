# Issue #59 Phase 7 local verification

Phase 7 started at frontend `83d049270a798643043cd9a042e7124cf0eadd6e` and backend `6934823314d5f5340c3a52b9c1a6e5673d53f35f`. Both remain reachable through `recovery/issue-59-pre-phase-7`. Earlier undeployed work, implementation history, and approved Builder exports remain in the candidate.

## Localization

The Phase 6 desktop baseline contained **2,911 fallback instances and 593 distinct strings**. The Phase 7 source inventory assigns a category, reason and route list to every baseline source. It records 286 interface strings, 87 first-party informational strings, 178 safety-sensitive strings, 35 identifiers, 5 externally attributed strings and 2 local-only exceptions. [Source classification](../../pnec-phase-7-evidence/source-classification.json)

| Locale | Eligible strings in Phase 6 fallback inventory | Covered by Phase 7 catalog |
| --- | ---: | ---: |
| Spanish | 279 | 279 |
| Hindi | 372 | 372 |
| Korean | 372 | 372 |
| Arabic | 372 | 372 |
| Mandarin | 372 | 372 |

Interface batches land in the existing catalogs. Ordinary content uses local machine-assisted drafts and targeted manual corrections for protected tokens, numbers and omissions. Longer copy was translated in sentence-sized segments. A separate safety-review packet keeps source text alongside the five language drafts for every safety-sensitive source. The downloaded translation model ran locally in temporary tooling, and product dependencies stayed unchanged. [Catalog audit](../../pnec-phase-7-evidence/catalog-coverage.json) · [Safety-review drafts](../../pnec-phase-7-evidence/safety-drafts.json)

The public announcement banner now localizes routine headings and dismiss controls while keeping authored messages and emergency wording in their original language. Populated community statuses use reusable templates for names, dates and status values. Weekly tip editing uses localized action and field labels, including the names of target-language fields. English source copy, persisted data and the fallback allowlist remain in place.

The final 40-route scan found **1,076 desktop fallback instances and 220 distinct strings**, down by 1,835 instances and 373 strings. Mobile and tablet each contained 1,066 instances and 218 distinct strings. Every remaining fallback has a matching classification, and none was classified as eligible interface or informational copy. The desktop total includes 178 distinct safety-sensitive sources, 35 identifiers, five externally attributed sources and two fixture exceptions. The earliest Spanish batch went from 415 to 219 desktop instances. The first full candidate measured 1,100 and exposed six unmatched explicit template keys. Binding those keys removed the final 24 eligible instances. [Final desktop inventory](../../pnec-phase-7-evidence/final-localization-1440.json)

The safety packet contains 890 draft translations. Automated comparisons flagged 94 drafts for numerical form, unchanged text or unusual length. All emergency drafts require qualified review. Interactive tests add synthetic account registration, validation, protected calendar and dashboard states, staff weekly tip editing and announcement dismissal. There is still no exhaustive inventory of every authenticated state, backend error or authored payload. The audited Phase 6 fallback scope and the coverage of those additional states are recorded separately.

## Code cleanup

Removed legacy volunteer and settings selectors whose markup was replaced, and unused imports from five backend modules. The recorded dispositions cover all 337 Phase 6 candidates, including the two Sass groups already consolidated. Thirty candidates had direct source or rendered dependencies, and 290 were retained where dynamic classes, template state, consumer compatibility or runtime text lookup made removal unsafe. The disposition ledger records the file and reason for each item. [Unused-code dispositions](../../pnec-phase-7-evidence/unused-code-dispositions.json)

## Final verification

| Scope | Evidence |
| --- | --- |
| Public route delivery and RTL | `matrix-{chromium,firefox,webkit}.json` |
| Classified visible fallbacks | `final-localization-{390,768,1440}.json` |
| Account, calendar, announcements and staff editor | `interactive-final.log` covers 18 locale/width cases and guest, resident, volunteer-as-resident, coordinator, staff and administrator fixtures |
| Browser calendar with real SQLite database | `real-calendar.log` covers synthetic admin creation, editing, cancellation, deletion, keyboard, loading, error/retry, Spanish controls and persistence |
| Featured events and translated weekly tips | `events-*.log` covers three engines and three widths |
| Accessibility | `accessibility/accessibility-results.json` contains 103 axe configurations, zero violations and 113 verified rendered contrast samples |
| Frontend and backend | `release.log`, `node.log` and `backend.log` contain ten release-script passes, 11 JavaScript passes and 218 backend passes |
| Production-configured local build | `production-final.log` verifies link and artifact checks without publication |
| Account persistence and print | `themes-print-retry.log` passed checklist and account theme CRUD across fresh browser contexts. The first harness attempt used the wrong local API port. |
| Layout and speech fixtures | `browser.log` and `visual/` hold navigation, themes, speech and Arabic before/after visuals |

Evidence is under the sibling `pnec-phase-7-evidence` folder. [Screenshots](../../pnec-phase-7-evidence/visual) · [Final commit SHAs and changed files](../../pnec-phase-7-evidence/commits.txt)

## Remaining release requirements

Qualified review of emergency translations and native-language review of new ordinary copy remain publication gates. Physical listening and screen-reader tests, design and navigation acceptance, OCS review, shared calendar, role-policy and social/provider decisions remain with their owners. The approved deployment sequence still requires operator verification of production schema and backup restoration. No schema changed during Phase 7. [119-item checklist](ISSUE-59-RELEASE-CHECKLIST.md) · [Approval packet](ISSUE-59-REVIEW-PACKET.md) · [Integration and rollback](ISSUE-59-RELEASE-CANDIDATE.md)
