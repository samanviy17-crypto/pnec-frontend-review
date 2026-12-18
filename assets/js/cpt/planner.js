// OpenAI Codex reference for #60. No household inputs are saved by this module.
import {householdInput} from './inputs.js';
import {node,field,label,status} from './view.js';
const kit = 'https://www.ready.gov/sites/default/files/documents/files/checklist3.pdf';
const rules = [
  ['water',0,'Water (household size {n})','https://www.cdc.gov/water-emergency/about/how-to-create-and-store-an-emergency-water-supply.html'],
  ['communication',0,'Household contact plan','https://ready.iowa.gov/be-prepared/make-plan'],
  ['routes',0,'Wildfire evacuation routes','https://www.fire.ca.gov/readyforwildfire/',h=>h.fire],
  ['transport',0,'Evacuation assistance arranged','https://www.cdc.gov/disability-emergency-preparedness/people-with-disabilities/sheltering-and-evacuating.html',h=>h.support],
  ['pets',1,'Pet supplies (pet count {n})','https://www.fema.gov/sites/default/files/documents/fema_hm-prepare-your-pets-for-disasters_english.pdf',h=>h.pets>0],
  ['light',1,'Flashlight and spare batteries',kit],
  ['aid',1,'First aid kit',kit],
  ['furniture',2,'Earthquake furniture safety','https://www.fema.gov/sites/default/files/2020-06/prepareathon_earthquakes_htg.pdf',h=>h.quake],
];
export function generatePreparednessPlan(h,s) {
  if (!Number.isInteger(h.size)||h.size<1||h.size>50||!Number.isInteger(h.pets)||h.pets<0||
      (s.gallons!=null && (!Number.isFinite(s.gallons)||s.gallons<0))) throw new RangeError('Planner input');
  const groups=[[],[],[]];
  let total=0,complete=0;
  for (const [id,priority,title,url,applies] of rules) {
    if (applies&&!applies(h)) continue;
    total++;
    const missing=s.gallons==null?null:Math.max(0,Math.round((3*h.size-s.gallons)*100)/100);
    const done=id==='water'?missing===0:id==='light'?s.flashlight&&s.batteries:id==='aid'?s.first_aid:s[id];
    if (done===true) { complete++; continue; }
    groups[priority].push({id,title,url,n:id==='pets'?h.pets:h.size,
      supply:['water','light','aid','pets'].includes(id),shortfall:id==='water'?missing:undefined});
  }
  return {total,complete,percent:total?Math.round(complete*100/total):null,groups};
}
export function mountPlanner(root,record) {
  let saved=householdInput(record);
  root.hidden=false;
  root.replaceChildren();
  node(root,'h2','Household action planner');
  node(root,'p','Uses confirmed checklist items. Extra answers stay on this page only.');
  const form=node(root,'form');
  form.autocomplete='off';
  const size=field(form,'Confirm household size: {n}','checkbox',{required:true});
  function sizeLabel() {label(size.nextElementSibling,'Confirm household size: {n}',{n:saved.size});}
  sizeLabel();
  const grid=node(form,'div');grid.className='ref-grid';
  const gallons=field(grid,'Stored gallons for people (blank if unknown)','number',{min:0,step:0.01});
  const pets=field(grid,'Number of pets','number',{min:0,step:1,required:true,value:0});
  const fire=field(grid,'Wildfire','checkbox');
  const quake=field(grid,'Earthquake','checkbox');
  const support=field(grid,'Need evacuation assistance','checkbox');
  node(form,'h3','Already completed');
  const checks={};
  for (const [id,,title] of rules) {
    if (!['water','light','aid'].includes(id)) checks[id]=field(form,title,'checkbox');
  }
  const household=()=>({size:saved.size,pets:pets.valueAsNumber,fire:fire.checked,quake:quake.checked,support:support.checked});
  function update() {
    for (const [id,,, ,when] of rules) {
      if (!checks[id]) continue;
      const hidden=!!when&&!when(household());
      checks[id].parentElement.hidden=hidden;
      checks[id].disabled=hidden;
      if(hidden) checks[id].checked=false;
    }
    label(checks.pets.nextElementSibling,'Pet supplies (pet count {n})',{n:pets.value});
  }
  update();
  node(form,'button','Generate plan').type='submit';
  const summary=status(root),out=node(root,'div');
  let generated=false;
  function render() {
    out.replaceChildren();
    if(!generated||!form.checkValidity()) {summary.textContent='';return;}
    const s={...saved.status,gallons:gallons.value===''?null:gallons.valueAsNumber};
    for(const [id,box] of Object.entries(checks)) s[id]=box.checked;
    const plan=generatePreparednessPlan(household(),s);
    summary.textContent=window.PNECLocale.t('cpt.{done} of {total} ({pct}%) · Self-report only','{done} of {total} ({pct}%) · Self-report only',
      {done:plan.complete,total:plan.total,pct:plan.percent});
    plan.groups.forEach((g,i)=>{
      if(!g.length)return;
      node(out,'h3',['Start here','Do next','Follow up'][i]);
      for(const supply of [true,false]){
        const gaps=g.filter(x=>x.supply===supply);
        if(!gaps.length)continue;
        node(out,'h4',supply?'Supplies':'Tasks');
        const list=node(out,'ul');
        for(const gap of gaps){
          const li=node(list,'li');
          node(li,'a',gap.title,{n:gap.n}).href=gap.url;
          if(gap.id==='water')node(li,'p',gap.shortfall==null?'Confirm water quantity':'Shortfall: {n} gallons',{n:gap.shortfall});
        }
      }
    });
  }
  form.addEventListener('input',()=>{update();render();});
  form.addEventListener('submit',e=>{e.preventDefault();generated=true;render();});
  function confirmed(event){
    const next=householdInput(event.detail);
    if(next.size!==saved.size)size.checked=false;
    saved=next;sizeLabel();render();
  }
  const changes=['pnec-household-saved','pnec-checklist-confirmed'];
  for(const event of changes)window.addEventListener(event,confirmed);
  window.addEventListener('pnec:language-changed',render);
  return ()=>{
    for(const event of changes)window.removeEventListener(event,confirmed);
    window.removeEventListener('pnec:language-changed',render);
    root.hidden=true;root.replaceChildren();
  };
}
