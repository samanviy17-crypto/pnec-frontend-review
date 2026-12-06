# Issue #59 Phase 1 review evidence

Chromium captured the baseline at `96eff1d` and the Phase 1 branch with identical loopback API fixtures, reduced motion, and 1440 × 950 and 390 × 844 viewports. The preview banner identifies the disconnected review build.

| Page | Desktop | Mobile |
| --- | --- | --- |
| Homepage | [Before](home-1440-before.jpg) · [After](home-1440-after.jpg) | [Before](home-390-before.jpg) · [After](home-390-after.jpg) |
| Preparedness hub | [Before](preparedness-1440-before.jpg) · [After](preparedness-1440-after.jpg) | [Before](preparedness-390-before.jpg) · [After](preparedness-390-after.jpg) |
| Preferences | [Before](settings-1440-before.jpg) · [After](settings-1440-after.jpg) | [Before](settings-390-before.jpg) · [After](settings-390-after.jpg) |

| Main content height | Desktop before → after | Mobile before → after |
| --- | ---: | ---: |
| Homepage | 1,365 → 1,112 px | 2,856 → 1,995 px |
| Preparedness hub, with disclosures closed | 9,031 → 2,588 px | 18,290 → 3,673 px |
| Preferences | 2,541 → 2,364 px | 4,452 → 3,258 px |

## Regression results

- 10 frontend JavaScript tests, 10 frontend release checks against disposable backend state, and 202 backend pytest cases passed.
- The navigation suite passed 102 checks across six viewport sizes. The theme suite exercised all eight presets and existing preference settings across four viewport sizes.
- The [Phase 1 browser test](../../scripts/test-phase-1.py) passed in Chromium, Firefox and WebKit at 390 and 1440 px. It covered all five preview tokens, rejection of unreadable palettes, named theme creation/editing/deletion/reuse, persistence after reload, keyboard opening, resource search and a direct link inside a closed disclosure.
- A disposable resident verified that a named theme persisted across sign-in, sign-out and sign-in again in the same browser. Saved themes and the local count use the existing browser preference store. Account-backed storage and cross-device synchronization remain open in [Issue #59](https://github.com/samanviy17-crypto/team-portfolio/issues/59).
- The axe WCAG A/AA comparison covered 103 route, width and theme combinations. Both revisions had zero automatic violations, page errors and horizontal overflow in the matrix. Axe reported incomplete color-contrast or ARIA checks in 90 combinations on both revisions. Those require manual review.

[Navigation and submenu changes for Terri’s review](../ISSUE-59-NAVIGATION-REVIEW.md)
