// Check field validation and encoding without launching an external email client.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const script=fs.readFileSync((process.argv[2]||'dist')+'/assets/app.js','utf8');
const ctx={};
vm.runInNewContext(script.slice(script.indexOf('function fieldError'),script.indexOf('async function submitRequest')),ctx);
for (const phone of ['+375 (29) 123-45-67','80290000000','+1 212 555 0100']){
  const data={phone,model:'Audi A4 & A6',issue:'КПП #2 + ручник?\nЕщё &bcc=x'};
  for(const k of Object.keys(data))assert.equal(ctx.fieldError(k,data[k]),'');
  const url=new URL(ctx.emailLink('mailto:Revvik@list.ru','Ремонт КПП',data));
  assert.equal(url.pathname,'Revvik@list.ru');
  assert.deepStrictEqual([...url.searchParams.keys()],['subject','body']);
  for(const value of Object.values(data)) assert.ok(url.searchParams.get('body').includes(value));
}
for(const phone of ['123','++375291231234','+abc','9'.repeat(16),'1234567/8'])assert.ok(ctx.fieldError('phone',phone));
for(const field of ['model','issue'])for(const val of [' ','---','x'.repeat(451)])assert.ok(ctx.fieldError(field,val));
console.log('Phone, model, issue and mailto checks passed.');
