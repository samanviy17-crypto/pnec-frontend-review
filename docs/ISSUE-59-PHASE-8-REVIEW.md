# Phase 8 reviewer instructions

## Approved-scope decisions

| Owner | Decision and evidence |
| --- | --- |
| Terri | Approve menu grouping and order on narrow and wide screens. Confirm the administrators and the operations each needs. [Navigation review](ISSUE-59-NAVIGATION-REVIEW.md) |
| Mr. Mortensen | Review compact layout, theme presets, printable checklists and event hierarchy. [Phase 7 visuals](../../pnec-phase-7-evidence/visual) |
| Samarth | Verify existing toolkit classes, data contracts and ownership of the Events and Preparedness Builder exports. [Builder contract](OCS-UI-BUILDER-INTEGRATION.md) |
| Isha and Rigved | Agree on shared event IDs, ownership, Pacific time, cancellations and update cadence before partner integration. [Event interface](ISSUE-59-EVENTS-TIPS.md#events-interface-for-review-with-isha-and-rigved) |
| Mateo | Confirm whether copied event content meets Docs requirements or direct export needs to be scoped and authorized. [Event interface](ISSUE-59-EVENTS-TIPS.md#events-interface-for-review-with-isha-and-rigved) |
| Dylan and Rhudra | Confirm role assignments, publishing rights and coordinator boundaries. Verify whether volunteering should remain an authenticated activity or become a separate role. [Authorization evidence](ISSUE-59-PHASE-8.md) |
| Operator | Confirm the deployed schema and approved SHA. Back up the SQLite database and uploads, restore both into an isolated location, and verify integrity, relations, readiness and rollback ownership. [Release plan](ISSUE-59-RELEASE-CANDIDATE.md#proposed-integration-and-release-sequence) |

## Safety translation review

1. Open the [890-row draft index](../../pnec-phase-8-evidence/safety-review-index.tsv) and filter by language and page. The source reference identifies the exact Phase 7 draft record and its source page. Existing citations remain on the pages.
2. A native-language reviewer checks meaning, terminology, readability, direction and accessibility. Preserve proper names and official agency identifiers.
3. A qualified preparedness reviewer checks the underlying authoritative citation, current jurisdiction and dates, quantities and units, exceptions, severity and what action residents should take. Examine any automated flags and read each passage in context.
4. Record reviewer, decision, verified citation, and corrections for each row. Publish only a reviewed revision after authorization. The index and drafts are outside the site catalogs.

## Physical device verification

- Use a hardware keyboard on desktop, mobile and tablet. Verify focus order and visible focus at 200% zoom, including navigation, settings, dialogs and validation.
- Open Helper Bot, enter expanded settings immediately, tab through controls and close with Escape. Confirm focus stays in the drawer while open and returns to Settings after closing. Repeat with touch.
- Turn on VoiceOver, NVDA or TalkBack. Check status announcements, labels, dialog names, RTL focus order and reading direction. Compare against the English source when a fallback is present.
- On each device, run read-aloud and Helper Bot through the six languages. Confirm language switching and voice choices after refresh. Remove a matching voice or use a device without one and verify the fallback announcement.
