# Issue #59 Phase 9D localization verification

Phase 9D started from frontend `b81c37e245f5929644150f33bd7ce0c2bae68ff2` and backend `c6e4cfd41bfecf30a2bcbb0a952c4b6791af8b6b`. The pre-edit source scan lists 1,269 candidate lines. The [interaction matrix](ISSUE-59-ADMIN-INTERACTION-MATRIX.md) ties confirmed paths to source locations and translation keys, and lists unclassified or untested branches.

## Implemented and verified

- Localized the Live Theme Editor’s file-switch warning, recovered-draft, reload, revision-preview, publish lint, recent prompt and paste confirmations. The browser fixture verifies the dirty file-switch dismissal and an invalid-HTML warning. Structured editor errors map to localized copy without displaying provider response bodies. A synthetic HTTP 504 verifies history timeout feedback.
- Exercised six-language Calendar editing, invalid dates, structured API failure, creation, edit, cancel dismissal, accepted cancellation and deletion. Added missing success messages in the existing catalogs.
- Exercised the six-language weekly-tip editor’s structured rejection, draft creation, edit, publication, the saved-but-refresh-failed notification and preservation of authored translation fields.
- Localized navigation removal and conflict feedback, Blog Manager native link prompts and toolbar tooltips and accessible names. Added a refresh failure and recovery assertion that keeps existing volunteer details expanded and a Security fixture for a rejected account unlock.
- Preserved the emergency translation index of 890 drafts and the fallback allowlist.

## Open scope and local reproduction

The release checklist still records **75 locally verified and 1 technically incomplete**. Some conditional paths remain unclassified or lack complete six-locale evidence. Examples include Live Theme Editor’s AI processing countdown and generated results, unverified permission and initial-load failure workflows, and Security lockout summary labels. The interaction matrix records the exact source and checks that are still open. These are technical gaps.

The legacy Admin Hub offers FAQ and media deletion through `adminDeleteFaq` and `adminDeleteMedia` in `assets/js/api/admin-api.js`. The corresponding routes in `app/routes/faq.py` and `app/routes/media.py` have no DELETE handlers. Against the marked disposable backend, `DELETE /api/faq/711` and `DELETE /api/media/711` both returned 404. The confirmation copy is localized. A genuine successful deletion cannot be exercised against the current backend. Adding endpoints would introduce functionality outside Phase 9D. This limitation does not account for the other open localization work.

## Evidence

The sibling `pnec-phase-9d-evidence` directory contains the pre-edit source inventory, targeted Chromium interaction JSON and logs, and the final commit references. Browser fixtures used loopback and synthetic records. The 11 frontend JavaScript test entries passed. The consolidated release suite was deferred under the Phase 9D testing instruction because the complete interaction matrix remains open. Prior backend, cross-browser, accessibility, build and credential evidence remains in the Phase 9C report.
