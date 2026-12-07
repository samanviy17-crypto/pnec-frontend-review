// Event and media API requests.

async function fetchEventList(path, filters) {
  const query = new URLSearchParams(filters).toString();
  const data = await pnecJsonRequest(`${API_BASE}/api/events${path}${query ? '?' + query : ''}`);
  if (!Array.isArray(data?.events)) throw new Error('Invalid Events API response');
  return data.events;
}

function fetchEvents(category) {
  return fetchEventList('', category ? {category} : {});
}

function fetchPromotedEvents() {
  return fetchEventList('', {promotion: '1'});
}

async function fetchEvent(id) {
  const data = await pnecJsonRequest(`${API_BASE}/api/events/${id}`);
  if (!data?.event || String(data.event.id) !== String(id)) throw new Error('Invalid event');
  return data.event;
}

function fetchEventsForMonth(month, year, category) {
  return fetchEventList('/calendar', {month, year, ...(category ? {category} : {})});
}

function writeEvent(method, id, data) {
  const path = id == null ? '' : `/${id}`;
  return pnecJsonRequest(`${API_BASE}/api/events${path}`, {
    method,
    credentials: 'include',
    headers: _getAuthHeaders(),
    body: data === undefined ? undefined : JSON.stringify(data),
  });
}

/**
 * Purpose: Fetch paginated media posts for the gallery.
 * @param {number} page - Page number (1-based)
 * @returns {Promise<Object>} { items, total, page, pages }
 * Algorithm:
 * 1. GET /api/media?page={page}
 * 2. Validate response
 * 3. Return paginated response
 */
function fetchMediaPosts(page) {
  const pageNum = page || 1;
  return fetch(`${API_BASE}/api/media?page=${pageNum}`, { credentials: 'include' })
    .then(validateResponse)
    .then(response => response.json());
}

/**
 * Purpose: Upload a new media post (coordinator+ only).
 * @param {FormData} formData - Multipart form data with file, title, caption
 * @returns {Promise<Object>} Created media post object
 * Algorithm:
 * 1. POST FormData to /api/media (no Content-Type header — browser sets multipart boundary)
 * 2. Validate response
 * 3. Return created post
 */
function uploadMediaPost(formData) {
  const token = localStorage.getItem('pnec_token') || sessionStorage.getItem('pnec_token');
  return fetch(`${API_BASE}/api/media`, {
    method: 'POST',
    credentials: 'include',
    headers: token ? {Authorization: 'Bearer ' + token} : {},
    body: formData,
  })
    .then(validateResponse)
    .then(response => response.json());
}
