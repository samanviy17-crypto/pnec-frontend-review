// Shared integration adapters prepared by OpenAI Codex. No student algorithm.
// Only pass necessary, confirmed fields to the individual feature modules.
function id(value) {
  if (!Number.isSafeInteger(value) || value < 1) throw new TypeError('Invalid record ID');
  return value;
}
export function householdInput(record) {
  const {household_size, items} = record;
  if (!Number.isInteger(household_size) || household_size < 1 || household_size > 50 ||
      !items || typeof items !== 'object' || Array.isArray(items)) throw new TypeError('Invalid household data');
  const status = {};
  for (const key of ['water','first_aid','flashlight','batteries']) {
    if (!Object.hasOwn(items,key)) continue;
    if (typeof items[key] !== 'boolean') throw new TypeError('Invalid checklist item');
    status[key] = items[key];
  }
  return {size:household_size, status};
}
export function shiftInput(tasks) {
  const signedUpIds = [];
  const shifts = tasks.map(t => {
    const startTime = Date.parse(t.starts_at);
    if (!Number.isFinite(startTime) || !Number.isInteger(t.capacity) || t.capacity < 1 ||
        !Number.isInteger(t.claimed_count) || t.claimed_count < 0 ||
        typeof t.closed !== 'boolean' || typeof t.signed_up !== 'boolean') throw new TypeError('Invalid task');
    if (t.signed_up) signedUpIds.push(id(t.id));
    return {id:id(t.id), capacity:t.capacity, signupCount:t.claimed_count, startTime, closed:t.closed};
  });
  return {shifts, signedUpIds};
}
// The server scopes reports. Do not copy reporter details into filter state.
export function hazardInput(scopedReports) {
  return scopedReports.map(r => ({id:id(r.id), category:r.category, status:r.status}));
}
// Preserve order and duplicates so the student exporter can report skipped picks.
export function selectionInput(ids) {
  if (!Array.isArray(ids)) throw new TypeError('Expected event IDs');
  return Object.freeze(ids.map(id));
}
