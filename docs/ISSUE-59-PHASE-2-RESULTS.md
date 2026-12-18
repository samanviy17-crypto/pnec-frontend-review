# Issue #59 Phase 2 local results

This report follows the [preliminary audit](ISSUE-59-PHASE-2-AUDIT.md). Both worktrees use the local branch `local/issue-59-phase-2`. Frontend PR #8 still points to draft revision `9a82324`. GitHub and public release information were inspected read-only.

## Implemented

- **Accessibility.** Fixed the three named generic ARIA containers, made checklist disclosure buttons keyboard operable, replaced decorative text glyphs, and addressed the revealed contrast issues on forms, buttons, and diagrams with the existing palette tokens. The 103-combination rescan found zero violations. Axe marked 113 node checks incomplete across 43 combinations. The supplemental rendered color checks passed all 113, with a minimum contrast of 7.99:1. The remaining checks covered SVG labels, native textareas, and checklist counts. Independent screen-reader and device review remains outside the verified matrix.
- **Account themes.** Added an owner-scoped saved-theme table and API. Preferences distinguishes this-browser and account themes. Users can explicitly save a browser palette to their account and preview, edit, apply, or delete account themes. Older browser-local themes remain accessible. Two browser contexts signed in through the local application and verified the same named palette.
- **CPT data.** Staff and administrators can read aggregate counts on the existing dashboard. Counts come from current database rows and expose no resident or theme names. An event is upcoming before its start, ongoing between its start and end, completed after its end or start if it has no end, and cancelled when its status says cancelled. Categories and totals include all rows. The time basis follows existing Pacific wall-clock calendar storage. Counts represent current records.
- **RBAC.** Added server-side role tests for announcements, account directory, operations, CPT, and theme ownership. Fixed coordinator profile changes that could alter the neighborhood used for authorization and aligned the model’s Events entitlement with the administrator-only API. Existing resident volunteer sign-up uses authenticated resident access. The backend has no separate volunteer role in its current hierarchy.
- **Print.** Both checklist surfaces share a print-only projection of current labels, quantities, categories, and checked states. Collapsed and filtered items appear in print. Print hides private forms, navigation, and the Helper Bot and makes no save request.
- **Languages and voices.** Added Hindi, Korean, Arabic, and Simplified Chinese interface catalogs, Arabic RTL, native language selectors, language-aware sample voices and Helper Bot reply tags. Existing English and Spanish tests passed. Coverage includes primary navigation, Preferences and related actions. Remaining English content is preserved and tagged where the existing static locale controller can identify it.
- **Reuse and cleanup.** Used existing OCS theme tokens, cards, buttons and page adapters. Removed obsolete decorative CSS and the duplicated kit print handler. The changes add no application dependencies.

## Regression results

| Run | Result |
| --- | --- |
| Jekyll and built link checks | Passed across 41 HTML files |
| Frontend JS | 11 test entries passed |
| Frontend release suite | All 10 component and local backend integration checks passed |
| Frontend browser regressions | 102 navigation and 160 redesign checks passed; Phase 1 theme workflows passed in Chromium, Firefox and WebKit at 390 and 1440 px |
| Locale and read-aloud | 40 routes checked in English and Spanish; four new locales and compatible sample voices passed at desktop and mobile widths using browser fixtures |
| Phase 2 browser smoke | Two isolated browser contexts verified account theme CRUD; both checklist print views passed at desktop and mobile widths |
| Backend | 214 pytest cases passed, including both migration lineages, account ownership, CPT data and role checks |
| Accessibility | 103 combinations, zero axe violations, 113 of 113 deferred nodes passed supplemental contrast checks |

Migration tests rehearsed empty SQLite and copies created from each historical lineage. They verified that the Events and Announcements fixture rows and foreign keys survived convergence. No live database was used. Production database engine compatibility and operator review remain release gates.

## Local evidence and approvals

The sibling `pnec-phase-2-evidence` directory contains the recovery bundles, full file inventories, logs, screenshots, and printable PDFs. Selected browser captures include [account themes](../../pnec-phase-2-evidence/captures/account-theme.png), [Arabic Preferences](../../pnec-phase-2-evidence/captures/arabic-settings-390.png), [checklist PDF](../../pnec-phase-2-evidence/captures/print-checklist.pdf), [kit PDF](../../pnec-phase-2-evidence/captures/print-kit.pdf), and the [axe and supplemental results](../../pnec-phase-2-evidence/a11y-final/accessibility-results.json).

Terri’s navigation approval and Mr. Mortensen’s design review remain pending. The existing calendar interaction and shared-event behavior are preserved. Coordinate changes to shared event definitions and CPT labels with Isha and Rigved before release. Staff and coordinator role policy and operational assignment still need owner sign-off. The translated copy needs native-speaker review, and the supplied test voices verify routing and fallback rather than audible OS speech.
