import test from 'node:test';
import assert from 'node:assert/strict';
import {filterHazardReports as filter} from '../../assets/js/cpt/hazards.js';
test('AI reference 62: authorized subset, combination and zero state',()=>{
 const data=[{id:1,category:'tree',status:'open'},{id:2,category:'tree',status:'resolved'},{id:3,category:'route',status:'open'}];
 assert.deepEqual([...filter(data,'tree','open').ids],[1]);
 assert.equal(filter(data,'','open').count,2);
 assert.equal(filter(data,'route','resolved').count,0);
 assert.equal(filter([],'','').count,0);
});
