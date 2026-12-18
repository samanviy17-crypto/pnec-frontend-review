import test from 'node:test';
import assert from 'node:assert/strict';
import {buildEventDocument,buildEventFlyer} from '../../assets/js/cpt/export.js';
test('AI reference 64: deduplicate and reject stale, private and cancelled listings',()=>{
 const settings={language:'ar',style:'medium',base:'https://example.test/events',color:'blue'};
 const e={id:2,start_utc:'2027-12-01T22:00:00Z',status:'scheduled',title:'Community',location:'Hall'};
 const data=buildEventFlyer([2,2,4,5,6],[e,{...e,id:5,status:'cancelled'},{...e,id:6,private:true}],settings);
 assert.equal(data.entries.length,1);assert.match(data.text,/event=2/);
 assert.deepEqual(data.skipped.map(s=>s.reason),['Duplicate','Unavailable','Cancelled','Unavailable']);
 assert.equal(buildEventDocument([],[],settings).text,'');
});
