'use strict';

const one = (query, parent = document) => parent.querySelector(query);
const all = (query, parent = document) => Array.from(parent.querySelectorAll(query));
const expanded = (el) => el.getAttribute('aria-expanded') === 'true';
function expand(el, active) {
  el.setAttribute('aria-expanded', String(active));
  document.getElementById(el.getAttribute('aria-controls')).hidden = !active;
}

const root = document.documentElement;
const theme = one('.theme-toggle');
function applyTheme(name, remember = false) {
  const dark = name === 'dark';
  root.dataset.theme = dark ? 'dark' : 'light';
  one('meta[name="theme-color"]').content = dark ? '#14161a' : '#ffffff';
  theme.setAttribute('aria-pressed', String(dark));
  theme.title = dark ? 'Включить светлую тему' : 'Включить тёмную тему';
  if (remember) {
    try { localStorage.setItem('tros.color-theme',root.dataset.theme); } catch {}
  }
}
applyTheme(root.dataset.theme);
theme.addEventListener('click', () => applyTheme(root.dataset.theme === 'dark' ? 'light' : 'dark', true));
window.addEventListener('storage', event => {
  if (event.key === 'tros.color-theme') applyTheme(event.newValue);
});
window.addEventListener('pageshow', event => {
  if(event.persisted) { try { applyTheme(localStorage.getItem('tros.color-theme')); } catch {} }
});

const menu = one('.nav-toggle');
const nav = one('.nav');
const dropdown = one('.services-toggle');
function setMenu(visible) {
  menu.setAttribute('aria-expanded',String(visible));
  menu.setAttribute('aria-label',visible ? 'Закрыть меню' : 'Открыть меню');
  nav.classList.toggle('open', visible);
  if (!visible) expand(dropdown, false);
}
menu.addEventListener('click', () => {
  setMenu(!expanded(menu));
  if(expanded(menu)) dropdown.focus({preventScroll:true});
});
dropdown.addEventListener('click', () => expand(dropdown,!expanded(dropdown)));
nav.addEventListener('click', e => { if(e.target.closest('a')) setMenu(false); });
window.matchMedia('(max-width:1040px)').addEventListener('change', () => setMenu(false));
const points = all('.spot button');
function closeSpots(except) { points.forEach(btn => { if(btn !== except) expand(btn,false); }); }
for(const btn of points) {
  btn.addEventListener('click', () => {
    closeSpots(btn);
    expand(btn,!expanded(btn));
  });
}
function clearOutside(e) {
  if(!e.target.closest('.dropdown')) expand(dropdown,false);
  if(!e.target.closest('.site-header')) setMenu(false);
  if(!e.target.closest('.spot')) closeSpots();
}
document.addEventListener('click',clearOutside);
document.addEventListener('focusin',clearOutside);
document.addEventListener('keydown', event => {
  if(event.key !== 'Escape' || one('dialog[open]')) return;
  if(expanded(dropdown)) {
    expand(dropdown,false);
    dropdown.focus();
  } else if(expanded(menu)) {
    setMenu(false);
    menu.focus();
  } else closeSpots();
});

const symptoms=all('.symptom');
symptoms.forEach(btn => btn.addEventListener('click', () => {
  const show = !expanded(btn);
  symptoms.forEach(el => expand(el,el === btn && show));
  if(show) {
    const region = document.getElementById(btn.getAttribute('aria-controls'));
    if(region.getBoundingClientRect().bottom > innerHeight - 18) {
      region.scrollIntoView({block:'nearest'});
    }
  }
}));
const parts=all('.hotspot,.fault');
function highlight(selected) {
  parts.forEach(el => el.setAttribute('aria-pressed',String(el.dataset.part===selected.dataset.part)));
}
for (const part of parts) {
  part.addEventListener('click', () => highlight(part));
  if (part.classList.contains('hotspot')) part.addEventListener('keydown', event => {
    if (event.key === ' ' || event.key === 'Enter') {
      event.preventDefault();
      highlight(part);
    }
  });
}
if(parts.length) highlight(parts[0]);

