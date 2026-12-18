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
// Do not accept personal data until the workshop's WordPress site confirms CF7 is ready.
const workshop='https://rem-tross.by/wp-json/';
const forms=all('form.request');
let config=null;
let checking=false;
let lastCheck=0;
function validConfig(c){
  return c && Number.isSafeInteger(c.form) && c.form>0 && Number.isSafeInteger(c.page) && c.page>0 &&
    typeof c.proof==='string' && /^[a-f0-9]{32,64}$/i.test(c.proof) &&
    typeof c.version==='string' && /^[0-9.]+$/.test(c.version);
}
async function connectForms(){
  if(checking || config || !forms.length)return;
  checking=true;
  lastCheck=Date.now();
  const controller=new AbortController();
  const timer=setTimeout(()=>controller.abort(),5000);
  try{
    const url=workshop+'tros/v1/lead-config?page='+encodeURIComponent(document.body.dataset.page);
    const response=await fetch(url,{cache:'no-store',credentials:'omit',redirect:'error',referrerPolicy:'origin',signal:controller.signal});
    if(!response.ok)return;
    const result=await response.json();
    if(!validConfig(result))return;
    config=result;
    forms.forEach(form=>{
      one('.availability',form).hidden=true;
      one('[type=submit]',form).disabled=false;
    });
  }catch{/* The phone link remains accessible even without a server or JavaScript. */}
  finally{
    clearTimeout(timer);
    checking=false;
    if(!config)forms.forEach(form=>{one('.availability span',form).textContent='Форму можно заполнить. Отправка пока недоступна.';});
  }
}
async function submitRequest(form) {
  if(!config || form.hasAttribute('aria-busy')) return;
  const status=one('.feedback',form);
  status.textContent='';
  const fields=all('[required]',form);
  let first=null;
  for(const field of fields){
    const message=fieldError(field.name,field.value);
    error(field,message);
    if(message && !first) first=field;
  }
  if(first){first.focus();return;}
  const data=new FormData(form);
  const {form:id,version,page,proof}=config;
  data.set('_wpcf7',id);
  data.set('_wpcf7_version',version);
  data.set('_wpcf7_locale','ru_RU');
  data.set('_wpcf7_unit_tag','wpcf7-f'+id+'-p'+page+'-o'+(forms.indexOf(form)+1));
  data.set('_wpcf7_container_post',page);
  data.set('_tros_page_id',page);
  data.set('_tros_proof',proof);
  const submit=one('[type=submit]',form);
  const controller=new AbortController();
  const timeout=setTimeout(()=>controller.abort(),30000);
  form.setAttribute('aria-busy','true');
  submit.disabled=true;
  fields.forEach(f=>f.readOnly=true);
  status.textContent='Отправляем заявку…';
  try {
    const response=await fetch(workshop+'contact-form-7/v1/contact-forms/'+id+'/feedback',{
      method:'POST',body:data,credentials:'omit',redirect:'error',referrerPolicy:'origin',signal:controller.signal});
    if(!response.ok)throw new Error('No acknowledgement');
    const payload=await response.json();
    if(payload.contact_form_id!==id)throw new Error('Unexpected response');
    if(payload.tros_received===true){
      status.textContent='Спасибо! Мастер перезвонит по указанному номеру.';
      form.reset();
      fields.forEach(f=>f.readOnly=false);
      if(form===repair){ saved.clear(); lastKey=''; }
    }else{
      status.textContent=payload.message || 'Не удалось отправить заявку. Попробуйте ещё раз или позвоните мастеру.';
      for(const invalid of payload.invalid_fields || []){
        const el=fields.find(f=>f.name===invalid.field);
        if(el)error(el,invalid.message);
      }
    }
  }catch{
    status.textContent='Не удалось подтвердить отправку. Проверьте соединение или позвоните мастеру.';
  }finally{
    clearTimeout(timeout);
    fields.forEach(f=>f.readOnly=false);
    submit.disabled=false;
    form.removeAttribute('aria-busy');
    status.scrollIntoView({block:'nearest'});
  }
}
for (const form of forms) {
  form.noValidate=true;
  form.addEventListener('focusin',()=>{
    if(!config && Date.now()-lastCheck>15000)connectForms();
  });
  form.addEventListener('submit',event=>{event.preventDefault();submitRequest(form);});
  form.addEventListener('input',event=>{
    if(event.target.closest('.field')){
      error(event.target);
      one('.feedback',form).textContent='';
    }
  });
}
window.addEventListener('online',connectForms);
connectForms();
