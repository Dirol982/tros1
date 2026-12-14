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

// Form data stays in memory. Each visitor chooses which messenger receives the draft.
const number = document.body.dataset.number;
const modal = one('#contact');
const repair = one('form',modal);
const saved = new Map();
let lastKey = '';
function clearDraft(form) {
  one('.feedback',form).textContent='';
  one('.draft',form).hidden=true;
  one('.draft pre',form).textContent='';
  one('.again',form).removeAttribute('href');
}
function error(field,msg='') {
  field.setAttribute('aria-invalid',msg ? 'true':'false');
  document.getElementById(field.id+'-error').textContent=msg;
}
all('[data-request]').forEach(button => button.addEventListener('click', () => {
  if(lastKey) saved.set(lastKey,repair.elements.issue.value);
  lastKey = [button.dataset.request,button.dataset.draft || ''].join('/');
  repair.dataset.subject=button.dataset.request;
  repair.elements.issue.value=saved.get(lastKey) ?? button.dataset.draft ?? '';
  one('#dialog-heading').textContent=button.textContent.trim();
  clearDraft(repair);
  all('[required]',repair).forEach(field => error(field));
  modal.showModal();
  modal.scrollTop=0;
}));
one('.close',modal).addEventListener('click', () => modal.close());
modal.addEventListener('click', e => { if(e.target===modal) modal.close(); });

function validate(form) {
  const help = {car:'Укажите марку, модель и год автомобиля.',issue:'Опишите проблему или задайте вопрос.',city:'Напишите название вашего города.'};
  let first = null;
  for (const field of all('[required]',form)) {
    const ok = field.value.trim().length >= 2 && /[\p{L}\p{N}]/u.test(field.value);
    error(field,ok ? '' : (help[field.name]||'Выберите вариант.'));
    if (!ok && !first) first=field;
  }
  if(first) first.focus();
  return !first;
}
function makeText(subject, values) {
  const {city,part,car,issue}=values;
  let intro='Здравствуйте! Интересует '+subject.charAt(0).toLowerCase()+subject.slice(1)+'.';
  if (subject==='Вопрос мастеру') intro='Здравствуйте!';
  if (subject==='Оценка по фотографиям') intro='Здравствуйте! Можно предварительно оценить ремонт по фото?';
  if (city) intro='Здравствуйте! Подскажите, как передать деталь в Минск и получить её обратно?';
  return [intro,car && 'Автомобиль — '+car,city && 'Город — '+city,part,issue,
    subject==='Изготовление троса' && 'Какие ещё замеры нужны для изготовления?'
  ].filter(Boolean).join('\n');
}
function messengerURL(channel,phone,body) {
  const encoded=encodeURIComponent(body);
  return channel==='tg'
    ? 'https://t.me/'+phone+'?text='+encoded
    : 'viber://chat?number='+encodeURIComponent(phone)+'&draft='+encoded;
}
function selectDraft(form) {
  const pre=one('pre',form);
  pre.focus();
  const selection=window.getSelection();
  const range=document.createRange();
  range.selectNodeContents(pre);
  selection.removeAllRanges();
  selection.addRange(range);
}
async function copyDraft(form, manual=false) {
  const msg=one('pre',form).textContent;
  const feedback=one('.feedback',form);
  let ok=false;
  try { await navigator.clipboard.writeText(msg); ok=true; }
  catch {
    if (manual) {
      selectDraft(form);
      try { ok=document.execCommand('copy'); } catch {}
    }
  }
  if (msg!==one('pre',form).textContent) return;
  if(manual) feedback.textContent=ok ? 'Текст скопирован. Вставьте его в чат.' : 'Текст выделен. Скопируйте его и вставьте в чат.';
  else feedback.textContent=ok ? 'Текст скопирован. Если поле Viber пустое, вставьте текст и подтвердите отправку.' : 'Если Viber не подставил текст, скопируйте его ниже и вставьте в чат.';
}
function prepare(form, channel) {
  clearDraft(form);
  if (!validate(form)) return;
  const values = Object.fromEntries([...new FormData(form)].map(([k,v])=>[k,v.trim()]));
  const body=makeText(form.dataset.subject,values);
  const url=messengerURL(channel,number,body);
  one('pre',form).textContent=body;
  const link=one('.again',form);
  link.href=url;
  const telegram=channel==='tg';
  link.target=telegram ? '_blank' : '_self';
  link.textContent=telegram?'Открыть Telegram':'Открыть Viber';
  one('.draft',form).hidden=false;
  one('.feedback',form).textContent=telegram
    ? 'Подтвердите отправку в Telegram. Если чат не открылся, найдите мастера по номеру и скопируйте текст ниже.'
    : 'Вставьте текст в Viber и подтвердите отправку.';
  if(!telegram) copyDraft(form);
  // Never report a successful send based only on a chat link.
  link.click();
  requestAnimationFrame(()=>one('.feedback',form).scrollIntoView({block:'nearest'}));
}
for (const form of all('form.request')) {
  form.addEventListener('submit',event=>{
    event.preventDefault();
    prepare(form,event.submitter?.value || 'tg');
  });
  form.addEventListener('input',event=>{
    if(event.target.closest('.field')) {
      error(event.target);
      clearDraft(form);
    }
  });
  one('.copy',form).addEventListener('click',()=>copyDraft(form,true));
}

