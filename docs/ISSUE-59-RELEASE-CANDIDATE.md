# Issue #59 local release candidate

## Second local cleanup review · December 15, 2026

Pair this worktree with backend `06be4f99b687cfc185a4fdbb874321d2508ac761`. Keep deployment and remote reviews paused. This pass retires superseded navigation, layout styles and the local announcement patch, shares concurrent identity reads and batches scoped preparedness queries. No migration, account provisioning, translation publication or operator activity is included.

Consult the workspace report `cleanup/pass2/README.md` before authorizing further work. Both the previous and current 1440 px layouts place the action row bottom at exactly 768 px. The legacy light-theme assertion requires strictly less than 768 px. Review that boundary without changing the approved appearance. Earlier results below apply to their named checkpoints.

## Local cleanup review · December 14, 2026

Deployment is paused. The published review revisions remain backend #3 at `2b0463c`, frontend #8 at `9a82324` and frontend #9 at `635dab4`. The cleaned repositories are local branches named `local/cleanup`. The frontend includes the separate local compatibility checkpoint `f398bb9` after naming cleanup `001fb10`. That checkpoint pins the candidate schema check to `0006_events_weekly_content`. The historical production checkout still uses its own schema check. The published frontend review head has no correction.

The cleaned backend is `07e4afdf430a99af57141c5233254097132bacc3`. Publication requires separate approval of the actual cleaned frontend and backend pair, refreshed reviews, CI, device and editorial decisions, and operator evidence for the production environment, consistent backups, restore, migration and coordinated rollback. Keep the existing account scope. Leave all 890 emergency draft rows outside the published catalogs. No production verification took place.

The OCS header and shared navigation data remain authoritative. Removed four unused Liquid includes, the former client-side navigation patch, uncalled page enhancements, the disabled Leaflet path and unused compiled CSS. The interactive official neighborhood image map and Admin Hub editor targets remain. Both volunteer and publishing routes now use the same administrator identity check. The previous authorization responses remain covered by tests.

The local cleanup suite passed 272 backend tests, 11 JavaScript tests, all 10 release scripts, 1,242 cross-browser checks and 78 administration records across six languages. Automated accessibility covered 103 configurations with zero violations or overflow. The supplemental contrast checks covered 113 samples. The production-configured local artifact passed URL and link checks. Desktop and mobile comparisons found only small raster differences on the login button. Keep the physical-device and operator gates open.

The workspace folder `cleanup/` holds the deletion manifests, audit, measurements, local screenshots and recovery instructions. The sections below describe the earlier release candidate.

