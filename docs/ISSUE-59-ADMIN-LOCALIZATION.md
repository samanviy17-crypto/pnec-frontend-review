# Issue #59 dedicated administration localization

The loopback Chromium audit renders eight dedicated administration routes in English, Spanish, Hindi, Korean, Arabic and Mandarin. It checks document language and direction, and records visible source-language markers in the private evidence directory. Account, content and repository identifiers can legitimately remain in their source language.

| Tool or surface | Verified in Phase 9 | Outstanding coverage |
| --- | --- | --- |
| Volunteer dashboard | Search, populated and empty lists, detail expansion, translated validation dialog, note persistence, status updates, simulated API failure and resident denial in all six locales. Statuses, errors, counters and private authored content use the shared locale architecture. | Additional role filters and failure recovery with existing expanded rows |
| Blog manager | Dedicated route, localized list and empty state bindings, form validation, actual draft creation, confirmation dialog and deletion in all six locales | Editing an existing post, upload and simulated write failures |
| Map hotspot editor | Dedicated route and localized loading and save statuses | Fixture map editing, validation, dialogs and drag feedback |
| Map alignment | Dedicated route | Interactive keyboard and pointer changes with test map data. Neighborhood proper names remain unchanged. |
| Navigation manager | Dedicated route and localized list, empty state and status bindings | Local edit, reorder, validation and failure interactions. Navigation decisions still require Terri. |
| Live Theme Editor | Dedicated route and localized sidebar and status bindings | Source filtering, diff, history, draft editing, publish confirmations and provider-failure states using offline fixtures |
| Security console | Dedicated route | Interactive filtering, details and isolated error responses |
| Chatbot analytics | Dedicated route | Populated charts, filtering, loading and errors with synthetic analytics |
| Admin hub, user roles, neighborhoods and coordinators | Existing authenticated route audit for five synthetic personas | Dedicated role-management, coordinator and permission-denied workflows |
| Events, announcements and weekly tips | Existing authenticated route audit and structured API-error assertions. Announcement editor opens under the administrator account. | Complete form, confirmation, success and failure interactions for all six locales |

The final Chromium report records 55 distinct visible source-language strings in the Live Theme Editor across the five non-English locales, four in Navigation Manager, three each in Blog Manager and Map Hotspot Editor, and one neighborhood proper name in Map Alignment. Zero markers appeared in the sampled Volunteer, Security and Chatbot Analytics states. These counts apply only to the captured states. The browser inventory does not count every first-party string rendered after an interaction. Remaining CMS, map and navigation states can be reproduced with the dedicated audit and instrumented with the same catalog bindings. No fallback exception was added. The 890 emergency translation drafts remain unchanged and excluded from activation.
