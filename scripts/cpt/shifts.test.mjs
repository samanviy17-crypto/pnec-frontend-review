import test from 'node:test';
import assert from 'node:assert/strict';
import {buildShiftOptions} from '../../assets/js/cpt/shifts.js';
test('AI reference 61: distinct shift states, boundaries and precedence',()=>{
 const rows=[{closed:true},{closed:true},{startTime:10},{signupCount:3},{}, {signupCount:6}].map((s,id)=>({id,capacity:3,signupCount:2,startTime:11,...s}));
 const result=buildShiftOptions(rows,[0],10);
 assert.deepEqual(result.map(r=>r.reason),['Already signed up','Shift closed','Already started','Shift full','Available','Shift full']);
 assert.deepEqual(result.map(r=>r.spots),[1,1,1,0,1,0]);
});
