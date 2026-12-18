// Tests on the pure text and URL helpers, without opening messaging apps.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const script=fs.readFileSync((process.argv[2]||'dist')+'/assets/app.js','utf8');
const ctx={};
vm.runInNewContext(script.slice(script.indexOf('function makeText'),script.indexOf('function selectDraft')),ctx);
const phone='+375295708247';
for (const [subject,data] of [
 ['Ремонт троса ручного тормоза',{car:'Ford Focus 2011',issue:'Ручник с рычагом.'}],
 ['Ремонт троса электронного стояночного тормоза',{car:'BMW X5 2010',issue:'У меня электронный ручник с кнопкой.'}],
 ['Передача детали в Минск',{city:'Гродно',part:'Трос электронного ручника'}],
 ['Диагностика КПП',{car:'VW Passat B8 2018',issue:'Заедает 1 & 2 + задняя'}],
 ['Вопрос мастеру',{issue:'Уточнить цену? Трос #1'}],
 ['Передача детали в Минск',{city:'Гомель',part:'Кулиса с тросами'}],
 ['Изготовление троса',{car:'Volvo V40',part:'Старый трос',issue:'Длина 84 см'}],
 ['Ремонт кулисы КПП',{car:'Fiat Bravo',issue:'Люфт рычага'}]
]){
 const body=ctx.makeText(subject,data);
 Object.values(data).forEach(v=>assert.ok(body.includes(v)));
 for(const channel of ['tg','vb']) {
   const u=new URL(ctx.messengerURL(channel,phone,body));
   if(channel==='tg') {
     assert.equal(u.origin,'https://t.me');assert.equal(u.pathname,'/'+phone);
     assert.equal(u.searchParams.get('text'),body);
   }else{
     assert.equal(u.protocol,'viber:');assert.equal(u.hostname,'chat');
     assert.equal(u.searchParams.get('number'),phone);assert.equal(u.searchParams.get('draft'),body);
   }
 }
}
console.log('All 16 messenger draft tests passed.');
