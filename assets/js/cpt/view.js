const common=new Set(['Green','All categories','Cancelled','Wildfire','Earthquake','Downed tree','Blocked route','Damaged hydrant','Other']);
// AI-authored reference UI, separate from student work.
export function node(parent, tag, key, values) {
  const el = document.createElement(tag);
  parent.append(el);
  if (key) label(el,key,values);
  return el;
}
export function label(el,key,values) {
  const l=window.PNECLocale;
  l.text(el,common.has(key)||key.startsWith('community.')?key:'cpt.'+key,key,values);
}
export function field(parent,key,type,config={}) {
  const wrapper = node(parent,'label');
  const caption = node(wrapper,'span',key);
  const input = node(wrapper,type==='select'?'select':'input');
  if (type!=='select') input.type=type;
  if (type==='checkbox') {
    wrapper.className='ref-check';
    wrapper.insertBefore(input,caption);
  }
  Object.assign(input,config);
  return input;
}
export function choice(parent,key,options) {
  const select=field(parent,key,'select');
  for (const [value,name] of options) node(select,'option',name).value=value;
  return select;
}
export function action(parent,key,fn) {
  const button=node(parent,'button',key);
  button.type='button';
  button.addEventListener('click',fn);
  return button;
}
export function status(parent) {
  const p=node(parent,'p');
  p.setAttribute('role','status');
  return p;
}
