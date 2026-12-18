// The OCS navigation controller owns the drawer and account disclosures.
loadAuthState();
document.getElementById('navbar-logout-btn')?.addEventListener('click', pnecLogout);
markDuplicateNavHidden();

// Marks Elementor mobile nav as aria-hidden when it is visually closed,
// preventing screen readers from announcing duplicate navigation links.
function markDuplicateNavHidden() {
  const dropdownNav = document.querySelector('.elementor-nav-menu--dropdown');
  if (dropdownNav && !dropdownNav.hasAttribute('aria-hidden')) {
    dropdownNav.setAttribute('aria-hidden', 'true');
  }
}

/**
 * Purpose: Load the current auth state and render the appropriate navbar.
 * @returns {void}
 * Algorithm:
 * 1. Fetch current user from API
 * 2. If user exists: render logged-in navbar
 * 3. If not: render logged-out navbar
 * 4. Cache user in localStorage for other pages to read
 */
function loadAuthState() {
  // Cached identity is not authentication. Confirm the current backend session
  // before exposing account/role controls, especially after switching local APIs.
  renderNavbarLoggedOut();
  const revision = window.PNEC_AUTH_REVISION || 0;
  fetchCurrentUser({strict:true})
    .then(user => {
      // A delayed pre-login response must not erase newer account credentials.
      if (revision !== (window.PNEC_AUTH_REVISION || 0)) return;
      if (user) {
        localStorage.setItem('pnec_user', JSON.stringify(user));
        sessionStorage.removeItem('pnec_user');
        renderNavbarLoggedIn(user);
        if (typeof renderPowayAuthHeader === 'function') renderPowayAuthHeader(user);
      } else {
        for (const storage of [localStorage,sessionStorage]) {
          storage.removeItem('pnec_user'); storage.removeItem('pnec_token');
        }
        renderNavbarLoggedOut();
        if (typeof renderPowayAuthHeader === 'function') renderPowayAuthHeader(null);
      }
    })
    .catch(() => {
      if (revision !== (window.PNEC_AUTH_REVISION || 0)) return;
      // Preserve credentials for a retry, but do not claim an unverified session.
      renderNavbarLoggedOut();
      if (typeof renderPowayAuthHeader === 'function') renderPowayAuthHeader(null);
    });
}
