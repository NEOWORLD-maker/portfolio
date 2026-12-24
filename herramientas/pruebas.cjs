// Idioma, teclado y móvil de las calculadoras. Ejecutar desde la raíz con node herramientas/pruebas.cjs
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
const url=(d,lang)=>pathToFileURL('herramientas/'+(d?d+'/':'')+'index.html').href+(lang?'?lang='+lang:'');
const herramientas=fs.readdirSync('herramientas').filter(d=>fs.existsSync('herramientas/'+d+'/index.html'));
const errores=[];
let browser;

async function abrir(d,{lang,ancho=1280,datos}={}){
  const contexto=await browser.newContext({viewport:{width:ancho,height:900}});
  const page=await contexto.newPage();
  page.setDefaultTimeout(5000);
  page.on('pageerror',e=>errores.push(d+': '+e.message));
  page.on('request',r=>{if(!/^(file|data|blob):/.test(r.url()))errores.push(d+': petición externa '+r.url())});
  if(datos)await page.addInitScript(o=>{
    if(localStorage.length)return;
    for(const [k,v] of Object.entries(o))localStorage.setItem(k,JSON.stringify(v));
  },datos);
  await page.goto(url(d,lang));
  return page;
}
const guardado=(page,k)=>page.evaluate(k=>JSON.parse(localStorage.getItem(k)),k);
const foco=page=>page.evaluate(()=>({...document.activeElement.dataset,id:document.activeElement.id}));
async function descargar(page,selector){
  const [archivo]=await Promise.all([page.waitForEvent('download'),page.click(selector)]);
  return fs.readFileSync(await archivo.path());
}

