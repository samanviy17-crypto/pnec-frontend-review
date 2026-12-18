import test from 'node:test';
import assert from 'node:assert/strict';
import {buildDaySelection} from '../../assets/js/cpt/picks.js';
test('AI reference 63: filtered picks, multi-day, cancelled and offscreen IDs',()=>{
 const data=[{id:1,start:3,end:5,status:'scheduled',category:'training'},{id:2,start:4,end:4,status:'cancelled',category:'training'},{id:3,start:4,end:4,category:'community'}];
 const {rows,count}=buildDaySelection(data,4,'training',[1,9],(e,d)=>e.start<=d&&e.end>=d);
 assert.equal(count,2);assert.equal(rows.length,2);assert.ok(rows[0].selected);assert.equal(rows[1].eligible,false);
});
