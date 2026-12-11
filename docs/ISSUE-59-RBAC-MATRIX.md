# Issue #59 registered backend authorization matrix

The [route matrix](ISSUE-59-RBAC-MATRIX.tsv) inventories 150 registered route-method pairs for guest, resident, coordinator, staff and administrator. Volunteering is an activity rather than a separate backend role. Each of the 181 permitted cells names a test that verifies a successful operation with a valid synthetic target or an offline provider adapter.

| Matrix result | Cells | Meaning |
| --- | ---: | --- |
| Verified 2xx | 181 | Successful response and expected records, scoped mutations, computed results or offline provider state |
| 401, 403 or 302 | 345 | Backend rejection or sign-in redirect. The guard audit also compares business tables before and after the request. |
| 404 (draft hidden) | 4 | Populated Blog draft is concealed from guest, resident, coordinator and staff. The same callers can read the published fixture. |
| Public or session entry | 220 | No role-specific grant to verify. Login, logout and registration are session transitions. Public data and resource filters use their feature-specific tests. |

Phase 9B corrected the matrix entry for administrator self-deactivation to 403, matching existing backend policy. It also added Blog’s conditional draft-read branch to the existing route row without increasing the route-method count. CMS preview-token access remains a distinct, existing capability, covered by the CMS preview tests. The admin-publish tests replace the provider adapter with an in-memory repository and block outbound requests. Local CMS publish tests change only the disposable SQLite state.

Ownership tests exercise account isolation for themes, household plans and signups. Neighborhood fixtures exercise coordinator restrictions, check-in visibility and scoped hazard operations. Staff aggregate and administrator write coverage uses valid existing records. Role permissions were not expanded. Policy decisions reserved for Dylan, Rhudra and other reviewers remain in the [approval packet](ISSUE-59-REVIEW-PACKET.md).

The [Phase 9B report](ISSUE-59-PHASE-9B.md) links the final backend suite. The matrix references backend tests by filename and test name.

Phase 9E verifies the three legacy Admin Hub FAQ/media routes with the existing administrator role. All twelve new route denials passed on disposable fixtures.

The consolidated Phase 9 run passed all 272 backend tests on the local candidate. The FAQ listing and deletion and media deletion cases cover successful administrator access, denial for other roles, missing records, dependent vote removal and retention of unrelated records and shared image files. The backend README documents the API contract. This pass added no route or permission changes.
