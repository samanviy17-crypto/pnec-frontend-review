// AI-authored tests of shared adapters only.
import test from 'node:test';
import assert from 'node:assert/strict';
import {householdInput,shiftInput,hazardInput,selectionInput} from '../../assets/js/cpt/inputs.js';
test('#60 no private notes or inferred gallons',()=>{
  assert.deepEqual(householdInput({household_size:4,meeting_point:'private',items:{water:true,flashlight:false,other:true}}),
    {size:4,status:{water:true,flashlight:false}});
  assert.throws(()=>householdInput({household_size:1,items:{water:3}}));
});
test('#61 API mapping without rosters',()=>{
  const t={id:7,capacity:3,claimed_count:2,starts_at:'2027-01-10T00:00:00Z',signed_up:true,closed:false,volunteers:['private']};
  assert.deepEqual(shiftInput([t]),{signedUpIds:[7],shifts:[{id:7,capacity:3,signupCount:2,startTime:Date.UTC(2027,0,10),closed:false}]});
});
test('#62 only scoped row references',()=>{
  assert.deepEqual(hazardInput([{name:'private',id:4,category:'tree',status:'open'}]),[{id:4,category:'tree',status:'open'}]);
  assert.deepEqual(hazardInput([]),[]);
});
test('#63 selection snapshot has no shared mutable state',()=>{
  const a=[1,2], b=selectionInput(a); a.pop(); assert.deepEqual(b,[1,2]);assert.throws(()=>b.pop());
});
test('#64 invalid IDs rejected and duplicates preserved for feedback',()=>{
  for (const x of [null,0,'1',-1,1.1,{},true]) assert.throws(()=>selectionInput([x]));
  assert.deepEqual(selectionInput([1,1,3]),[1,1,3]);
});