// Only the current page keeps drafts. Personal details never go in a site URL.
const modal = one('#contact');
const repair = one('form',modal);
const saved = new Map();
let lastKey = '';
function error(field,msg='') {
  field.setAttribute('aria-invalid',msg ? 'true':'false');
  document.getElementById(field.id+'-error').textContent=msg;
}
all('[data-request]').forEach(button => button.addEventListener('click', () => {
  if (!repair.hasAttribute('aria-busy')) {
    if(lastKey) saved.set(lastKey,repair.elements.issue.value);
    lastKey = [button.dataset.request,button.dataset.draft || ''].join('/');
    repair.dataset.subject=button.dataset.request;
    repair.elements.issue.value=saved.get(lastKey) ?? button.dataset.draft ?? '';
    one('#dialog-heading').textContent=button.textContent.trim();
    one('.feedback',repair).textContent='';
    all('[required]',repair).forEach(field => error(field));
  }
  modal.showModal();
  modal.scrollTop=0;
}));
one('.close',modal).addEventListener('click', () => modal.close());
modal.addEventListener('click', e => { if(e.target===modal) modal.close(); });

function fieldError(name,value) {
  const text=value.trim();
  if(name==='phone'){
    const count=text.replace(/\D/g,'').length;
    if(!/^\+?[0-9() .-]+$/.test(text) || count<7 || count>15 || text.length>32)
      return 'Укажите номер телефона с кодом города или оператора.';
  } else if(name==='model'){
    if(!/[\p{L}\p{N}]/u.test(text) || text.length>85) return 'Укажите модель автомобиля.';
  } else if(text.length<2 || text.length>450 || !/[\p{L}\p{N}]/u.test(text)) {
    return 'Коротко опишите, что случилось.';
  }
  return '';
}
function emailLink(recipient,topic,values) {
  const body=['Номер телефона: '+values.phone.trim(),'Модель: '+values.model.trim(),
    'Что случилось: '+values.issue.trim()].join('\r\n');
  return recipient+'?subject='+encodeURIComponent('Заявка ТРОС КПП · '+topic)+'&body='+encodeURIComponent(body);
}
async function submitRequest(form) {
  if(form.hasAttribute('aria-busy')) return;
  const status=one('.feedback',form);
  status.textContent='';
  let first=null;
  for(const field of all('[required]',form)){
    const message=fieldError(field.name,field.value);
    error(field,message);
    if(message && !first) first=field;
  }
  if(first){first.focus();return;}
  const data=new FormData(form);
  // GitHub Pages and the static preview have no mail transport.
  if(form.action.startsWith('mailto:')){
    status.textContent='Подтвердите отправку в почтовом приложении. Если оно не открылось, напишите на '+form.action.slice(7)+'.';
    window.location.href=emailLink(form.action,form.dataset.subject,Object.fromEntries(data));
    return;
  }
  const submit=one('[type="submit"]',form);
  const fields=all('[required]',form);
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),25000);
  form.setAttribute('aria-busy','true');
  submit.disabled=true;
  fields.forEach(f=>f.readOnly=true);
  status.textContent='Отправляем заявку…';
  try {
    const response=await fetch(form.action,{method:'POST',credentials:'same-origin',mode:'same-origin',
      body:data,headers:{Accept:'application/json'},signal:controller.signal});
    const payload=await response.json();
    if(response.ok && payload.success===true){
      status.textContent='Спасибо! Мастер перезвонит по указанному номеру.';
      form.reset();
      if(form===repair){ saved.clear(); lastKey=''; }
    } else {
      status.textContent=payload?.data?.message || 'Не удалось отправить заявку. Попробуйте ещё раз или позвоните мастеру.';
    }
  } catch {
    status.textContent='Не удалось подтвердить отправку. Проверьте соединение или позвоните мастеру.';
  } finally {
    clearTimeout(timeout);
    fields.forEach(f=>f.readOnly=false);
    submit.disabled=false;
    form.removeAttribute('aria-busy');
    status.scrollIntoView({block:'nearest'});
  }
}
for (const form of all('form.request')) {
  form.noValidate=true;
  form.addEventListener('submit',event=>{event.preventDefault();submitRequest(form);});
  form.addEventListener('input',event=>{
    if(event.target.closest('.field')){
      error(event.target);
      one('.feedback',form).textContent='';
    }
  });
}
