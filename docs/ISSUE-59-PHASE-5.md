# Issue #59 Phase 5 local evidence

The release candidate started at frontend `b3c10d1` and backend `109a09f`. Both recovery refs are named `recovery/issue-59-pre-phase-5`. Full-history bundles and verification logs are stored in the workspace sibling `pnec-phase-5-evidence`. The earlier [consolidation and deployment inventory](ISSUE-59-RELEASE-CANDIDATE.md) records the stacked draft structure and deployed lineage from the prior read-only audit. Phase 5 produced local changes only. The Issue #59 ledger retains all 119 snapshot items, with 50 checked and 69 open in that captured snapshot.

## Verified in local fixtures

| Scope | Result | Evidence in the workspace |
| --- | --- | --- |
| Route regression | 414 checks each in Chromium, Firefox and WebKit across three viewport sizes and six languages | `pnec-phase-5-evidence/matrix-*.json` |
| Browser design and interactions | 102 checks including keyboard, drawer, four roles and Helper Bot language modes | `pnec-phase-5-evidence/browser.log` |
| Calendar and weekly tips | Featured, expired, cancelled and empty states, individual Calendar export, translated weekly feed, RTL and staff editor passed at three sizes in all three engines | `pnec-phase-5-evidence/events-*.log` |
| Accessibility | 103 configurations, zero axe violations and all 113 supplemental rendered contrast samples verified | `pnec-phase-5-evidence/accessibility/accessibility-results.json` |
| Frontend release and JavaScript | All 10 release scripts and 11 Node tests passed | `pnec-phase-5-evidence/frontend-release.log`, `node.log` |
| Backend | 218 pytest cases passed; the suite emits existing dependency and UTC deprecation warnings | `pnec-phase-5-evidence/backend-tests.log` |
| Authenticated preparedness | Real loopback login/logout, four database-backed features, reload persistence, cookie/CORS/CSRF and authorization checks against synthetic data, and mobile navigation | `pnec-phase-5-evidence/real-preparedness.log` |
| Jekyll builds | Review site link check and production-configured build passed, including the production path/API contract | `pnec-phase-5-evidence/build.log`, `production-build.log` |
| SQLite | Fresh setup, both historical upgrades, pre-upgrade restore and previous-app rollback, post-upgrade restore, record comparison and endpoint permission checks | `pnec-phase-5-evidence/sqlite-rehearsal.json`; backend `b6b4f10` |

The trusted historical operator record for backend `021d950` identifies SQLite and live schema `0003_events_calendar`. The rehearsal used local SQLite 3.53.4 and schema target `0006_events_weekly_content`. Both the production-history and review-history fixtures used synthetic users, staff relationships, plans, announcements, media, events and tips. Account theme and checklist writes were exercised through the application and preserved by post-upgrade backup and restore. Staff and resident authorization were checked on the restored database. Actual production records and backups remain under operator control.

Arabic before-and-after images of the preparedness language selector and Settings at 390, 768 and 1440 pixels are in `pnec-phase-5-evidence/screenshots`. The captures use loopback builds with third-party requests blocked.

## Localization and speech

Preparedness information now offers English, Spanish, Hindi, Korean, Arabic and Mandarin alongside the existing Tagalog option. It uses the shared catalogs and preserves the language of names and external resources. Shared OCS header and footer preserve the organization name. Settings now save compatible voice choices separately by interface language and retain a previous saved voice. Browser fixtures verify restored choices and the Helper Bot's selectable languages.

The comparable settled before-and-after desktop inventory counts distinct visible strings per route carrying an explicit English fallback marker. The standalone RPG notice is outside the comparison. It includes proper names, archived copy and the anonymous blocked-API fixture. English route and locale metadata were exercised in the six-language matrix. The regression test captures anonymous route snapshots, while the existing role-based tests cover selected signed-in flows. The standalone RPG at `rpg/latest/` keeps its existing English runtime and requires separate localization work. Accessibility attributes, protected states, late interactions and author-supplied content need additional coverage.

| Language | Baseline fallbacks | Phase 5 fallbacks |
| --- | ---: | ---: |
| Spanish | 563 | 458 |
| Hindi | 892 | 690 |
| Korean | 892 | 690 |
| Arabic | 892 | 690 |
| Mandarin | 892 | 690 |

The source inventories are `localization-settled-before.json` and `localization-settled-after.json` in the evidence directory. Run `scripts/test-localization-fallbacks.py` against a built loopback site with `--base-url`, `--site` and `--output`. The checked-in data records existing fallback fingerprints by locale, route and normalized text. New entries in a run produce a readable report and fail the check. Existing fallback entries should be removed as translations land.

Remaining first-party English includes board biographies and volunteer copy, emergency checklist item detail and quantity messages, fire-safety references, selected account and administrative errors, and content in archives, security and the role quiz. Preserve real names, local identifiers, authored content and technical terms during the remaining review. Site-wide localization remains open.

## OCS and approval status

The [route and component audit](LOCALIZATION-OCS-REVIEW.md) and [Builder contract](OCS-UI-BUILDER-INTEGRATION.md) identify existing shared layout, grid, buttons, form controls, theme variables and Builder data. Phase 5 uses those templates and central locale and appearance controllers, with zero dependency or CSS changes. Preparedness features retain their authenticated application adapters and Builder ownership. Legacy Elementor, map and role-quiz implementations still have specialized styles and scripts. A complete unused-code audit remains open.

| Status | Remaining work |
| --- | --- |
| Implemented locally, human review required | Native review of the five locale catalogs. Qualified review of generated emergency copy including `tip.water.title`, `tip.water.body`, immediate-danger language and the preparedness widget description. |
| Stakeholder approval | Navigation, design hierarchy, OCS Builder ownership, RBAC role policy, shared calendar, direct Docs and social media scope. The permission-free event copy and Calendar template remain usable. A mock social draft workflow awaits an approved scope. See the [approval packet](ISSUE-59-REVIEW-PACKET.md). |
| Physical-device testing | Audible speech and available voices in all six languages, including missing-voice messages, VoiceOver/NVDA announcement and reading order, touch and high zoom. |
| Production access | Operator verifies the live patch version, current schema and approved backups in the authorized release process. |
| Deployment-dependent | Integrate the draft stack, run the approved exact-SHA backup and readiness preflight, and verify backend then frontend after authorized deployment. See the [release sequence and rollback](ISSUE-59-RELEASE-CANDIDATE.md#proposed-integration-and-release-sequence). |
| Technical work open | Complete remaining first-party translations and broaden fallback coverage to protected states, mixed-language and accessible names. The [119-item ledger](ISSUE-59-RELEASE-CHECKLIST.md) records technical work and sign-offs. |
