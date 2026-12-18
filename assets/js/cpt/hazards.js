// AI reference #62. Always filter the server-authorized collection only.
import {hazardInput} from './inputs.js';
import {choice,node,status,label} from './view.js';
export function filterHazardReports(reports,category,state) {
  const matches=hazardInput(reports).filter(r=>(!category||r.category===category)&&(!state||r.status===state));
  return {ids:new Set(matches.map(r=>r.id)),count:matches.length};
}
export function controls(parent,categories,actions,locale) {
  const box=node(parent,'div');box.className='pnec-ref';
  const grid=node(box,'div');grid.className='ref-grid';
  const category=choice(grid,'Hazard type',[['','All categories'],...Object.entries(categories)]);
  const state=choice(grid,'Report status',[['','All statuses'],...Object.keys(actions).map(s=>[s,'community.hazardStatus.'+s])]);
  for (const option of [...state.options].slice(1)) locale.text(option,option.value==='open'?'community.hazardStatus.open':'community.hazardStatus.'+option.value,option.value);
  const summary=status(box);
  let rows=[],cards=[];
  function apply(){
    const {ids,count}=filterHazardReports(rows,category.value,state.value);
    cards.forEach((card,i)=>{card.hidden=!ids.has(rows[i].id);});
    label(summary,'Matching reports: {n}',{n:count});
  }
  grid.addEventListener('change',apply);
  return (reports,list)=>{rows=reports;cards=[...list.querySelectorAll('article')];apply();};
}
