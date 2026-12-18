import test from 'node:test';
import assert from 'node:assert/strict';
import {generatePreparednessPlan as plan} from '../../assets/js/cpt/planner.js';
test('AI reference 60: household example, refreshed score, unknowns and applicability',()=>{
 const h={size:4,pets:1,quake:true},s={gallons:8,first_aid:true,flashlight:true,batteries:true};
 const result=plan(h,s);
 assert.deepEqual([result.total,result.complete,result.percent,result.groups[0][0].shortfall],[6,2,33,4]);
 assert.equal(plan(h,{...s,communication:true}).percent,50);
 assert.equal(plan({size:1,pets:0},{gallons:3}).percent,25);
 assert.equal(plan(h,{water:true}).groups[0][0].shortfall,null);
 assert.equal(plan({...h,fire:true,support:true},{flashlight:true}).total,8);
 assert.throws(()=>plan({size:0,pets:1},s));
});
