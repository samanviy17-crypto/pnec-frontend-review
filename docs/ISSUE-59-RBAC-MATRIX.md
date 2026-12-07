# Issue #59 registered backend authorization matrix

The [route matrix](ISSUE-59-RBAC-MATRIX.tsv) inventories 147 registered route-method pairs and five principals. The database-backed roles are resident, coordinator, staff and administrator. Volunteer is an activity, so there is no separate backend volunteer role. Guest has no session.

The route test sends direct requests through the Flask application with synthetic accounts and compares all business tables before and after a denial. Security-event audit telemetry is excluded from the equality check. The matrix records 332 observed denials across 102 role-gated route-method pairs. A 302 is the sign-in redirect for the administrative HTML routes. The CMS and blog rows with conditional access rules exercise draft or all-posts requests. Standard public GET paths are covered by the resource tests. [Matrix test](../../pnec-rc-backend/tests/test_route_authorization_matrix.py)

`Policy allows` is derived from the guard and does not assert successful CRUD. `Outside role gate` covers public endpoints and special cases such as session creation and logout. The 178 potentially allowed combinations require valid resource fixtures. Existing tests verify successful paths and object scope for specific resources.

| Resource | Direct application regression | Scope |
| --- | --- | --- |
| Events and calendar | `tests/test_events.py`, `tests/test_events_weekly_content.py` | Writes by administrator, other role denials, featured filters, calendar export and failure rollback |
| Announcements, operational dashboards and volunteer list | `tests/test_rbac_audit.py` | Public active announcements, staff reads, administrator create, update and delete, administrator-only volunteer list |
| Weekly tips | `tests/test_events_weekly_content.py` | Staff drafts and scheduling, public published tip, translation and editing |
| Users and neighborhood scope | `tests/test_rbac_audit.py`, `tests/test_preparedness.py` | Role manipulation through profile, coordinator neighborhood reassignment, neighborhood check-in isolation |
| Themes, checklists and CPT totals | `tests/test_personalization.py`, `tests/test_preparedness.py` | Account isolation, cross-session persistence, staff-only aggregate statistics |
| CMS draft previews | `tests/test_cms_theme.py` | Guest denial, authenticated draft access, cache isolation and preserved public CSS |
| Volunteer note updates | `scripts/test-dedicated-admin-localization.py` | Administrator actions against the disposable backend, persisted notes and state changes, plus resident denial |

Full verification remains open. Expand successful operations with valid targets for each applicable role, including cross-neighborhood and cross-account targets where available. Publication, GitHub and AI provider operations require offline adapter fixtures for permitted success paths. The local tests disable external requests. Retain Dylan and Rhudra’s review of the existing permission rules and record any proposed permission change for stakeholder approval.
