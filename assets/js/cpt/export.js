// AI reference #64. All copies and downloads are initiated by the visitor.
import {selectionInput} from './inputs.js';
import {action,choice,node,status,label} from './view.js';
const clean=value=>String(value||'').replace(/[\r\n\u0000-\u001f\u202a-\u202e]/g,' ').trim();
export function buildEventDocument(ids,events,{language,style,base}) {
  const seen=new Set(),entries=[],skipped=[];
  const date=new Intl.DateTimeFormat(language,{dateStyle:style,timeStyle:'short',timeZone:'America/Los_Angeles'});
  for(const id of selectionInput(ids)){
    const e=events.find(row=>row?.id===id);
    let reason;
    if(seen.has(id))reason='Duplicate';
    else if(!e||e.private||e.public===false||!e.start_utc||!Number.isFinite(Date.parse(e.start_utc)))reason='Unavailable';
    else if(e.status!=='scheduled')reason=e.status==='cancelled'?'Cancelled':'Unavailable';
    seen.add(id);
    if(reason) {skipped.push({id,reason});continue;}
    const url=new URL(base);url.searchParams.set('event',id);
    entries.push([clean(e.title),date.format(new Date(e.start_utc))+' PT',clean(e.location),url.href].filter(Boolean));
  }
  return {entries,skipped,text:entries.map(lines=>lines.join('\n')).join('\n\n')};
}
export function buildEventFlyer(ids,events,options) {
  const data=buildEventDocument(ids,events,options);
  return {...data,accent:options.color==='blue'?'#144b79':'#15543c'};
}
function png(flyer,heading) {
  const canvas=document.createElement('canvas');
  canvas.width=960;
  const ctx=canvas.getContext('2d'),lines=[];
  const add=(text,font,height)=>{
    ctx.font=font;
    let line='';
    for(const chr of Array.from(text)){
      if(ctx.measureText(line+chr).width>850){lines.push({line,font,height});line='';}
      line+=chr;
    }
    lines.push({line,font,height});
  };
  add(heading,'bold 42px sans-serif',70);
  for (const entry of flyer.entries){
    entry.forEach((text,i)=>add(text,i?'24px sans-serif':'bold 30px sans-serif',i?34:48));
    add('','20px sans-serif',32);
  }
  const height=lines.reduce((sum,l)=>sum+l.height,100);
  if(height>12000)throw new RangeError('Flyer too large');
  canvas.height=height;
  ctx.fillStyle='white';ctx.fillRect(0,0,960,height);
  ctx.fillStyle=flyer.accent;ctx.fillRect(0,0,960,16);
  let y=36;
  for(const row of lines){
    y+=row.height;
    ctx.direction=row.line.startsWith('https://')?'ltr':document.documentElement.dir||'ltr';
    ctx.textAlign='start';ctx.font=row.font;
    ctx.fillText(row.line,ctx.direction==='rtl'?910:50,y);
  }
  return canvas.toDataURL('image/png');
}
export function mountExport({panel,output,getIds},fetchOne,base){
  const grid=node(output,'div');grid.className='ref-grid';
  const style=choice(grid,'Date format',[['medium','Medium'],['full','Full date']]);
  const color=choice(grid,'Flyer color',[['green','Green'],['blue','Blue']]);
  const message=status(output);
  let revision=0;
  const preview=action(output,'Preview document and flyer',async()=>{
    reset();const ticket=revision,ids=getIds();
    preview.disabled=true;
    try{
      const results=await Promise.allSettled(ids.map(id=>fetchOne(id)));
      if(ticket!==revision)return;
      const events=results.filter(r=>r.status==='fulfilled').map(r=>r.value);
      const flyer=buildEventFlyer(ids,events,{base,style:style.value,color:color.value,language:window.PNECLocale.language});
      label(message,'Included: {n} · Skipped: {k}',{n:flyer.entries.length,k:flyer.skipped.length});
      for(const {id,reason} of flyer.skipped){
        const line=node(area,'p');line.append('#'+id+' · ');node(line,'span',reason);
      }
      if(!flyer.entries.length)return;
      const doc=fieldForCopy(area,flyer.text);
      action(area,'Copy for Google Docs',async()=>{
        try{await navigator.clipboard.writeText(doc.value);if(ticket===revision)label(message,'Copied');}
        catch{if(ticket===revision){doc.focus();doc.select();label(message,'Use the copy command on the selected text.');}}
      });
      const box=node(area,'section');box.className='ref-flyer';box.style.borderColor=flyer.accent;
      const heading=node(box,'h3','PNEC events');
      for(const entry of flyer.entries){
        const card=node(box,'article');
        entry.forEach((value,i)=>{
          const el=node(card,i?'p':'h4');el.dir='auto';el.setAttribute('translate','no');el.textContent=value;
        });
      }
      action(area,'Download flyer (PNG)',()=>{
        try{
          const a=document.createElement('a');a.href=png(flyer,heading.textContent);
          a.download='pnec-events.png';a.click();
        }catch{label(message,'Try fewer events.');}
      });
    }catch{label(message,'Preview unavailable');}
    finally{preview.disabled=!getIds().length;}
  });
  const area=node(output,'div');
  function reset(){revision++;area.replaceChildren();label(message,'');preview.disabled=!getIds().length;}
  panel.addEventListener('picks-changed',reset);
  grid.addEventListener('change',reset);
  window.addEventListener('pnec:language-changed',reset);
  reset();
}
function fieldForCopy(parent,text){
  const group=node(parent,'label');node(group,'span','Document text');
  const area=node(group,'textarea');area.readOnly=true;area.value=text;area.dir='auto';
  return area;
}
