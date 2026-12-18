# Issue #59 Phase 9B local verification

Phase 9B starts from frontend `e6a68d35b894d40f655715f6af9575c7cd937767` and backend `d4505cb2c55fa50deb991a9f25f1dbd741e5a857`. Backend verification and fixes are committed at `c6e4cfd41bfecf30a2bcbb0a952c4b6791af8b6b`. The private sibling `pnec-phase-9b-evidence` directory contains final commit references, the baseline inventories and browser evidence.

## Authorization verified locally

All 178 permitted cells in the [role-operation matrix](ISSUE-59-RBAC-MATRIX.tsv) have a passing success fixture. SQLite-backed tests assert scope, persisted data and preservation of unrelated records. Repository and content-provider tests use an in-memory adapter with outbound requests disabled. Those fixtures verify application authorization and request handling. Actual provider behavior remains an operator verification step.

The final denial suite verified 333 direct rejections or redirects. Four additional draft Blog reads returned 404 against an existing unpublished record. The matrix now reports the administrator self-deactivation denial and the restricted Blog read separately from the public read. No permissions changed.

The tests caught two defects. CMS revision history now reads the actor’s current display-name field. The editor’s unified diff now separates header and content lines, so additions and deletions are counted correctly. The frontend also separates revision history from local AI prompt history. Administrative role buttons pass stored display names as data to the dialog.

## Dedicated admin localization remains open

The 55 previously identified editor strings were addressed through catalog entries, structured bindings, localized counts, localized provider status and one literal filename exception. Offline browser fixtures now exercise populated editor, navigation, map, security and analytics states. The editor supports localized sidebar filtering, and the test cancels the publish dialog against the offline provider.

The [admin inventory](ISSUE-59-ADMIN-LOCALIZATION.md) records the paths that still need work. A reproducible example is to run the dedicated browser harness with an Arabic synthetic admin, select a file in Live Theme Editor, and trigger restore or an upload failure. The markup still contains first-party English feedback for those branches. The existing test covers the related read, diff and provider-unavailable branches. Admin Hub mutation and weekly-tip workflows also still need a complete six-locale interaction matrix. These are technical gaps and keep the localization checkbox open.

The Phase 8 review index still contains 890 emergency translation drafts. The translation changes did not activate them or change the fallback allowlist. Generated UI copy received targeted wording corrections. Native-language editorial review remains in the approval packet.

## Regression evidence

| Check | Result |
| --- | --- |
| Backend regression | 267 passed, including the authorization matrix |
| Frontend JavaScript | 11 test entries passed |
| Frontend release runner | All 10 scripts passed. The FAQ browser assertion now follows the Spanish label added by the shared catalog. |
| Cross-browser routes | Chromium, Firefox and WebKit each passed 414 cases |
| Dedicated admin interactions | Chromium, six locales, eight dedicated routes and synthetic Admin Hub workflows. See the inventory for the tested scope. |
| Events browser | Passed at 390, 768 and 1440 px, including Arabic RTL and staff tip editing |
| Accessibility | 103 automated checks, zero axe violations and 113 supplemental contrast samples |
| Production Jekyll artifact and credential scan | 40 runtime-configured pages and link checks across 41 HTML files. No scanner findings in the production-configured artifact or backend worktree. The separate portfolio owner report is private and local. |

Logs and screenshots are in `pnec-phase-9b-evidence`. The credential work and limits are in the [redacted PNEC audit](ISSUE-59-CREDENTIAL-AUDIT.md). Phase 9B changes no database schema. There were no remote or production actions.

## Release checklist

The [119-item checklist](ISSUE-59-RELEASE-CHECKLIST.md) records 75 locally verified, 6 awaiting editorial review, 26 awaiting stakeholder approval, 5 awaiting physical-device testing, 5 awaiting production operator verification, 1 deployment-dependent and 1 technically incomplete. Integration order and the required human decisions remain in the [release report](ISSUE-59-RELEASE-CANDIDATE.md) and [approval packet](ISSUE-59-REVIEW-PACKET.md).
