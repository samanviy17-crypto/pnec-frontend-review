# Issue #59 Phase 9E local verification

## Legacy admin functionality

The legacy FAQ and media delete calls date to the original audited frontend snapshot. The documented routes were absent from the registered Flask route map, and the FAQ tab also called a missing list endpoint. The gallery API already returned media through its `posts` array, while the admin UI read older aliases.

Phase 9E restores `GET /api/faq`, `DELETE /api/faq/<item_id>` and `DELETE /api/media/<post_id>` using the existing administrator guard. Deleting an FAQ removes its dependent votes in the same transaction and preserves the category and unrelated items. Media deletion removes the gallery row. The file stays available for other posts and authored content that may share its URL. The same request against a missing ID returns a localized error code.

The media table now reads the existing `posts` and `media_url` fields, with compatibility aliases. No schema changes were necessary.

## Localization and remaining work

Localized the AI editor generation progress, cooldown countdown, result summary, copy action and help steps. The offline browser fixture verifies a generated result and quota rejection without contacting any AI provider. The FAQ and media fixtures cover the native confirmation, cancellation, missing record and successful deletion in all six locales.

The [interaction matrix](ISSUE-59-ADMIN-INTERACTION-MATRIX.md) still has open branches, including AI paste and upload variants, navigation accessibility attributes, and coordinator and permission workflows. The release checklist remains at 75 locally verified and one technically incomplete. No human approval or external dependency was assigned to these outstanding implementation tasks.

## Evidence

- The targeted backend suite passed 86 tests covering deletion, the route authorization matrix, preparedness and other permitted role operations. The updated matrix inventories 150 route-method pairs, including the three administrator-only operations.
- The dedicated Chromium suite covers six locales and Arabic RTL with disposable identities and simulated providers. See `pnec-phase-9e-evidence/admin-committed.json`.
- The full release suite was deferred while the interaction matrix remains open. No emergency drafts were activated, and no production or remote changes were made.
