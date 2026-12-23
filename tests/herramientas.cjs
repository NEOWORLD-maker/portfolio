// Ejecutar desde la raíz con node tests/herramientas.cjs
const fs = require('node:fs');
const assert = require('node:assert/strict');
const vm = require('node:vm');
const tools = fs.readdirSync('herramientas').map(name=>'herramientas/'+name+'/index.html').filter(p=>fs.existsSync(p));
assert.ok(tools.length);
for(const path of tools){
  const html = fs.readFileSync(path,'utf8');
  const js = html.match(/<script>([\s\S]*?)<\/script>/)[1];
  new vm.Script(js,{filename:path});
  const parser = js.match(/function num\(value\)\{[\s\S]*?\n\}/)[0];
  const num = vm.runInNewContext(parser+';num');
  for(const [input, expected] of [['1.500',1500],['1.500,00 €',1500],['1,500.00',1500],
      ['1,500',1.5],['0.125',.125],['-2 500,45',-2500.45],['12,5%',12.5],
      ['1.234.567',1234567],['2.50',2.5],[0,0]]){
    assert.equal(num(input),expected,path+' '+input);
  }
  for(const input of ['12abc','--1','1 2','1.2.3','',null,'Infinity','2,2,2','1e9']){
    assert.ok(Number.isNaN(num(input)),path+' '+input);
  }
  const input={value:'12abc',setAttribute(){},setCustomValidity(v){this.error=v}};
  const button={dataset:{}}, alert={};
  input.after=element=>{input.nextElementSibling=element};
  const document={createElement:()=>({classList:{contains:()=>true},setAttribute(){},
      remove(){input.nextElementSibling=null}}),querySelectorAll:s=>s==='input.num'?[input]:[button],
    getElementById:()=>alert,body:{classList:{toggle(){}}}};
  const validate = vm.runInNewContext(js.match(/function validarNumeros\(\)\{[\s\S]*?\n\}/)[0]
    +';validarNumeros',{document,num});
  assert.equal(validate(),false);
  assert.ok(button.disabled && input.error && !alert.hidden);
  input.value='1.500';
  assert.ok(validate() && !button.disabled && !input.error && alert.hidden);
  assert.match(input.nextElementSibling.textContent,/1500/);
  input.value='1.125%';
  validate();
  assert.match(input.nextElementSibling.textContent,/1125/);
  input.value='0.125';
  validate();
  assert.equal(input.nextElementSibling,null);
  if(path.includes('tesoreria')){
    const textoCSV=vm.runInNewContext(js.match(/^const textoCSV=.*$/m)[0]+';textoCSV');
    for(const [nombre,esperado] of [['a\r=1+1','a =1+1'],['a\r\n=1+1','a =1+1'],['a,=1+1',"a,'=1+1"],
        ['a; =1+1',"a; '=1+1"],['a,"=1+1',"a,\"'=1+1"],['a,\r@x',"a, '@x"],['Alquiler, luz y agua','Alquiler, luz y agua']]){
      assert.equal(textoCSV(nombre),esperado);
    }
    const st={saldo:'1.500',filas:[{t:'c',v:['1,500.00']},{t:'p',v:['500,50']}]};
    const calc=vm.runInNewContext(js.match(/^function calc\(\).*$/m)[0]+';calc',
      {num,st,z:()=>Array(13).fill('')});
    assert.deepEqual([...calc().fin],Array(13).fill(2499.5));
    const example=js.match(/const EJ=\(\)=>\(\{[\s\S]*?\}\);/)[0];
    Object.assign(st,vm.runInNewContext(example+';EJ()',{lunes:()=>'2026-01-05'}));
    const balances=[...calc().fin];
    assert.equal(balances.indexOf(Math.min(...balances))+1,8);
    assert.equal(Math.min(...balances),10600);
    assert.equal(balances.at(-1),21400);
    assert.equal(balances.filter(v=>v<num(st.colchon)).length,2);
  }
  console.log('OK',path);
}
