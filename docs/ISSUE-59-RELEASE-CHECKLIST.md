# Issue #59 release candidate checklist

The snapshot column is the read-only Issue #59 state. The candidate column reconciles evidence from the prior phases and this local release candidate. Technical findings and human release gates remain separate.


Current reconciliation records 75 implemented and locally verified, 1 technically incomplete, 6 awaiting editorial review, 26 awaiting stakeholder approval, 5 awaiting physical-device testing, 5 awaiting production operator verification, and 1 deployment-dependent. Phase 9 verified its defined interaction fixtures. Subsequent work identified eligible admin interface states outside that evidence. [Consolidated Phase 9 evidence](ISSUE-59-PHASE-9E.md#phase-9-completion)

## Website Design & User Experience

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Make the website feel approachable rather than overwhelming or burdensome. | Open | **Awaiting stakeholder approval.** Compact navigation, content groups and preferences are implemented. Mr. Mortensen and Terri own design and navigation acceptance. |
| Make pages more attractive, compact, and easier to navigate. | Checked | **Implemented and locally verified.** Frontend Phase 1 draft #8; compact layout locally tested |
| Reduce unnecessary text, whitespace, and scrolling. | Checked | **Implemented and locally verified.** Frontend Phase 1 draft #8; compact layout locally tested |
| Consolidate related content into compact, organized hubs. | Checked | **Implemented and locally verified.** Frontend Phase 1 draft #8; compact layout locally tested |
| Improve visual hierarchy, readability, and accessibility. | Open | **Awaiting stakeholder approval.** Local browser and rendered contrast checks cover the candidate. Design acceptance and physical assistive-technology review remain. |
| Review Rigved’s [Poway Veterans Organization website](https://pvo.opencodingsociety.com/) for design inspiration and agree which navigation and layout patterns to adopt. | Open | **Awaiting stakeholder approval.** Open — acceptance or further work required |
| Improve desktop and mobile layouts. | Checked | **Implemented and locally verified.** Frontend Phase 1 draft #8; compact layout locally tested |
| Strictly use OCS Toolkit, OCS Grammar, and existing reusable components. | Open | **Awaiting stakeholder approval.** Shared grammar, layout and Events and preparedness Builder exports are preserved. Samarth reviews remaining compatibility adapters. |
| Preserve all existing website functionality. | Open | **Implemented and locally verified.** Consolidated ancestry and regression tested. External integrations and production account scenarios were outside local verification. |

## Default Theme & Personal Preferences

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Redesign the default theme using multiple complementary shades of green. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Incorporate orange accents for important actions and highlights. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Maintain accessible color contrast. | Open | **Implemented and locally verified.** Axe matrix and supplemental rendered checks recorded. Human screen-reader and device checks remain. |
| Ensure the Helper Bot icon and floating buttons match the active theme. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Improve the personal preferences interface. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Extend the existing theme picker into a custom theme maker. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Allow users to customize primary, secondary, accent, background, and text colors. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Provide a live preview for existing custom colors | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Extend the live preview to all custom-theme tokens. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Allow users to name, save, edit, delete, and reuse personal themes. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Verify preference persistence after refreshing and signing back in. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Track the number of saved custom themes for CPT data. | Checked | **Implemented and locally verified.** Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |

## Events & Calendar

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify the public calendar’s month and day selection and empty state | Checked | **Implemented and locally verified.** Public — calendar release evidence |
| Recheck the calendar with populated, upcoming and archived event fixtures. | Open | **Implemented and locally verified.** Calendar fixture CRUD, reload and UTC transition/export tests. Past/archived navigation retained. |
| Add an attractive upcoming-event banner to the homepage. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Make the banner automatically display upcoming or important events from the database. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Make banners clickable and link directly to the relevant event. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Allow administrators to designate featured events. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Automatically remove expired event banners. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Add Google Calendar integration. | Open | **Awaiting stakeholder approval.** Existing account-free template retained and hardened with UTC export instants; authenticated sync requires a decision and permission. |
| Allow users to export individual events to Google Calendar. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Include links back to the original PNEC event. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Investigate Google Docs event export as requested by Mateo. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Track total, upcoming, completed, and categorized event counts. | Checked | **Implemented and locally verified.** Role-gated local aggregates use database records and expose no resident identifiers. |
| Investigate event sharing between PNEC and PVO. | Checked | **Implemented and locally verified.** Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Coordinate compatible event data formats with Rigved. | Open | **Awaiting stakeholder approval.** Open — agreement with Isha and Rigved required |

## Languages & Accessibility

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify existing English and Spanish translations. | Open | **Implemented but awaiting editorial review.** Phase 7 covers the previously audited eligible Spanish strings. Native-language review and unobserved interaction states remain. |
| Add Hindi. | Open | **Implemented but awaiting editorial review.** Phase 7 catalog and browser coverage verify audited Hindi content. Safety drafts and native review remain. |
| Add Korean. | Open | **Implemented but awaiting editorial review.** Phase 7 catalog and browser coverage verify audited Korean content. Safety drafts and native review remain. |
| Add Arabic. | Open | **Implemented but awaiting editorial review.** Phase 7 catalog and browser coverage verify audited Arabic content and RTL. Safety drafts and native review remain. |
| Add Mandarin Chinese. | Open | **Implemented but awaiting editorial review.** Phase 7 catalog and browser coverage verify audited Mandarin content. Safety drafts and native review remain. |
| Translate navigation, buttons, forms, settings, and interface messages. | Open | **Technically incomplete.** The tested workflows pass in six locales. Follow-up covers previously English-only Admin Hub loading/retry, empty and role states, blog labels, and cover feedback. Complete evidence for remaining administrative mutations and backend-supplied settings field labels remains open. [Inventory](ISSUE-59-ADMIN-LOCALIZATION.md) · [Matrix](ISSUE-59-ADMIN-INTERACTION-MATRIX.md) |
| Support right-to-left layouts for Arabic. | Open | **Implemented and locally verified.** The three-engine route matrix and 40-route localization scans verified desktop, tablet and mobile RTL. Physical-device and assistive-technology checks remain. |
| Expand available audio-reader languages and voices. | Open | **Awaiting physical-device testing.** Phase 5 verifies per-language selection, reload and reset. Physical-device voice availability remains open. |
| Allow users to select available browser voices for the active language | Checked | **Implemented and locally verified.** Verified previously — see Issue #59 evidence |
| Ensure text-to-speech follows the selected language. | Open | **Awaiting physical-device testing.** Phase 5 verifies per-language preferences in browser fixtures. Audible speech and assistive technology remain open. |
| Ensure Helper Bot speech supports the selected language where available. | Open | **Awaiting physical-device testing.** Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Provide fallback messaging for unavailable browser voices in read-aloud and Helper Bot | Checked | **Implemented and locally verified.** Verified previously — see Issue #59 evidence |
| Verify missing-voice behavior across supported devices and additional languages. | Open | **Awaiting physical-device testing.** Simulated voice compatibility across three engines. Installed OS voices and human listening checks require devices. |
| Test keyboard navigation, contrast, and mobile accessibility. | Open | **Awaiting physical-device testing.** Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |

## Administration & RBAC

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Audit the existing Role-Based Access Control implementation. | Open | **Implemented and locally verified.** Phase 2 protections tested; existing Events production guard verified by prior release |
| Verify resident, volunteer, coordinator, and administrator permissions. | Open | **Implemented and locally verified.** Tested guests and all four stored roles. Volunteer signup uses an authenticated resident account. Separate role policy needs Dylan and Rhudra. |
| Enforce administrator authorization on backend event writes | Checked | **Implemented and locally verified.** Phase 2 protections tested; existing Events production guard verified by prior release |
| Verify backend enforcement across the full role and operation matrix. | Open | **Implemented and locally verified.** Phase 9B maps all 178 permitted role-operation cells to successful local fixtures and records denials, state immutability and conditional draft visibility. [Matrix](ISSUE-59-RBAC-MATRIX.md) |
| Verify administrative dashboard functionality. | Open | **Implemented and locally verified.** Phase 7 tested localized staff/editor workflows, separate administrative routes and real synthetic calendar CRUD. Operator acceptance remains. |
| Verify event and announcement management permissions. | Open | **Implemented and locally verified.** Local role guards, actual calendar writes and announcement regressions exercise resident, coordinator, staff and administrator boundaries. |
| Test unauthorized access attempts. | Open | **Implemented and locally verified.** Phase 2 protections tested; existing Events production guard verified by prior release |
| Ensure credentials and private account information are never committed to GitHub. | Open | **Implemented and locally verified.** Redacted PNEC release-candidate audit, filesystem and history scans, and production artifact canaries. The separate Events Portfolio findings require action by that repository’s owner. [Credential audit](ISSUE-59-CREDENTIAL-AUDIT.md) |
| Coordinate RBAC improvements with Dylan and Rhudra. | Open | **Awaiting stakeholder approval.** Open — acceptance or further work required |
| Verify whether Terri already has an administrator account. | Open | **Awaiting production operator access.** Authorized production operator verification required. |
| Verify whether Toby already has an administrator account. | Open | **Awaiting production operator access.** Authorized production operator verification required. |
| Securely provision authorized administrator accounts if needed. | Open | **Awaiting production operator access.** Account-owner and production-operator approval required. |

## Weekly Preparedness Tips

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify homepage rendering of published tips and the evergreen fallback in existing frontend test coverage | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Recheck homepage display and fallback on desktop and mobile for this update. | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Review existing tips for accuracy using reliable emergency preparedness sources. | Open | **Implemented but awaiting editorial review.** Public tip and built-in rotation reviewed; private records need editorial review |
| Allow administrators to create and edit weekly tips. | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Allow administrators to schedule and publish tips. | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Persist weekly tips through the authorized publishing API | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Support translated weekly tips. | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Load the current published weekly tip automatically on the homepage | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |
| Keep the weekly tip section compact and readable. | Checked | **Implemented and locally verified.** Public base feed / Phase 3 verified editor and presentation |

## Preparedness Checklist

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Investigate and fix the checklist print button. | Checked | **Implemented and locally verified.** Phase 2 tested print or persistence; existing production persistence evidence |
| Create a clean, printer-friendly layout. | Checked | **Implemented and locally verified.** Phase 2 tested print or persistence; existing production persistence evidence |
| Remove navigation, chatbot controls, and unnecessary decorations from printed pages. | Checked | **Implemented and locally verified.** Phase 2 tested print or persistence; existing production persistence evidence |
| Preserve checklist categories and checked items when printing. | Checked | **Implemented and locally verified.** Phase 2 tested print or persistence; existing production persistence evidence |
| Verify printing on desktop and mobile. | Checked | **Implemented and locally verified.** Phase 2 tested print or persistence; existing production persistence evidence |
| Verify checklist save and retrieval using the guest and authenticated implementation and existing persistence evidence | Checked | **Implemented and locally verified.** Phase 2 tested print or persistence; existing production persistence evidence |
| Repeat guest reload and authorized synthetic-account save and retrieval checks on desktop and mobile. | Open | **Implemented and locally verified.** Prior release candidate verified guest reload and authenticated cross-context persistence in three browsers. Phase 6 release regressions passed against disposable data. |

## Social Media Integration

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Identify social media platforms used by PNEC. | Open | **Implemented and locally verified.** Local Contact page links Facebook, LinkedIn and X. Account control still requires owner confirmation. |
| Research official APIs and their requirements. | Open | **Implemented and locally verified.** [Provider documentation review](ISSUE-59-CPT-AND-SOCIAL.md#social-api-research) records API scope, access, restrictions and available pricing. |
| Investigate publishing events, announcements, and preparedness tips. | Open | **Implemented and locally verified.** [Copy-only preview proposal](ISSUE-59-CPT-AND-SOCIAL.md#social-api-research) awaits workflow, account ownership and editorial approval. |
| Create an administrator-controlled publishing workflow. | Open | **Awaiting stakeholder approval.** Open — separate social platform scope and approval |
| Include post previews and explicit approval before publishing. | Open | **Awaiting stakeholder approval.** Open — separate social platform scope and approval |
| Include links back to the PNEC website. | Open | **Awaiting stakeholder approval.** Open — separate social platform scope and approval |
| Securely handle API credentials and authorization tokens. | Open | **Awaiting stakeholder approval.** Open — separate social platform scope and approval |
| Document platform restrictions, costs, and required permissions. | Open | **Implemented and locally verified.** [Research](ISSUE-59-CPT-AND-SOCIAL.md#social-api-research) records public limits and pricing. Account-specific terms need operator confirmation. |
| Obtain organizational approval before connecting or posting to real accounts. | Open | **Awaiting stakeholder approval.** Open — separate social platform scope and approval |

## CPT & Data Plan

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify that the existing CPT evaluation and data plan cover current features. | Open | **Implemented and locally verified.** [CPT evidence](ISSUE-59-CPT-AND-SOCIAL.md#cpt-data-and-implementation) maps real models and APIs to tests. Individual issue attribution needs source records. |
| Document meaningful lists, parameters, procedures, sequencing, selection, and iteration. | Open | **Implemented and locally verified.** [CPT evidence](ISSUE-59-CPT-AND-SOCIAL.md#cpt-data-and-implementation) identifies Events validation and aggregate procedures and collection processing. |
| Document inputs, outputs, data storage, and processing. | Open | **Implemented and locally verified.** [CPT evidence](ISSUE-59-CPT-AND-SOCIAL.md#cpt-data-and-implementation) records schema, endpoints, inputs and outputs. |
| Collect calendar event counts. | Checked | **Implemented and locally verified.** Phase 2 database-backed metrics and Phase 3 API documentation; no production collection |
| Collect saved custom theme counts. | Checked | **Implemented and locally verified.** Phase 2 database-backed metrics and Phase 3 API documentation; no production collection |
| Identify other useful, privacy-conscious data metrics. | Open | **Implemented and locally verified.** Existing event category and status breakdowns and total saved themes are documented. New production collection would require a reviewed purpose and privacy scope. |
| Update the database model and API documentation as features change. | Open | **Implemented and locally verified.** Phase 2 database-backed metrics and Phase 3 API documentation; no production collection |
| Identify each team member's individual CPT-worthy code contributions. | Open | **Awaiting stakeholder approval.** Local Git and portfolio evidence verified where available. Individual contribution issues and team-member attribution remain to verify. |
| Verify Joan's Database Models homework against actual PNEC models. | Open | **Awaiting stakeholder approval.** Open — acceptance or further work required |
| Ensure each team member can explain their own code without notes or assistance. | Open | **Awaiting stakeholder approval.** Open — acceptance or further work required |
| Prepare individual CPT demonstration evidence. | Open | **Awaiting stakeholder approval.** Open — acceptance or further work required |

## Team Collaboration — Human Tasks

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Contact Dylan regarding RBAC. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Contact Rhudra regarding RBAC. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Contact Rigved regarding PVO and shared events. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Discuss event-sharing requirements with Rigved. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Confirm Terri and Toby's administrator access requirements. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Obtain Terri's approval for navigation and submenu changes. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Confirm social media platform requirements and permissions. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Review proposed design changes with Mr. Mortensen. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |
| Coordinate OCS Toolkit and Grammar implementation with Samarth. | Open | **Awaiting stakeholder approval.** Open — human coordination or approval |

## Testing & Deployment

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Run frontend regression tests. | Checked | **Implemented and locally verified.** Phase 7 final release suite and cross-browser results are documented. |
| Run backend regression tests. | Checked | **Implemented and locally verified.** Phase 7 backend suite covered 218 tests against synthetic data. |
| Test new database models and migrations. | Checked | **Implemented and locally verified.** Local Phase 1–3 regression or documentation evidence; see results |
| Verify existing production data is preserved. | Open | **Awaiting production operator access.** Synthetic migration comparison passed for original tables and foreign keys. Actual production rows were outside the authorized scope. |
| Test desktop and mobile functionality. | Open | **Implemented and locally verified.** Phase 7 final matrix runs Firefox, Chromium and WebKit at mobile, tablet and desktop sizes. |
| Test themes, languages, and audio-reader functionality. | Open | **Implemented and locally verified.** Phase 7 includes theme persistence, localization and speech browser fixtures. Installed voice and screen-reader checks need physical devices. |
| Test calendar integration and event banners. | Checked | **Implemented and locally verified.** Phase 7 real disposable SQLite CRUD, Google Calendar export fixtures and three-browser event banner tests. |
| Test administrator and resident permissions. | Open | **Implemented and locally verified.** [Phase 6](ISSUE-59-PHASE-6.md) passed expanded backend role assertions and local authenticated browser release tests. |
| Capture before-and-after screenshots. | Checked | **Implemented and locally verified.** Arabic Settings and Volunteer screenshots at 390, 768 and 1440 px are linked in Phase 7. |
| Verify database backups and rollback procedures before production deployment. | Open | **Awaiting production operator access.** Phase 5 verified both pre-upgrade rollback restores and post-upgrade persistence restores using synthetic records. Production backups remain an operator gate. |
| Verify production functionality after approved deployment. | Open | **Deployment-dependent.** Deployment-dependent and outside this local task. |
| Update project documentation. | Open | **Implemented and locally verified.** [Phase 7](ISSUE-59-PHASE-7.md) records classification, tests, cleanup decisions and remaining approval gates. |
| Obtain required team reviews and approvals. | Open | **Awaiting stakeholder approval.** Open — acceptance or further work required |
