# Issue #59 approval packet

The [consolidated Phase 9 evidence](ISSUE-59-PHASE-9E.md#phase-9-consolidated-verification) records the full regression run and the remaining admin interaction gaps.

The [Phase 9E report](ISSUE-59-PHASE-9E.md) records the restored FAQ and media deletion routes and current AI editor localization evidence. Remaining admin variants keep the technical item open.

The [Phase 9D report](ISSUE-59-PHASE-9D.md) records the pre-edit source audit and expanded six-locale verification. The complete admin localization requirement remains open.

The [Phase 9C report](ISSUE-59-PHASE-9C.md) records the localized native dialogs and offline interaction coverage. Dedicated admin localization remains a technical release item.

The [Phase 9B verification](ISSUE-59-PHASE-9B.md) provides the completed positive authorization matrix and expanded six-language interaction evidence. Dedicated localization remains a technical item. The redacted Events Portfolio owner report remains private and local.

The release candidate keeps the existing navigation categories, URLs, and access boundaries. These decisions remain with their owners. Screenshots and logs live in the sibling `pnec-rc-evidence` directory.

| Reviewer | Decision requested | Evidence |
| --- | --- | --- |
| Terri | Confirm menu labels, group order, and desktop and mobile placement. Check the entry points for preparedness, events, and guest Preferences. | [Navigation proposal](ISSUE-59-NAVIGATION-REVIEW.md) and homepage screenshots |
| Mr. Mortensen | Review the green/orange palette, homepage hierarchy, event placement, preparedness disclosures, and print presentation. | [Phase 1 comparisons](issue-59-evidence/README.md) and candidate homepage and print screenshots |
| Samarth | Confirm Builder ownership for Events presentation and approve the remaining PNEC adapters for interactive behavior and older pages. | [Builder contract](OCS-UI-BUILDER-INTEGRATION.md) and [Events implementation](ISSUE-59-EVENTS-TIPS.md) |
| Isha and Rigved | Agree on stable source IDs, time zones, ambiguous wall times, optional end times, event ownership, update cadence, cancellations, and attribution before connecting a partner feed. | [Event exchange interface](ISSUE-59-EVENTS-TIPS.md#events-interface-for-review-with-isha-and-rigved) and calendar detail captures |
| Mateo | Choose permission-free copy/paste into Docs or request a direct export review. Direct export would require Google authorization and an approved per-file scope. | [Docs options](ISSUE-59-EVENTS-TIPS.md#events-interface-for-review-with-isha-and-rigved) |
| Dylan and Rhudra | Confirm staff tip publication versus administrator-only Events and announcements, verify guidance for changing coordinator assignments, and decide whether volunteering needs a separate role. | [RBAC evidence](ISSUE-59-PHASE-2-RESULTS.md), synthetic authorization tests and dashboard screenshots |
| Editorial and language reviewers | Confirm FEMA and Ready.gov sources, review historical private tip copy, and approve translations before editorial publication. Review English fallbacks and mixed-language speech with native speakers and assistive technology users. | [Tip source and workflow review](ISSUE-59-EVENTS-TIPS.md#weekly-tip-source-review-and-publishing), tip editor and Arabic home captures |

Phase 5 screenshots, migration evidence, qualified translation review and device checks are cross-referenced in the [Phase 5 evidence report](ISSUE-59-PHASE-5.md). Review generated emergency guidance in each translation and preserve the language boundaries for proper names and user-entered copy.

The [Phase 6 report](ISSUE-59-PHASE-6.md) adds physical-device test instructions, [safety translation drafts](ISSUE-59-SAFETY-TRANSLATION-DRAFTS.md) and [provider research](ISSUE-59-CPT-AND-SOCIAL.md).

The [Phase 7 report](ISSUE-59-PHASE-7.md) links the safety-review drafts. Native readers should verify the new catalog copy, and qualified reviewers should compare each emergency draft with the original in its page context.

The [Phase 8 reviewer instructions](ISSUE-59-PHASE-8-REVIEW.md) add role-specific decisions, the emergency translation index and physical-device checks.

The [Phase 9 admin inventory](ISSUE-59-ADMIN-LOCALIZATION.md) and [authorization matrix](ISSUE-59-RBAC-MATRIX.md) document what is ready for editorial and permission review and where fixture coverage is still open. The Events Portfolio owner should review the separate [redacted credential findings](ISSUE-59-CREDENTIAL-AUDIT.md).

## Calendar and localization details to review

Calendar template links now use backend-derived UTC instants when available. An optional end time still defaults to one editable hour in the exported calendar entry. The existing Pacific wall-clock model resolves repeated autumn hours to the earlier occurrence. Scheduling the later occurrence requires an explicit storage and input design. New spring-forward hours that do not exist in Pacific time are rejected.

The principal navigation and more of the calendar, tip editor, account entry points, and Helper Bot shell are translated in the supported locales. The live app labels available localized content and retains English for older copy that lacks a translation. User-generated text and external documents retain their source language.
