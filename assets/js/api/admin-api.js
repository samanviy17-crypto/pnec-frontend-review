// assets/js/api/admin-api.js
// Responsibility: Admin API workers — all HTTP calls for admin dashboard features.
// Pure fetch functions — no DOM, no side effects.

function _admAuthHeaders() {
  const token = localStorage.getItem('pnec_token') || sessionStorage.getItem('pnec_token');
  const h = { 'Content-Type': 'application/json' };
  if (token) h['Authorization'] = 'Bearer ' + token;
  return h;
}

function _admFetch(url, opts) {
  const options = Object.assign({ credentials: 'include' }, opts || {});
  options.headers = Object.assign(_admAuthHeaders(), opts && opts.headers || {});
  return pnecJsonRequest(url, options);
}

// ─── Users ────────────────────────────────────────────────────────────────────

function adminFetchUsers() {
  return _admFetch(`${API_BASE}/api/admin/users`)
    .then(d => d.users || []);
}

function adminUpdateUserRole(userId, role) {
  return _admFetch(`${API_BASE}/api/admin/users/${userId}/role`, {
    method: 'PATCH',
    body: JSON.stringify({ role }),
  });
}

function adminDeactivateUser(userId) {
  return _admFetch(`${API_BASE}/api/admin/users/${userId}/deactivate`, {
    method: 'PATCH',
  });
}

// ─── Events ──────────────────────────────────────────────────────────────────

function adminFetchEvents() {
  return _admFetch(`${API_BASE}/api/events`)
    .then(d => d.events || []);
}

function adminCreateEvent(data) {
  return _admFetch(`${API_BASE}/api/events`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

function adminUpdateEvent(eventId, data) {
  return _admFetch(`${API_BASE}/api/events/${eventId}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  });
}

function adminDeleteEvent(eventId) {
  return _admFetch(`${API_BASE}/api/events/${eventId}`, {
    method: 'DELETE',
  });
}

// ─── Announcements ────────────────────────────────────────────────────────────

function adminFetchAnnouncements() {
  return _admFetch(`${API_BASE}/api/announcements/all`)
    .then(d => d.announcements || []);
}

function adminCreateAnnouncement(data) {
  return _admFetch(`${API_BASE}/api/announcements`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

function adminUpdateAnnouncement(id, data) {
  return _admFetch(`${API_BASE}/api/announcements/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  });
}

function adminDeleteAnnouncement(id) {
  return _admFetch(`${API_BASE}/api/announcements/${id}`, {
    method: 'DELETE',
  });
}

// ─── Site Config ─────────────────────────────────────────────────────────────

function adminFetchSiteConfig() {
  return _admFetch(`${API_BASE}/api/site-config`)
    ;
}

function adminUpdateConfigEntry(key, value) {
  return _admFetch(`${API_BASE}/api/site-config/${encodeURIComponent(key)}`, {
    method: 'PATCH',
    body: JSON.stringify({ value }),
  });
}

function adminBulkUpdateConfig(updates) {
  return _admFetch(`${API_BASE}/api/site-config/bulk`, {
    method: 'PATCH',
    body: JSON.stringify({ updates }),
  });
}

// ─── FAQ ─────────────────────────────────────────────────────────────────────

function adminFetchFaqs() {
  return _admFetch(`${API_BASE}/api/faq`)
    .then(d => d.faqs || d.faq || []);
}

function adminDeleteFaq(id) {
  return _admFetch(`${API_BASE}/api/faq/${id}`, {
    method: 'DELETE',
  });
}

// ─── Media ───────────────────────────────────────────────────────────────────

function adminFetchMedia() {
  return _admFetch(`${API_BASE}/api/media?page=1`)
    ;
}

function adminDeleteMedia(id) {
  return _admFetch(`${API_BASE}/api/media/${id}`, {
    method: 'DELETE',
  });
}

// ─── Blog ─────────────────────────────────────────────────────────────────────

function adminFetchBlogPosts() {
  return _admFetch(`${API_BASE}/api/blog?all=1`)
    .then(d => d.posts || []);
}

function adminFetchBlogPost(slug) {
  return _admFetch(`${API_BASE}/api/blog/${encodeURIComponent(slug)}`)
    .then(data => data.post);
}

function adminCreateBlogPost(data) {
  return _admFetch(`${API_BASE}/api/blog`, {
    method: 'POST',
    body: JSON.stringify(data),
  });
}

function adminUpdateBlogPost(id, data) {
  return _admFetch(`${API_BASE}/api/blog/${id}`, {
    method: 'PATCH',
    body: JSON.stringify(data),
  });
}

function adminDeleteBlogPost(id) {
  return _admFetch(`${API_BASE}/api/blog/${id}`, {
    method: 'DELETE',
  });
}

// ─── Stats overview ──────────────────────────────────────────────────────────

function adminFetchStats() {
  return Promise.all([
    _admFetch(`${API_BASE}/api/admin/users`),
    _admFetch(`${API_BASE}/api/events`),
    _admFetch(`${API_BASE}/api/faq`),
    _admFetch(`${API_BASE}/api/media?page=1`),
    _admFetch(`${API_BASE}/api/announcements/all`),
    _admFetch(`${API_BASE}/api/blog?all=1`),
  ]).then(([users, events, faqs, media, anns, blog]) => ({
    totalUsers:          (users.users || []).length,
    totalEvents:         (events.events || []).length,
    totalFaqs:           (faqs.faqs || faqs.faq || []).length,
    totalMedia:          media.total || 0,
    activeAnnouncements: (anns.announcements || []).filter(a => a.is_active).length,
    totalPosts:          (blog.posts || []).length,
    usersByRole:         _countByRole(users.users || []),
  }));
}

function _countByRole(users) {
  return users.reduce((acc, u) => {
    acc[u.role] = (acc[u.role] || 0) + 1;
    return acc;
  }, {});
}
