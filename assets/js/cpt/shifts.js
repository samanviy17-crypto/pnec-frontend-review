// AI reference #61. Only the server can reserve a place.
import {shiftInput} from './inputs.js';
export function buildShiftOptions(shifts,signedUpIds,now) {
  const joined=new Set(signedUpIds);
  return shifts.map(s=>{
    const spots=Math.max(0,s.capacity-s.signupCount);
    const reason=joined.has(s.id)?'Already signed up':s.closed?'Shift closed':
      s.startTime<=now?'Already started':!spots?'Shift full':'Available';
    return {id:s.id,spots,reason};
  });
}
export function optionsFor(tasks) {
  const {shifts,signedUpIds}=shiftInput(tasks);
  return buildShiftOptions(shifts,signedUpIds,Date.now());
}
