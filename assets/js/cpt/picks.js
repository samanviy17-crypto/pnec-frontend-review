// AI reference #63. Store public IDs only. No account tokens or event details.
import {selectionInput} from './inputs.js';
import {action,node,status,label} from './view.js';
const storageKey='pnec.publicEventPicks.v1';
export function buildDaySelection(events,day,category,savedIds,occursOn) {
  const ids=new Set(selectionInput(savedIds));
  const rows=events.filter(e=>occursOn(e,day)&&(!category||category===e.category))
    .map(event=>({event,selected:ids.has(event.id),eligible:event.status==='scheduled'}));
  return {rows,count:ids.size};
}
export function mountPicks(hub) {
  let ids=[],temporary=false;
  try {
    const value=JSON.parse(localStorage.getItem(storageKey)||'[]');
    if(value.length<=20) ids=[...new Set(selectionInput(value))];
  } catch {temporary=true;}
  const panel=document.createElement('section');
  panel.className='pnec-ref';panel.id='event-picks';
  hub.querySelector('.events-filter').after(panel);
  node(panel,'h2','My event picks');
  node(panel,'p','Public event IDs are saved in this browser. Clear them on shared devices.');
  const count=status(panel),warning=status(panel);
  const clear=action(panel,'Clear picks',()=>{ids=[];sync(true);});
  const output=node(panel,'div');
  const getIds=()=>selectionInput(ids);
  function paint(button) {
    const selected=ids.includes(Number(button.dataset.pick));
    button.setAttribute('aria-pressed',String(selected));
    label(button,selected?'Remove pick':'Add to picks');
    button.disabled=!selected&&ids.length>=20;
  }
  function sync(write) {
    if(write) {
      try {localStorage.setItem(storageKey,JSON.stringify(ids));temporary=false;}
      catch {temporary=true;}
    }
    label(count,'Saved events: {n} / 20',{n:ids.length});
    label(warning,temporary?'Storage unavailable. Picks last only on this page.':'');
    clear.disabled=!ids.length;
    document.querySelectorAll('.ref-pick[data-pick]').forEach(paint);
    panel.dispatchEvent(new Event('picks-changed'));
  }
  function attach(body,event) {
    if(event.status!=='scheduled'||!Number.isSafeInteger(event.id)||event.id<1)return;
    const button=action(body,'Add to picks',()=>{
      if(ids.includes(event.id))ids=ids.filter(id=>id!==event.id);
      else if(ids.length<20)ids.push(event.id);
      sync(true);
    });
    button.dataset.pick=event.id;
    button.className='ocs__btn ref-pick';
    paint(button);
  }
  sync(false);
  return {getIds,panel,output,attach,buildDaySelection};
}