The [consolidated Phase 9 evidence](ISSUE-59-PHASE-9E.md#phase-9-completion) closes the dedicated administration interaction matrix and records the full local regression suite. The 119-item checklist has 76 locally verified items and 43 remaining review, device, operator and deployment items.

The [final interface reconciliation](ISSUE-59-INTERFACE-VERIFICATION.md) verifies the outstanding settings metadata and Admin Hub write scenarios on the follow-up frontend. The original frontend and backend release pins remain preserved for review.

The [Phase 9D source inventory](ISSUE-59-PHASE-9D.md) and [Phase 9C native-dialog evidence](ISSUE-59-PHASE-9C.md) describe the earlier checkpoints. The [current interaction matrix](ISSUE-59-ADMIN-INTERACTION-MATRIX.md) records the final six-language evidence.

The [Phase 9B report](ISSUE-59-PHASE-9B.md) verifies the positive authorization matrix, fixes two CMS regressions and records the remaining localization scope.

The [Phase 5 evidence report](ISSUE-59-PHASE-5.md) records the newer local localization, per-language voice preferences and extended SQLite restore.

The [Phase 6 report](ISSUE-59-PHASE-6.md) records local localization, stylesheet deduplication, authorization checks and updated CPT and social research.

The [Phase 7 report](ISSUE-59-PHASE-7.md) records the updated catalogs, authenticated and interactive tests, and the dispositions for the inherited cleanup candidates.

The [Phase 8 report](ISSUE-59-PHASE-8.md) records protected localization, compatible error codes, Helper Bot focus and the candidate integration sequence.

The [Phase 9 report](ISSUE-59-PHASE-9.md) records dedicated admin localization, the authorization matrix, the production artifact audit and remaining technical work.

## Consolidation

Read-only PR metadata and local merge-base checks confirmed this history.

| Repository | Verified ancestry and PR relationship |
| --- | --- |
| Frontend | Deployed/main `96eff1d` → Phase 1 `9a82324` (draft #8 against main) → Phase 2 `e01df40` → Phase 3 `c5cfd07` (draft #9 against the #8 head) → local release candidate |
| Backend | Review/main `79420fb` → Phase 2 `6e79422` → Phase 3 `4069dab` (draft #3 against main) → local release candidate |
| Production API lineage | Operator evidence records candidate `021d950` and SQLite schema `0003_events_calendar`, which diverged from the review Events revision `0002_events_calendar`. The release candidate retains and converges both histories. |

The stacked head already contains all earlier Phase 1–3 changes. There was no need to merge or cherry-pick the older drafts. Existing menu experiments, Builder pilot, operator CLI, and abandoned print experiment remain preserved in their original refs. The original untracked backend workspace file and empty stash inventories were recorded, and recovery bundles were created and verified. Historical candidates and overlap are documented in the [branch audit](ISSUE-59-PHASE-2-AUDIT.md) and [Phase 3 audit](ISSUE-59-EVENTS-TIPS.md). Current status by checkbox is in the [119-item inventory](ISSUE-59-RELEASE-CHECKLIST.md).

## Proposed integration and release sequence

1. Obtain the approvals in the [review packet](ISSUE-59-REVIEW-PACKET.md). Review and test the local delta on top of the existing drafts after publication is authorized.
2. Review frontend #8 first, then retarget stacked frontend #9 to main once the Phase 1 commits are reachable there. Review backend #3 independently against main. The draft references are [frontend #8](https://github.com/samanviy17-crypto/pnec-frontend-review/pull/8), [frontend #9](https://github.com/samanviy17-crypto/pnec-frontend-review/pull/9), and [backend #3](https://github.com/samanviy17-crypto/pnec-backend-review/pull/3). Preserve commit ancestry or explicitly rebase the frontend stack before retargeting if the Phase 1 integration strategy rewrites ancestry.
3. Rehearse the exact approved backend commit against a new copy of the verified production SQLite and uploads backup under operator control. Back up and verify both stores. Confirm the approved commit SHA, read-only readiness preflight, and deployment schema expectation together. The published frontend review scripts expect `0003_events_calendar`; advancing that gate requires coordinated release approval.
4. Run the approved backend migration and deploy the backend before publishing a frontend that depends on account themes, event promotion, or the weekly editor. Verify readiness, auth, checklist persistence, calendar, and weekly feeds against the approved synthetic checks.
5. In an application-only rollback, revert the frontend first. Use an older backend on the migrated schema only if the operator proves compatibility with its readiness gate. For a database rollback, quiesce writers, preserve the post-upgrade DB and uploads for reconciliation, restore the verified pre-upgrade backup into a separate target, and restart the matching previous backend. Confirm record/relationship checks and readiness before reopening traffic. Writes made after the backup require an explicit recovery decision.

All execution for this candidate was local and synthetic. Independent editorial, native-language, assistive-technology and operational approval remains recorded in the review packet.

## Candidate changes

- Added Pacific wall-time validation and UTC export instants. The stored Events model, admin write guard, and stable PNEC URLs remain compatible with existing callers. The homepage rechecks featured-event validity, and the detail view refreshes after staff edits.
- Expanded the Hindi, Korean, Arabic and Mandarin catalogs with navigation and form labels and Calendar and Helper Bot copy. Fixed the Helper Bot selector so all supported site languages persist through reload.
- Reused the shared screen-reader-only utility for the neighborhood search label. The earlier offscreen position caused document overflow in Arabic at all measured widths.
- Extended browser regressions to verify guest reloads and authenticated checklist and theme persistence using new browser contexts. Browser profile, event and weekly tip editor fixture checks use disposable data.
- CPT counts remain calculated from current saved-theme and event rows. Staff and administrators get aggregate counts without names or palette values. Event totals follow Pacific calendar time and separate cancelled, upcoming, ongoing and completed rows.

## SQLite rehearsal

The prior production record confirms SQLite. The local Python runtime used SQLite 3.53.4. Fresh install and historical upgrades to `0006_events_weekly_content` succeeded. The rehearsal compared every original column across 29 production-lineage tables and 28 review-lineage tables, including synthetic user, Event, media, announcement and tip records. Both SQLite integrity and foreign-key checks passed. Each pre-upgrade snapshot restored to a new file and opened under its matching previous backend. The candidate readiness endpoint rejects both restored old schemas. [Machine-readable evidence](../../pnec-rc-evidence/sqlite-rehearsal.json)

This tests the production database engine with synthetic data. The exact host SQLite patch level and actual backups remain operator checks.

## Local evidence

- [Before mobile Arabic neighborhood](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/compare/neighborhood-390-before.png) and [after](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/compare/neighborhood-390-after.png)
- [Before desktop Arabic calendar](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/compare/calendar-1440-before.png) and [after](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/compare/calendar-1440-after.png)
- [Mobile tip and featured event](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/screens/chromium/home-ar-390.png), [tablet weekly editor](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/screens/chromium/tip-editor-768.png), [account theme](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/screens/chromium/account-theme.png), and [checklist PDF](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/screens/chromium/print-checklist.pdf)
- [Frontend undeployed files](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/frontend-undeployed.txt) and [backend comparison with the production release record](/Users/samanviyachareni/PNEC-Workspace/pnec-rc-evidence/backend-vs-production.txt)

Pending scope includes remaining legacy English content, native-speaker and editorial validation of translated safety guidance, real device voices and assistive-technology review. Existing controlled fixture tests verify language selection, direction, compatible voice routing and missing-voice status. External partners, Docs authorization, social accounts, real roles and release operations have separate owner decisions in the review packet.

## Regression results

| Verification | Result |
| --- | --- |
| Backend pytest | 218 cases passed, including existing role gates, palette ownership, event promotion, weekly scheduling, authorization, persistence, and Pacific time transitions |
| Frontend build, unit, and release suites | Jekyll and 41 HTML local-link checks passed. 11 JavaScript and 10 release checks passed |
| Navigation and screens | 102 navigation and 160 redesign checks, eight theme presets, and login and Helper Bot regressions passed |
| Events and weekly editor | All three engines passed mobile, tablet and desktop feature fixtures. A separate Chromium run passed public calendar, keyboard, error/retry and administrator CRUD against disposable Flask. The staff dashboard and translated published tip also passed against the same local backend |
| Persistence, print and locale voices | Chromium, Firefox and WebKit passed guest reloads, print, and the translated sample-voice checks. Each engine verified checklist and theme persistence across two fresh browser contexts. Helper Bot browser fixtures verified all six site languages |
| Cross-browser route matrix | 1,242 passed across Chromium, Firefox and WebKit. Each engine tested 23 major routes at three widths in six languages |
| Accessibility | 103 configurations with zero axe violations and all 113 deferred contrast samples verified |
| Locale coverage | The Chromium fallback inventory found visible English text on 18 tested routes in Spanish and 22 each in Hindi, Korean, Arabic and Mandarin. Core flows are translated. Complete legacy-body localization is still open |

The full route, viewport and language matrix is stored as `matrix-chromium.json`, `matrix-firefox.json`, and `matrix-webkit.json` in the evidence directory. Each includes the status, language and direction, document overflow, browser errors, and a visible English fallback count for each case. This count includes shared interface content and does not claim editorial completeness.
