# Issue #59 Phase 8 local release evidence

Starting revisions are frontend `eeba354f53b8a35ac21b95fe6afcc40a28f4029c` and backend `d06c219cb6d7d6448142b2a01c2e3b26ffe186d7`. The `recovery/issue-59-pre-phase-8` refs preserve both tips. The candidate preserves earlier work, approved Builder exports and the Phase 7 fallback allowlist.

## Authenticated localization and API feedback

The local browser audit uses bearer identities issued by a marked, disposable Flask service and SQLite database, with external requests blocked. It covers profile, preferences, dashboard, checklist, volunteer, neighborhood, event management and the legacy admin announcement modal. It runs in English, Spanish, Hindi, Korean, Arabic and Mandarin for resident, volunteer-as-resident, coordinator, staff and administrator. It verifies account state, direction, authorized visibility and renders a per-language, per-role fallback inventory.

The implementation localizes protected labels, account and password recovery statuses, announcement and event modal actions, late-rendered administrator edit controls, checklist status, staff metrics and protected community form labels. Authenticated errors use known codes and safe localized text. Unknown response details stay out of the affected UI. Themes, weekly tips, events, announcements, checklists, quiz and password-reset failures gained compatible codes. Existing clients still receive their prior English fields and HTTP statuses. The principal request mapper handles invalid credentials, account lockout, duplicate accounts, expired sessions, permission failures, missing records, conflicts, timeouts, unreadable bodies and network/server errors. The browser audit checks actual invalid submissions for themes, events, checklists, quizzes, tips and announcements in each language. The delayed focus test exercises the same race against the original and current builds.

The final audit passed **240 authenticated route visits** and **36 real rejected form submissions**. The non-English authenticated inventory fell from 2,277 observed fallback instances in the first Phase 8 scan to 1,344. The remaining 64 distinct sources comprise 59 safety-sensitive passages, four identifiers, and one local fixture exception. There were zero eligible or unclassified fallbacks in that marked scope. The public scan retained the 1,076 classified Phase 7 fallbacks with zero unexpected entries. [Authenticated inventory](../../pnec-phase-8-evidence/auth-fallback-classification.json) · [Public inventory](../../pnec-phase-8-evidence/public-localization.json)

This audit covers settled browser states and selected interactions at desktop width. Exhaustive localization still needs the dedicated volunteer and neighborhood administration tools, the legacy dashboard's other tabs and forms, and remaining dynamic feedback in separate API workers. Full route-and-operation RBAC coverage and an exhaustive credential-exposure audit have also not been established. These are technical gaps.

## Helper Bot timing defect

The Phase 7 panel open path scheduled composer focus after 80 ms. On desktop the composer stays focusable behind expanded settings. Opening settings within that window focused the dismissal control, then the pending timer stole focus back. The revised browser test opens the panel, expands it and opens settings in one task, advances the browser clock 100 ms and asserts the close control still owns focus. It fails against the Phase 7 artifact and passes against the Phase 8 build. Phase 8 focuses the active pane immediately. There is no increased timeout.

## Verification

| Check | Local evidence |
| --- | --- |
| Backend | 218 passing tests in `backend-deliverable.log`. Existing deprecation warnings are recorded. |
| Frontend release suite | All 10 scripts passed in `release-deliverable.log`. Targeted fixes recovered the quiz's actionable error and changed the checklist assertion to verify safe text and retry without displaying a fixture's raw diagnostic. |
| Frontend JavaScript | 11 passing tests in `node.log`. |
| Cross-browser | 414 route/locale/viewport checks per engine, 1,242 combined. See `matrix-*.json`. |
| Accessibility | 103 configurations, zero axe violations and 113 verified contrast samples. See `accessibility/accessibility-results.json`. |
| Focus | `helper-baseline-reproduction.log`, `helper-final.log` and `combined.log` record the baseline reproduction and isolated and combined runs. |
| Production-configured Jekyll | `production-deliverable.log` verifies the artifact, internal links and configuration. |
| Data and authorization | Disposable SQLite authentication, checklist persistence and protected APIs were exercised in the release and backend suites. The schema and migrations are unchanged, so the previous rollback rehearsal remains applicable. |

## Review and release tracking

The [119-item checklist](ISSUE-59-RELEASE-CHECKLIST.md) records 73 implemented and locally verified, 6 awaiting editorial review, 26 awaiting stakeholder approval, 5 awaiting physical-device testing, 5 awaiting production operator access, 1 deployment-dependent and 3 incomplete technical items. See the [reviewer instructions](ISSUE-59-PHASE-8-REVIEW.md) for the preserved 890 safety drafts, review steps and physical-device tests.

Local ancestry checks show frontend `9a82324` (#8) is an ancestor of `c5cfd07` (#9), and both precede Phase 8. Backend `4069dab` (#3) is an ancestor of the local backend candidate. Once publication is authorized, review #8 first, preserve or explicitly reconcile its ancestry, and retarget #9 only after Phase 1 is reachable from main. Attach the later frontend commits to the #9 lineage. Backend #3 can be reviewed independently with its subsequent local commits. The operator should verify backups and schema against the approved backend SHA, release backend first, then frontend, and retain the preceding artifacts for rollback. [Release and rollback plan](ISSUE-59-RELEASE-CANDIDATE.md#proposed-integration-and-release-sequence)

All work remained local. Exact final commits, changed files, and verification logs live under the sibling `pnec-phase-8-evidence` folder. [Commit manifest](../../pnec-phase-8-evidence/commits.txt)
