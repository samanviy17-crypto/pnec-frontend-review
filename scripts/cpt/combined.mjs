// Shared, synthetic API contract check by OpenAI Codex.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {householdInput,shiftInput,hazardInput,selectionInput} from '../../assets/js/cpt/inputs.js';
const {plan,task,reports,event,calendar} = JSON.parse(readFileSync(0,'utf8'));
const household = householdInput(plan);
const shifts = shiftInput([task]);
const filters = hazardInput(reports);
const picks = selectionInput(calendar.map(row=>row.id));
assert.equal(household.size,4);
assert.equal(household.status.water,true);
assert.deepEqual(shifts.signedUpIds,[task.id]);
assert.equal(shifts.shifts[0].signupCount,1);
assert.ok(filters.some(row => row.category==='tree' && row.status==='open'));
assert.ok(picks.includes(event.id));
assert.equal(event.status,'scheduled');
assert.doesNotMatch(JSON.stringify({household,shifts,filters,picks}),/Synthetic private point|Synthetic details|Synthetic location|@example/);
console.log('PASS synthetic Flask responses to shared JS adapters, including calendar/detail ID agreement');
