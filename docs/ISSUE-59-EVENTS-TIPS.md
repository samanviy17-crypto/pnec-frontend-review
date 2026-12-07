# Issue #59 Events and weekly tips

## Audit and release inventory

The previous detailed [branch and release audit](ISSUE-59-PHASE-2-AUDIT.md) and [Phase 2 evidence](ISSUE-59-PHASE-2-RESULTS.md) remain applicable. For this phase, both recovery bundles were verified and refreshed. Local worktrees, ref histories, listed remote heads, empty stash inventories, and PR and deployment records were reconciled. The previously untracked backend workspace file remains in the original checkout. The complete [checkbox inventory](ISSUE-59-CHECKBOX-INVENTORY.md) records every item in the Issue #59 snapshot.

| Feature group | Implemented and tested | Committed / pushed / merged / deployed |
| --- | --- | --- |
| OCS Builder calendar, event CRUD and existing Google Calendar template link | Frontend PR #7 and backend PR #2 | Review merged. Pages deployed frontend `96eff1d`. The public backend returned schema `0003_events_calendar`; the prior release record attributes it to `021d950`. Readiness confirms the schema and cannot independently attest source SHA. |
| Production announcements and OCS backend packaging | Candidate `021d950` and backend draft #1 | The production lineage includes `0002_announcements`, unlike review main `79420fb`. Local convergence was tested in Phase 2. Packaging draft remains separate from Changes in this PR. |
| Phase 1 compact layout, default theme and browser palettes | `9a82324` and Phase 1 evidence | Pushed in frontend draft #8; outside deployed Pages ancestry. |
| Phase 2 account themes, CPT counts, print, accessibility and four locale catalogs | Frontend `e01df40` and backend `6e79422` | Previously local and tested. Included as dependencies of this review stack. |
| Early print, older redesign and Builder pilot, menu experiments, operator CLI | Isha’s `04356aa` / `cac7676`, `aee5c7d`, `47f39f8`, `6b0fe33`, backend `c4d72ae` | Preserved. The old print button retried saving only and is superseded by Phase 2’s print flow. Menu and pilot changes overlap current work or await approval. CLI is outside this scope. |
| Featured homepage events, permalink, revised Calendar export and weekly tip editor | This change and the browser and backend regressions | Review drafts. Production remains at the revisions above. |

## Events interface for review with Isha and Rigved

- Use existing `GET /api/events?promotion=1` for the homepage. It returns scheduled future starts ordered by featured status then start time and ID. Pending or cancelled items are never promoted. For sharing, use `GET /api/events/calendar?year=YYYY&month=M`, then `GET /api/events/{id}` for a single record.
- For a proposed v1 exchange, use the originating site plus the source event ID as the identity. Share title, plain-text description and location, status, category, local start/end and IANA timezone, update time and the canonical source permalink. End can be null. Treat the publisher as authoritative, update by source ID and verify cancellations before importing. Do not share creator or account identifiers. Obtain agreement on mappings, recurring events, cancellation/deletion handling, attribution, and frequency before any connection.
- PNEC’s public link is `/pages/community-events-and-activities.html?event={id}`. Google Calendar’s template link includes the PNEC link, description, location and Pacific timezone. If the original event lacks an end time, the template uses one hour as an editable default and leaves the stored event unchanged.
- For a permission-free Docs workflow, use event details and the permalink as copyable text in a document the user creates. Direct creation and content insertion require Google authorization. If Mateo confirms a direct export is needed, review the per-file `drive.file` scope with the owner before implementing an account connection. [Docs create](https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/create) · [Docs content update](https://developers.google.com/workspace/docs/api/reference/rest/v1/documents/batchUpdate) · [Docs scopes](https://developers.google.com/workspace/docs/api/auth)

## Weekly tip source review and publishing

The observed public tip for the week of November 30 advised updating printed household emergency contacts. Reviewed that advice and the built-in rotation’s kit, meeting point, contacts and seasonal resource prompts. The evergreen water tip matches FEMA’s published kit guidance. Community training and shifts are referrals to local PNEC activity rather than claims of official alerts. This review covered public and built-in text, while historic private records remain for the authorized editor to review. [FEMA Ready checklist](https://www.ready.gov/sites/default/files/documents/files/checklist3.pdf) · [Ready.gov household plan](https://www.ready.gov/plan)

Staff and administrators can create drafts, edit tips, and mark a tip for publication in its selected Pacific Monday week. The API selects only published records during that week. English remains the base text, with optional Spanish, Hindi, Korean, Arabic and Mandarin versions. Existing rows retain their original text and published behavior after migration. Supply a reviewed HTTPS source with new tips. The homepage renders one current tip and links to the resource hub for additional tips.

## Approvals and attribution

Terri’s navigation approval, Mr. Mortensen’s design review, and stakeholder role and editorial approval remain open. Coordinate the exchange proposal with Isha and Rigved and the Docs workflow with Mateo. No partner API, Google account connection, social publication, or production operation is part of this review. Existing individual commits and Event homework retain their attribution. The Phase 3 code and reports were AI-assisted, and the tests are project evidence rather than a claim of individual AP CSP authorship.

## Verification evidence

| Local suite | Result |
| --- | --- |
| Backend pytest | 217 passed, including promotion order, expiry, cancellation, staff authorization, drafts, scheduled publication, translation fallback and legacy data preservation |
| Frontend JavaScript and release harness | 11 JavaScript checks and 10 release checks passed |
| Browser regressions | 102 navigation and 160 redesign cases, eight appearance presets, English/Spanish speech, login and Helper Bot checks passed |
| Calendar with disposable Flask | Public keyboard and layout checks at four widths, fixture create/edit/cancel/delete, refresh persistence, error/retry and Spanish passed |
| Phase 3 browser smoke | 390 and 1440 px passed for the banner, no-events state, direct links, Google payload fields, Arabic RTL and translated tips, and weekly editor writes |
| Accessibility | 103 configurations, zero axe violations and all 113 deferred nodes passed the supplemental contrast checks |

The local sibling `pnec-phase-3-evidence` directory contains the original logs, release history, recovery checkpoints and screenshots. Browser editor screenshots use synthetic data. Calendar mutations ran through a disposable Flask database with a synthetic fixture identity. Operator review and rehearsal on the matching production database engine are separate release requirements.
