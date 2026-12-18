// The same OCS account controls serve desktop and mobile.
function renderNavbarLoggedIn(user) {
  const account = document.getElementById('navbar-auth-logged-in');
  if (!account) return;
  const login = document.getElementById('navbar-login-item');
  if (login) login.style.display = 'none';
  account.style.display = 'block';
  showRoleGatedNavItems(user.role);
}

function renderNavbarLoggedOut() {
  const login = document.getElementById('navbar-login-item');
  const account = document.getElementById('navbar-auth-logged-in');
  if (login) login.style.display = 'list-item';
  if (account) account.style.display = 'none';
}

function showRoleGatedNavItems(role) {
  const isCoordinatorPlus = ['coordinator', 'staff', 'admin'].includes(role);
  const isStaffPlus       = ['staff', 'admin'].includes(role);
  const isAdmin           = role === 'admin';

  toggleNavItem('nav-media-link',     isCoordinatorPlus);
  toggleNavItem('nav-events-link',    isAdmin);
  toggleNavItem('nav-dashboard-link', isStaffPlus);
  toggleNavItem('nav-admin-link',        isAdmin);
  // v2.28: live theme editor link
  toggleNavItem('nav-editor-link',       isAdmin);
  // Tell the floating "Edit this page" button it can re-check now (covers
  // the case where it ran before pnec_user was cached).
  try { window.dispatchEvent(new CustomEvent('pnec:auth-ready', { detail: { role: role } })); }
  catch (_e) { /* IE never */ }
}

/**
 * Purpose: Show or hide a single navbar list item by ID.
 * @param {string} id - Element ID
 * @param {boolean} visible - Whether to show it
 * @returns {void}
 */
function toggleNavItem(id, visible) {
  const el = document.getElementById(id);
  if (el) el.style.display = visible ? 'block' : 'none';
}

/**
 * Purpose: Show a permission-denied message for unauthorized page access.
 * @param {HTMLElement} containerEl - Element to render message into
 * @param {string} requiredRole - Minimum role needed
 * @returns {void}
 */
function renderAccessDenied(containerEl, requiredRole) {
  if (!containerEl) return;
  const siteBase = window.PNEC_SITE_BASE || '';
  containerEl.innerHTML = `
    <div class="empty-state" style="padding: 80px 24px;">
      <div class="empty-state-icon">🔒</div>
      <h3>Access Restricted</h3>
      <p>This page requires <strong>${requiredRole}</strong> access.<br>
         If you believe this is an error, please <a href="${siteBase}/pages/contact.html">contact PNEC staff</a>.</p>
      <a href="${siteBase}/" class="btn btn-secondary" style="margin-top:24px">Return to Home</a>
    </div>`;
}

/**
 * Purpose: Update the Poway auth-page header when a user is signed in.
 * @param {Object|null} user - User object from session or API
 * @returns {void}
 */
function renderPowayAuthHeader(user) {
  const displayItem = document.getElementById('poway-auth-display-item');
  const displayName = document.getElementById('poway-auth-display-name');
  const displayLocation = document.getElementById('poway-auth-display-location');
  const loginItem = document.getElementById('poway-auth-login-item');
  const registerItem = document.getElementById('poway-auth-register-item');
  const logoutItem = document.getElementById('poway-auth-logout-item');
  const displayItemMobile = document.getElementById('poway-auth-display-item-mobile');
  const displayNameMobile = document.getElementById('poway-auth-display-name-mobile');
  const displayLocationMobile = document.getElementById('poway-auth-display-location-mobile');
  const loginItemMobile = document.getElementById('poway-auth-login-item-mobile');
  const registerItemMobile = document.getElementById('poway-auth-register-item-mobile');
  const logoutItemMobile = document.getElementById('poway-auth-logout-item-mobile');
  if (!displayItem && !loginItem && !registerItem) return;
  const displayNameLabel = getUserDisplayName(user);
  const locationLabel = getUserLocationLabel(user);

  if (displayNameLabel) {
    if (displayItem) displayItem.style.display = 'list-item';
    if (displayName) displayName.textContent = displayNameLabel;
    if (displayLocation) {
      displayLocation.textContent = locationLabel ? ` · ${locationLabel}` : '';
      displayLocation.style.display = locationLabel ? 'inline' : 'none';
    }
    if (loginItem) loginItem.style.display = 'none';
    if (registerItem) registerItem.style.display = 'none';
    if (logoutItem) logoutItem.style.display = 'list-item';

    if (displayItemMobile) displayItemMobile.style.display = 'list-item';
    if (displayNameMobile) displayNameMobile.textContent = displayNameLabel;
    if (displayLocationMobile) {
      displayLocationMobile.textContent = locationLabel ? ` · ${locationLabel}` : '';
      displayLocationMobile.style.display = locationLabel ? 'inline' : 'none';
    }
    if (loginItemMobile) loginItemMobile.style.display = 'none';
    if (registerItemMobile) registerItemMobile.style.display = 'none';
    if (logoutItemMobile) logoutItemMobile.style.display = 'list-item';

    return;
  }

  if (displayItem) displayItem.style.display = 'none';
  if (displayLocation) displayLocation.style.display = 'none';
  if (loginItem) loginItem.style.display = 'list-item';
  if (registerItem) registerItem.style.display = 'list-item';
  if (logoutItem) logoutItem.style.display = 'none';
  if (displayItemMobile) displayItemMobile.style.display = 'none';
  if (displayLocationMobile) displayLocationMobile.style.display = 'none';
  if (loginItemMobile) loginItemMobile.style.display = 'list-item';
  if (registerItemMobile) registerItemMobile.style.display = 'list-item';
  if (logoutItemMobile) logoutItemMobile.style.display = 'none';
}

function pnecLogout(e) {
  if (e) e.preventDefault();
  logoutUser().then(function() {
    window.location.href = (window.PNEC_SITE_BASE || '') + '/';
  }).catch(function() {
    window.alert('Unable to confirm sign out. Check your connection and try again.');
  });
}

function getUserDisplayName(user) {
  if (!user || typeof user !== 'object') return '';
  if (typeof user.display_name === 'string' && user.display_name.trim()) return user.display_name.trim();
  if (typeof user.name === 'string' && user.name.trim()) return user.name.trim();
  if (typeof user.username === 'string' && user.username.trim()) return user.username.trim();
  if (typeof user.email === 'string' && user.email.trim()) return user.email.trim();
  return '';
}

function getUserLocationLabel(user) {
  if (!user || typeof user !== 'object') return '';
  if (typeof user.neighborhood_name === 'string' && user.neighborhood_name.trim()) return user.neighborhood_name.trim();
  if (user.neighborhood && typeof user.neighborhood.name === 'string' && user.neighborhood.name.trim()) return user.neighborhood.name.trim();
  if (typeof user.location === 'string' && user.location.trim()) return user.location.trim();
  if (typeof user.city === 'string' && user.city.trim()) return user.city.trim();
  return '';
}

function readCachedAuthUser() {
  try {
    const cachedUser = localStorage.getItem('pnec_user') || sessionStorage.getItem('pnec_user');
    return cachedUser ? JSON.parse(cachedUser) : null;
  } catch (_) {
    return null;
  }
}
