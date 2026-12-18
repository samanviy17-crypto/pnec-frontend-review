// assets/js/utils/errors.js
// Responsibility: Centralized error type definitions and user-facing error messages.
// All JS files reference these constants — never scatter error strings elsewhere.

const API_BASE = (
  location.hostname === 'localhost' || location.hostname === '127.0.0.1'
)
  ? (window.PNEC_API_BASE || `http://${location.hostname}:8425`)
  : (window.PNEC_API_BASE || 'https://api.pnec-review.invalid');

// ─── Error type enum ──────────────────────────────────────────────────────────
const ERROR_TYPES = Object.freeze({
  AUTH_REQUIRED:    'AUTH_REQUIRED',
  FORBIDDEN:        'FORBIDDEN',
  NOT_FOUND:        'NOT_FOUND',
  INVALID_DATA:     'INVALID_DATA',
  HTTP_ERROR:       'HTTP_ERROR',
  NETWORK_ERROR:    'NETWORK_ERROR',
  SERVER_ERROR:     'SERVER_ERROR',
});

// ─── User-facing error messages ────────────────────────────────────────────────
const ERROR_MESSAGES = Object.freeze({
  [ERROR_TYPES.AUTH_REQUIRED]:  'Please sign in to continue.',
  [ERROR_TYPES.FORBIDDEN]:      'You do not have permission to do this.',
  [ERROR_TYPES.NOT_FOUND]:      'The requested resource was not found.',
  [ERROR_TYPES.INVALID_DATA]:   'Please check your information and try again.',
  [ERROR_TYPES.HTTP_ERROR]:     'Something went wrong. Please try again.',
  [ERROR_TYPES.NETWORK_ERROR]:  ((location.hostname === 'localhost' || location.hostname === '127.0.0.1') ? `Cannot reach the local PNEC backend at ${API_BASE}. It may be stopped or blocked by CORS. Start the disposable local backend, then retry.` : 'Cannot reach the PNEC service. The service or network may be unavailable; retry shortly.'),
  [ERROR_TYPES.SERVER_ERROR]:   'The PNEC backend is unavailable or returned a server error. Please retry shortly.',
  DEFAULT:                      'Something went wrong. Please try again.',
});

/**
 * Purpose: Resolve a user-facing message for a given error type.
 * @param {string} errorType - An ERROR_TYPES key
 * @returns {string} Human-readable error message
 * Algorithm:
 * 1. Look up the error type in ERROR_MESSAGES
 * 2. Return the match, or the DEFAULT message if not found
 */
function getErrorMessage(errorType) {
  return ERROR_MESSAGES[errorType] || ERROR_MESSAGES.DEFAULT;
}

/**
 * Purpose: Map an HTTP status code to an ERROR_TYPES constant.
 * @param {number} status - HTTP response status code
 * @returns {string} Matching ERROR_TYPES key
 * Algorithm:
 * 1. Check status against known codes
 * 2. Return the appropriate type constant
 * 3. Default to HTTP_ERROR for unmapped codes
 */
function classifyHttpError(status) {
  if (status === 401) return ERROR_TYPES.AUTH_REQUIRED;
  if (status === 403) return ERROR_TYPES.FORBIDDEN;
  if (status === 404) return ERROR_TYPES.NOT_FOUND;
  if (status === 400 || status === 409 || status === 422) return ERROR_TYPES.INVALID_DATA;
  if (status >= 500)  return ERROR_TYPES.SERVER_ERROR;
  return ERROR_TYPES.HTTP_ERROR;
}

/**
 * Purpose: Escape a string for safe HTML rendering (prevent XSS).
 * @param {string} str - Raw string from API or user input
 * @returns {string} HTML-escaped string safe to inject via innerHTML
 * Algorithm:
 * 1. Replace & first (must be first to avoid double-escaping)
 * 2. Replace remaining special HTML characters
 * 3. Return escaped string
 */
function escapeHtml(str) {
  if (str == null) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

/**
 * Purpose: Validate that a fetch Response is OK; throw a typed error if not.
 * @param {Response} response - Fetch API response object
 * @returns {Response} The same response if status is OK
 * Algorithm:
 * 1. Check response.ok
 * 2. If not OK: classify the error type by status, throw with type and status
 * 3. If OK: return response for chaining
 */
function validateResponse(response) {
  if (!response.ok) {
    const errorType = classifyHttpError(response.status);
    const error = new Error(getErrorMessage(errorType));
    error.type = errorType;
    error.status = response.status;
    throw error;
  }
  return response;
}


// Only recognized identifiers and status classes select text for the user interface.
const requestErrorCopy = Object.freeze({
  FAQ_ENTRY_NOT_FOUND: 'This FAQ entry no longer exists.',
  MEDIA_POST_NOT_FOUND: 'This media post no longer exists.',
  RESET_LINK_INVALID: 'This reset link is invalid or expired. Request a new link.',
  INVALID_CREDENTIALS: 'Incorrect email or password. Please try again.',
  DUPLICATE_EMAIL: 'An account with that email already exists.',
  ACCOUNT_LOCKED: 'This account is temporarily locked. Wait and try signing in again.',
  RATE_LIMITED: 'Too many requests. Please wait before trying again.',
  CSRF_REJECTED: 'This request could not be verified. Refresh the page and try again.',
  EVENT_INVALID: 'Unable to save the event. Check the dates and refresh to confirm its status.',
  THEME_FIELDS_REQUIRED: 'A theme name and five colors are required.',
  THEME_INVALID: 'Use a readable palette and a name of up to 60 characters.',
  THEME_CONFLICT: 'The theme changed in another request. Refresh and retry.',
  TIMEOUT: 'Request timed out. Keep your changes and retry when connected.',
  UNREADABLE_RESPONSE: 'Server returned an unreadable response. Please retry.',
  NETWORK_ERROR: 'Cannot reach the PNEC service. The service or network may be unavailable; retry shortly.',
  QUIZ_INCOMPLETE: 'Answer all ten questions with yes or no.',
  CHECKLIST_INVALID: 'The checklist could not be saved. Check your selections and try again.',
  WEEKLY_TIP_INVALID: 'Check the tip fields, publication week, and source link.',
  ANNOUNCEMENT_INVALID: 'Check the announcement message, level, and expiry date.',
});

function requestErrorKey(error, fallback) {
  for (const id of [error?.code, error?.type]) {
    if (typeof id === 'string' && Object.hasOwn(requestErrorCopy, id)) return requestErrorCopy[id];
  }
  if (error?.status === 429) return requestErrorCopy.RATE_LIMITED;
  if (error?.status === 409) return 'This record changed or already exists. Refresh and try again.';
  if (error?.status || error?.type) return getErrorMessage(error.type || classifyHttpError(error.status));
  return fallback || ERROR_MESSAGES.DEFAULT;
}

function localizeRequestError(error, fallback) {
  const key = requestErrorKey(error, fallback);
  return window.PNECLocale?.t(key) || key;
}