const pruebas={
  async 'todas: idioma, sin desbordar en móvil y salto al contenido'(){
    for(const d of ['',...herramientas]){
      const page=await abrir(d,{ancho:320});
      assert.equal(await page.getAttribute('html','lang'),'es');
      const titulo=await page.innerText('h1');
      for(const lang of ['es','en']){
        const [total,visible]=await page.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);
        assert.ok(total<=visible,d+' '+lang+' desborda: '+total);
        if(lang==='es')await page.click('#idioma');
      }
      assert.equal(await page.getAttribute('html','lang'),'en');
      assert.notEqual(await page.innerText('h1'),titulo);
      await page.reload();
      assert.equal(await page.getAttribute('html','lang'),'en',d+' no recuerda el idioma');
      assert.equal(await page.locator('[data-en]:not([data-es])').count(),0);
      await page.keyboard.press('Tab');
      await page.keyboard.press('Enter');
      assert.equal((await foco(page)).id,'contenido');
      await page.context().close();
    }
  },
  async 'portal: abre las herramientas en el idioma elegido'(){
    const page=await abrir('');
    await page.click('#idioma');
    await page.click('.tarjeta');
    assert.equal(await page.innerText('h1'),'Unit economics');
  },
  async 'cifras: cambiar de idioma no altera ningún valor'(){
    const datos={ticket:'1.500',margen:'12,5%',frec:'1,125',baja:'0,0000001',gasto:'1.234.567,89',nuevos:'2 500,45',fijos:'12abc'};
    const page=await abrir('unidad-economica',{datos:{'neoskills-unidad-economica':datos}});
    const leer=()=>page.evaluate(()=>campos.map(c=>num($('#'+c).value)));
    const antes=await leer();
    assert.deepEqual(antes.slice(0,6),[1500,12.5,1.125,1e-7,1234567.89,2500.45]);
    await page.click('#idioma');
    assert.deepEqual(await leer(),antes);
    assert.equal(await page.inputValue('#frec'),'1.125');
    assert.equal(await page.inputValue('#fijos'),'12abc');
    await page.reload();
    assert.deepEqual(await leer(),antes);
    for(const [escrito,valor] of [['1,500',1500],['1,234,567',1234567],['1.500',1.5],['€1,500.25',1500.25],['1.500,00',1500]]){
      await page.fill('#ticket',escrito);
      assert.equal((await leer())[0],valor,'inglés '+escrito);
      const [pagina,disco]=await page.evaluate(()=>[num($('#ticket').value),cargar(K).ticket]);
      assert.equal(await page.evaluate(s=>{const l=idioma;idioma='es';try{return num(s)}finally{idioma=l}},disco),pagina,'guardado '+escrito);
    }
    await page.fill('#ticket','1,500');
    await page.click('#idioma');
    assert.equal(await page.inputValue('#ticket'),'1500');
  },
  async 'sensibilidad: una tasa con tres decimales no se lee como miles'(){
    const page=await abrir('unidad-economica',{datos:{'neoskills-unidad-economica':{ticket:'45',margen:'55',frec:'4',baja:'0,75',gasto:'3000',nuevos:'80',fijos:'9000'}}});
    // Bajas ×1,5 = 1,125 %: 45·0,55·4/12/0,01125 = 733,3, entre 37,5 de captación.
    assert.equal(await page.innerText('#res tbody tr:last-child td:nth-of-type(3)'),'19,6');
  },
  async 'tesorería: datos anteriores, foco, CSV y copia JSON'(){
    const v=(...x)=>[...x,...Array(13-x.length).fill('')];
    const datos={inicio:'2026-01-05',saldo:'1.500',colchon:'1,500',filas:[
      {t:'c',n:'Mi cliente',v:v('1.000','2,5')},{t:'p',n:'Proveedores',v:v('100')},{t:'p',n:'a,\r=1+1; @x',v:v('1')}]};
    const page=await abrir('tesoreria-13-semanas',{lang:'en',datos:{'neoskills-tesoreria-13':datos}});
    page.on('dialog',d=>d.accept());
    assert.deepEqual(await page.locator('[data-k="n"]').evaluateAll(e=>e.map(x=>x.value)),['Mi cliente','Suppliers','a,=1+1; @x']);
    const csv=(await descargar(page,'#csv')).toString().replace(/^\uFEFF/,'').split('\n');
    assert.match(csv[0],/^Item,W1 5 Jan,W2 12 Jan/);
    assert.match(csv[1],/^Receipt: Mi cliente,1000\.00,2\.50,0\.00/);
    assert.equal(csv[3].slice(0,27),'"Payment: a, \'=1+1; \'@x",1.');
    assert.match(csv[4],/^Closing balance,2399\.00,2401\.50/);
    // Tab tras editar: el foco sigue en la celda siguiente y el saldo se actualiza.
    await page.fill('[data-j="0"][data-i="0"]','2,000');
    await page.keyboard.press('Tab');
    assert.deepEqual(await foco(page),{j:'0',i:'1',id:''});
    assert.match(await page.innerText('#tabla tr:last-child td:nth-child(2)'),/3,399/);
    const copia=JSON.parse((await descargar(page,'#backup')).toString().replace(/^\uFEFF/,''));
    assert.equal(copia.filas[0].v[0],'2000');
    assert.equal(copia.filas[0].v[1],'2,5');
    // Borrar con teclado deja el foco en la fila que ocupa el hueco.
    await page.focus('[data-del="0"]');
    await page.keyboard.press('Enter');
    assert.equal((await foco(page)).del,'0');
    await page.click('#mas-pago');
    assert.equal(await page.evaluate(()=>document.activeElement.value),'New payment');
    await page.click('#idioma');
    assert.equal(await page.inputValue('[data-j="2"][data-k="n"]'),'Nuevo pago');
    await page.click('#undo');
    assert.equal(await page.inputValue('[data-j="0"][data-i="1"]'),'2,5');
    await page.setInputFiles('#file',{name:'copia.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(copia))});
    await page.waitForFunction(()=>st.filas.length===3);
    assert.equal(await page.evaluate(()=>num(st.filas[0].v[1])),2.5);
    assert.match((await descargar(page,'#csv')).toString(),/^\uFEFFConcepto;S1 5 ene/);
  },
  async 'priorizador: flechas en el método y ranking en voz alta'(){
    const page=await abrir('priorizador',{lang:'en',ancho:390});
    await page.focus('#m-rice');
    await page.keyboard.press('ArrowRight');
    assert.equal((await foco(page)).id,'m-ice');
    assert.equal(await page.getAttribute('#m-ice','aria-checked'),'true');
    await page.waitForFunction(()=>/^Top of the ranking: /.test($('#anuncio').textContent));
    assert.equal(await page.inputValue('[data-j="0"][data-k="n"]'),'Customer referral programme');
  },
  async 'matriz: editar un nombre conserva el foco y se respeta al cambiar de idioma'(){
    const page=await abrir('matriz-de-decision');
    await page.fill('[data-o="0"]','Taller propio');
    await page.keyboard.press('Tab');
    assert.equal((await foco(page)).o,'1');
    await page.click('#idioma');
    assert.deepEqual(await page.locator('[data-o]').evaluateAll(e=>e.map(x=>x.value)),['Taller propio','Supplier B','Supplier C']);
    assert.match((await descargar(page,'#csv')).toString(),/^\uFEFFCriterion,Weight,Minimum,Taller propio,/);
  },
  async 'simulador y test A/B: mismo resultado en los dos idiomas'(){
    let page=await abrir('simulador-de-escenarios');
    const caso=()=>page.evaluate(()=>[ult.prob,ult.corte]);
    const antes=await caso();
    await page.click('#idioma');
    assert.deepEqual(await caso(),antes);
    assert.equal(await page.inputValue('[data-k="conv"][data-i="0"]'),'0.8');
    page=await abrir('test-ab');
    const visitas=(await page.innerText('#plan .kpi b')).replace(/\D/g,'');
    await page.click('#idioma');
    assert.equal((await page.innerText('#plan .kpi b')).replace(/\D/g,''),visitas);
    assert.match(await page.innerText('#eval'),/B wins/);
  },
};

async function run(){
  browser=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
  try{
    const r=await Promise.allSettled(Object.values(pruebas).map(f=>f()));
    Object.keys(pruebas).forEach((n,i)=>{
      if(r[i].status==='rejected'){process.exitCode=1;console.error('FALLO',n,r[i].reason)}else console.log('OK',n);
    });
    assert.deepEqual(errores,[]);
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
