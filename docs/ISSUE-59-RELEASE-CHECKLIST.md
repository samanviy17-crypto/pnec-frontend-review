# Issue #59 release candidate checklist

The snapshot column is the read-only Issue #59 state. The candidate column reconciles evidence from the prior phases and this local release candidate. Technical findings and human release gates remain separate.


## Website Design & User Experience

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Make the website feel approachable rather than overwhelming or burdensome. | Open | Open — acceptance or further work required |
| Make pages more attractive, compact, and easier to navigate. | Checked | Frontend Phase 1 draft #8; compact layout locally tested |
| Reduce unnecessary text, whitespace, and scrolling. | Checked | Frontend Phase 1 draft #8; compact layout locally tested |
| Consolidate related content into compact, organized hubs. | Checked | Frontend Phase 1 draft #8; compact layout locally tested |
| Improve visual hierarchy, readability, and accessibility. | Open | Open — acceptance or further work required |
| Review Rigved’s [Poway Veterans Organization website](https://pvo.opencodingsociety.com/) for design inspiration and agree which navigation and layout patterns to adopt. | Open | Open — acceptance or further work required |
| Improve desktop and mobile layouts. | Checked | Frontend Phase 1 draft #8; compact layout locally tested |
| Strictly use OCS Toolkit, OCS Grammar, and existing reusable components. | Open | Open — acceptance or further work required |
| Preserve all existing website functionality. | Open | Consolidated ancestry and regression tested. External integrations and production account scenarios were outside local verification. |

## Default Theme & Personal Preferences

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Redesign the default theme using multiple complementary shades of green. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Incorporate orange accents for important actions and highlights. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Maintain accessible color contrast. | Open | Axe matrix and supplemental rendered checks recorded. Human screen-reader and device checks remain. |
| Ensure the Helper Bot icon and floating buttons match the active theme. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Improve the personal preferences interface. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Extend the existing theme picker into a custom theme maker. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Allow users to customize primary, secondary, accent, background, and text colors. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Provide a live preview for existing custom colors | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Extend the live preview to all custom-theme tokens. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Allow users to name, save, edit, delete, and reuse personal themes. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Verify preference persistence after refreshing and signing back in. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |
| Track the number of saved custom themes for CPT data. | Checked | Phase 1 draft / Phase 2 cross-device and contrast verification; CPT counts in Phase 2 |

## Events & Calendar

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify the public calendar’s month and day selection and empty state | Checked | Public — calendar release evidence |
| Recheck the calendar with populated, upcoming and archived event fixtures. | Open | Calendar fixture CRUD, reload and UTC transition/export tests. Past/archived navigation retained. |
| Add an attractive upcoming-event banner to the homepage. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Make the banner automatically display upcoming or important events from the database. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Make banners clickable and link directly to the relevant event. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Allow administrators to designate featured events. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Automatically remove expired event banners. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Add Google Calendar integration. | Open | Existing account-free template retained and hardened with UTC export instants; authenticated sync requires a decision and permission. |
| Allow users to export individual events to Google Calendar. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Include links back to the original PNEC event. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Investigate Google Docs event export as requested by Mateo. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Track total, upcoming, completed, and categorized event counts. | Checked | Role-gated local aggregates use database records and expose no resident identifiers. |
| Investigate event sharing between PNEC and PVO. | Checked | Phase 3 tested or investigated in review; partner and direct Docs connections await approval |
| Coordinate compatible event data formats with Rigved. | Open | Open — agreement with Isha and Rigved required |

## Languages & Accessibility

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify existing English and Spanish translations. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Add Hindi. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Add Korean. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Add Arabic. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Add Mandarin Chinese. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Translate navigation, buttons, forms, settings, and interface messages. | Open | [Phase 5](ISSUE-59-PHASE-5.md) reduced marked English fallbacks in every non-English locale. Legacy and dynamic gaps and native review remain. |
| Support right-to-left layouts for Arabic. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Expand available audio-reader languages and voices. | Open | Phase 5 verifies per-language selection, reload and reset. Physical-device voice availability remains open. |
| Allow users to select available browser voices for the active language | Checked | Verified previously — see Issue #59 evidence |
| Ensure text-to-speech follows the selected language. | Open | Phase 5 verifies per-language preferences in browser fixtures. Audible speech and assistive technology remain open. |
| Ensure Helper Bot speech supports the selected language where available. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |
| Provide fallback messaging for unavailable browser voices in read-aloud and Helper Bot | Checked | Verified previously — see Issue #59 evidence |
| Verify missing-voice behavior across supported devices and additional languages. | Open | Simulated voice compatibility across three engines. Installed OS voices and human listening checks require devices. |
| Test keyboard navigation, contrast, and mobile accessibility. | Open | Phase 2 tested in browser/axe fixtures; native copy and device/assistive-tech checks remain |

## Administration & RBAC

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Audit the existing Role-Based Access Control implementation. | Open | Phase 2 protections tested; existing Events production guard verified by prior release |
| Verify resident, volunteer, coordinator, and administrator permissions. | Open | Open — acceptance or further work required |
| Enforce administrator authorization on backend event writes | Checked | Phase 2 protections tested; existing Events production guard verified by prior release |
| Verify backend enforcement across the full role and operation matrix. | Open | Focused application and browser role regression verified independently. Proposed policy changes and full environment review require role-owner agreement. |
| Verify administrative dashboard functionality. | Open | Role-gated dashboard access, staffing tools, CPT aggregates and weekly editor exercised locally. Final operator acceptance remains. |
| Verify event and announcement management permissions. | Open | Phase 2 protections tested; existing Events production guard verified by prior release |
| Test unauthorized access attempts. | Open | Phase 2 protections tested; existing Events production guard verified by prior release |
| Ensure credentials and private account information are never committed to GitHub. | Open | Open — acceptance or further work required |
| Coordinate RBAC improvements with Dylan and Rhudra. | Open | Open — acceptance or further work required |
| Verify whether Terri already has an administrator account. | Open | Open — acceptance or further work required |
| Verify whether Toby already has an administrator account. | Open | Open — acceptance or further work required |
| Securely provision authorized administrator accounts if needed. | Open | Open — acceptance or further work required |

## Weekly Preparedness Tips

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify homepage rendering of published tips and the evergreen fallback in existing frontend test coverage | Checked | Public base feed / Phase 3 verified editor and presentation |
| Recheck homepage display and fallback on desktop and mobile for this update. | Checked | Public base feed / Phase 3 verified editor and presentation |
| Review existing tips for accuracy using reliable emergency preparedness sources. | Open | Public tip and built-in rotation reviewed; private records need editorial review |
| Allow administrators to create and edit weekly tips. | Checked | Public base feed / Phase 3 verified editor and presentation |
| Allow administrators to schedule and publish tips. | Checked | Public base feed / Phase 3 verified editor and presentation |
| Persist weekly tips through the authorized publishing API | Checked | Public base feed / Phase 3 verified editor and presentation |
| Support translated weekly tips. | Checked | Public base feed / Phase 3 verified editor and presentation |
| Load the current published weekly tip automatically on the homepage | Checked | Public base feed / Phase 3 verified editor and presentation |
| Keep the weekly tip section compact and readable. | Checked | Public base feed / Phase 3 verified editor and presentation |

## Preparedness Checklist

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Investigate and fix the checklist print button. | Checked | Phase 2 tested print or persistence; existing production persistence evidence |
| Create a clean, printer-friendly layout. | Checked | Phase 2 tested print or persistence; existing production persistence evidence |
| Remove navigation, chatbot controls, and unnecessary decorations from printed pages. | Checked | Phase 2 tested print or persistence; existing production persistence evidence |
| Preserve checklist categories and checked items when printing. | Checked | Phase 2 tested print or persistence; existing production persistence evidence |
| Verify printing on desktop and mobile. | Checked | Phase 2 tested print or persistence; existing production persistence evidence |
| Verify checklist save and retrieval using the guest and authenticated implementation and existing persistence evidence | Checked | Phase 2 tested print or persistence; existing production persistence evidence |
| Repeat guest reload and authorized synthetic-account save and retrieval checks on desktop and mobile. | Open | Open — acceptance or further work required |

## Social Media Integration

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Identify social media platforms used by PNEC. | Open | Open — separate social platform scope and approval |
| Research official APIs and their requirements. | Open | Open — separate social platform scope and approval |
| Investigate publishing events, announcements, and preparedness tips. | Open | Open — separate social platform scope and approval |
| Create an administrator-controlled publishing workflow. | Open | Open — separate social platform scope and approval |
| Include post previews and explicit approval before publishing. | Open | Open — separate social platform scope and approval |
| Include links back to the PNEC website. | Open | Open — separate social platform scope and approval |
| Securely handle API credentials and authorization tokens. | Open | Open — separate social platform scope and approval |
| Document platform restrictions, costs, and required permissions. | Open | Open — separate social platform scope and approval |
| Obtain organizational approval before connecting or posting to real accounts. | Open | Open — separate social platform scope and approval |

## CPT & Data Plan

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Verify that the existing CPT evaluation and data plan cover current features. | Open | Open — acceptance or further work required |
| Document meaningful lists, parameters, procedures, sequencing, selection, and iteration. | Open | Open — acceptance or further work required |
| Document inputs, outputs, data storage, and processing. | Open | Open — acceptance or further work required |
| Collect calendar event counts. | Checked | Phase 2 database-backed metrics and Phase 3 API documentation; no production collection |
| Collect saved custom theme counts. | Checked | Phase 2 database-backed metrics and Phase 3 API documentation; no production collection |
| Identify other useful, privacy-conscious data metrics. | Open | Open — acceptance or further work required |
| Update the database model and API documentation as features change. | Open | Phase 2 database-backed metrics and Phase 3 API documentation; no production collection |
| Identify each team member's individual CPT-worthy code contributions. | Open | Open — acceptance or further work required |
| Verify Joan's Database Models homework against actual PNEC models. | Open | Open — acceptance or further work required |
| Ensure each team member can explain their own code without notes or assistance. | Open | Open — acceptance or further work required |
| Prepare individual CPT demonstration evidence. | Open | Open — acceptance or further work required |

## Team Collaboration — Human Tasks

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Contact Dylan regarding RBAC. | Open | Open — human coordination or approval |
| Contact Rhudra regarding RBAC. | Open | Open — human coordination or approval |
| Contact Rigved regarding PVO and shared events. | Open | Open — human coordination or approval |
| Discuss event-sharing requirements with Rigved. | Open | Open — human coordination or approval |
| Confirm Terri and Toby's administrator access requirements. | Open | Open — human coordination or approval |
| Obtain Terri's approval for navigation and submenu changes. | Open | Open — human coordination or approval |
| Confirm social media platform requirements and permissions. | Open | Open — human coordination or approval |
| Review proposed design changes with Mr. Mortensen. | Open | Open — human coordination or approval |
| Coordinate OCS Toolkit and Grammar implementation with Samarth. | Open | Open — human coordination or approval |

## Testing & Deployment

| Issue item | Snapshot | Reconciled status |
| --- | --- | --- |
| Run frontend regression tests. | Checked | Local Phase 1–3 regression or documentation evidence; see results |
| Run backend regression tests. | Checked | Local Phase 1–3 regression or documentation evidence; see results |
| Test new database models and migrations. | Checked | Local Phase 1–3 regression or documentation evidence; see results |
| Verify existing production data is preserved. | Open | Synthetic migration comparison passed for original tables and foreign keys. Actual production rows were outside the authorized scope. |
| Test desktop and mobile functionality. | Open | Local Phase 1–3 regression or documentation evidence; see results |
| Test themes, languages, and audio-reader functionality. | Open | Phase 5 ran 1,242 cross-browser route checks, 103 axe configurations and speech fixtures. Physical listening checks remain. |
| Test calendar integration and event banners. | Checked | Local Phase 1–3 regression or documentation evidence; see results |
| Test administrator and resident permissions. | Open | Local Phase 1–3 regression or documentation evidence; see results |
| Capture before-and-after screenshots. | Checked | Local Phase 1–3 regression or documentation evidence; see results |
| Verify database backups and rollback procedures before production deployment. | Open | Phase 5 verified both pre-upgrade rollback restores and post-upgrade persistence restores using synthetic records. Production backups remain an operator gate. |
| Verify production functionality after approved deployment. | Open | Open — acceptance or further work required |
| Update project documentation. | Open | Local Phase 1–3 regression or documentation evidence; see results |
| Obtain required team reviews and approvals. | Open | Open — acceptance or further work required |
