# Issue #59 Phase 6 local evidence

Phase 6 starts at frontend `beece0508511c17af5bc33bf652e510d57f8a471` and backend `b6b4f105a5f075578e064b66fd1d61f2853e7529`. Both repositories retain `recovery/issue-59-pre-phase-6` and earlier recovery refs. The previous [deployment and stacked draft inventory](ISSUE-59-RELEASE-CANDIDATE.md) remains the record of undeployed functionality. Phase 6 changed local worktrees only.

## Localization

The five non-English catalogs now cover additional account greetings, form validation, password control labels, checklist persistence statuses, calendar states, volunteer and community feedback controls, and the review build's RPG fallback page. Checklist saves and account forms use the shared locale controller for dynamic status. Saved names and identifiers stay intact. Language metadata now identifies authored preparedness text to screen readers and the audit.

| Locale | Phase 5 desktop | Phase 6 desktop | Reduction | Remaining unique strings in locale |
| --- | ---: | ---: | ---: | ---: |
| Spanish | 461 | 415 | 46 | 405 |
| Hindi | 693 | 624 | 69 | 592 |
| Korean | 693 | 624 | 69 | 592 |
| Arabic | 693 | 624 | 69 | 592 |
| Mandarin | 693 | 624 | 69 | 592 |
| Total route-and-locale instances | 3,233 | 2,911 | 322 | 593 unique across all locales |

The first implementation build counted 2,920 desktop instances. The second covered the time-dependent greeting and corrected the authored language metadata, resulting in 2,915 desktop instances. The calendar authorization translations reduced that figure to 2,911. The final 390px and 768px scans each counted 2,886. Each final scan covered 40 built routes per non-English locale and returned zero unexpected fallbacks. Width-specific counts reflect visibility. The original fallback file stayed byte-for-byte the same.

The files `pnec-phase-6-evidence/deliverable-localization-{390,768,1440}.json` list every visible marker with language, route, component, normalized text and content category. These reports count observable instances. They retain proper names and source strings for manual classification. The supplemental `confirmed-localization-exceptions.json` justifies 190 known instances across 28 distinct source strings, including personal and organization names, providers, technical identifiers, addresses and the blocked loopback API diagnostic. Other candidates need individual classification before the full inventory can serve as a release gate.

The authenticated release suite exercises Spanish FAQ search and submission, preparedness persistence and role-scoped tools. The separate account and calendar check covers all six languages and three widths, with guest, resident, volunteer-as-resident, coordinator, staff and administrator fixtures. It verifies validation, changing accessible names, editor access, empty states and API failures. Remaining technical work includes first-party copy on the About, volunteer, checklist, archived, safety, admin and privacy routes, broader protected-state and modal coverage, and content and accessible names outside the explicit marker scan. [Emergency translation drafts](ISSUE-59-SAFETY-TRANSLATION-DRAFTS.md) require qualified review and remain outside runtime catalogs.

## Unused code and CPT

The [audit artifact](../../pnec-phase-6-evidence/unused-code-inventory.json) covers 473 tracked frontend files and 161 tracked backend files at the checkpoint. It inventories 235 CSS selector candidates, 85 catalog-key candidates, two identical Sass groups, backend import bindings and routes. Literal search leaves generated class names and template references unresolved. Public endpoints, dynamic CSS, Builder inputs, migration imports and external consumers require additional reachability evidence before removal.

The two identical Sass groups now share two partials. All six existing public stylesheet URLs and their positions remain stable. All 21 compiled CSS assets were byte-identical between the implementation build and the deduplicated build. The backend removes three unused route imports. The registration controller removes two forwarding functions and calls its existing helpers directly. No new application dependencies, schema changes or API removals were introduced.

The [CPT and social research](ISSUE-59-CPT-AND-SOCIAL.md) documents models, CRUD, procedures, real aggregate queries, local portfolio evidence and provider prerequisites. It records attribution only where Git identifies a contributor. Individual issue attribution, Joan's homework verification, and a provider workflow require evidence or approval.

## Test evidence

| Check | Result and local evidence |
| --- | --- |
| Route matrix | 414/414 each in Chromium, Firefox and WebKit. See `deliverable-matrix-*.json`. |
| Accessibility and contrast | 103 configurations, zero axe violations, 113 of 113 supplemental contrast checks verified. See `deliverable-accessibility/accessibility-results.json`. |
| Frontend | 11 JavaScript tests and all 10 frontend release scripts passed across the final run and targeted retest. See `node.log`, `frontend-release-deliverable.log` and `sass-manifest-final.log`. An initial registration wait timed out and passed on rerun. The Spanish FAQ regression needed updated expectations for now-translated labels. The Sass manifest initially referenced the six superseded paths and passed on the same artifact after its ownership entries were updated. |
| Account and protected calendar localization | 18 locale and viewport combinations passed. See `account-calendar-localization.log`. |
| Calendar and weekly tips | All three engines passed featured events, export, Arabic weekly feed, empty states and staff editor workflows at all three sizes. See `events-*.log`. |
| Backend | 218 tests passed, including expanded role checks for CPT, tips, themes and volunteer management. See `backend.log`. Existing deprecation warnings are recorded there. |
| Build | A production-configured Jekyll artifact and link verification passed. See `production-final.log`. |
| Data | Release tests used disposable data for account and preparedness persistence. Earlier SQLite restore and rollback evidence applies to the unchanged schema and migration files. [Phase 5 SQLite evidence](ISSUE-59-PHASE-5.md#verified-in-local-fixtures). |
| Visuals | Arabic checklist and calendar before-and-after captures at mobile, tablet and desktop sizes are in `pnec-phase-6-evidence/visual`. |

The backend commit is `6934823314d5f5340c3a52b9c1a6e5673d53f35f`. The local evidence file `pnec-phase-6-evidence/commits.txt` records both final SHAs and the exact changed and removed paths.

## Remaining release work

The [119-item checklist](ISSUE-59-RELEASE-CHECKLIST.md) distinguishes the GitHub snapshot from local implementation. The [approval packet](ISSUE-59-REVIEW-PACKET.md) retains design, navigation, OCS, calendar, Docs, role policy, social and editorial decisions. Physical-device review should run a hardware-keyboard pass at 200% zoom, test touch menus and modals with a screen reader, exercise RTL calendar and form focus, and listen to read-aloud and Helper Bot in each installed language. Repeat with a matching voice missing and verify the accessible status.

An authorized operator should verify the exact production engine and schema revision against the approved deployment SHA, create tested database and upload backups, restore them into isolated targets, and verify readiness, integrity, row counts and relationships. Confirm rollback ownership and how post-backup writes will be reconciled before any authorized cutover. [Release and rollback sequence](ISSUE-59-RELEASE-CANDIDATE.md#proposed-integration-and-release-sequence)
