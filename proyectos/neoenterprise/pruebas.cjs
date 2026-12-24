// Ejecutar desde la raíz con node proyectos/neoenterprise/pruebas.cjs. Necesita Playwright.
// Sin servidor, claves ni internet: las respuestas de la app y las dos librerías están simuladas.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');

const HTML=fs.readFileSync(path.join(__dirname,'chat.html'),'utf8');
const WEB='http://neoenterprise.test/';
const TEXTO='**Hola** <img src=x onerror="window.atacado=1">\nSegunda línea';
const CONVERSACION={id:'c1',engine:'claude',tier:'opus',title:'Plan de prueba',updated:1766500000,messages:2};
const JSONS={
  '/status':{has_key:true,provisioned:true,gpt_ready:true,gpt_available:true},
  '/memoria':{proyectos:[{nombre:'Proyecto de prueba con un nombre bastante largo',fase_actual:'En curso',proximos_pasos:['Validar']}]},
  '/conversations':{conversations:[CONVERSACION]},
  '/conversations/c1':{...CONVERSACION,messages:[{role:'user',text:'Hola'},{role:'assistant',text:TEXTO}]},
  '/files/c1':{files:[]},
};
const LIBRERIAS="window.marked={setOptions(){},parse:t=>'<p>'+t+'</p>'};window.DOMPurify={addHook(){},sanitize:t=>t.replace(/<img[^>]*>/g,'')};";

async function abrir(browser,ancho,librerias){
  const page=await browser.newPage({viewport:{width:ancho,height:740}});
  page.setDefaultTimeout(4000);
  page.errores=[];
  page.on('pageerror',e=>page.errores.push(e.message));
  await page.route('**/*',ruta=>{
    const url=new URL(ruta.request().url());
    if(url.origin+'/'!==WEB){
      if(librerias==='colgadas')return;   // la descarga no termina nunca
      return librerias?ruta.fulfill({contentType:'text/javascript',headers:{'access-control-allow-origin':'*'},body:''}):ruta.abort();
    }
    if(url.pathname==='/')return ruta.fulfill({contentType:'text/html',body:HTML});
    return ruta.fulfill({json:JSONS[url.pathname]??{}});
  });
  if(librerias===true)await page.addInitScript(LIBRERIAS);
  await page.goto(WEB,{waitUntil:'commit'});
  await page.waitForFunction(()=>document.getElementById('statusLabel')?.textContent==='Listo');
  return page;
}
// Controles visibles que quedan fuera de la pantalla.
const fuera=page=>page.evaluate(()=>[...document.querySelectorAll('button,textarea,a')].filter(e=>{
  const r=e.getBoundingClientRect();
  return e.checkVisibility({visibilityProperty:true})&&r.width&&(r.right>innerWidth+1||r.left<-1);
}).map(e=>e.id||e.textContent));

async function run(){
  const browser=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
  try{
    for(const ancho of [320,375,768]){
      const page=await abrir(browser,ancho,true);
      assert.deepEqual(await fuera(page),[],`controles fuera a ${ancho} px`);
      assert.ok((await page.locator('#input').boundingBox()).width>=130,`cuadro de texto estrecho a ${ancho} px`);
      assert.equal(await page.locator('#sidebar').isVisible(),false);
      await page.click('#menuBtn');
      assert.equal(await page.getAttribute('#menuBtn','aria-expanded'),'true');
      await page.waitForTimeout(300);
      assert.deepEqual(await fuera(page),[],`menú fuera a ${ancho} px`);
      await page.keyboard.press('Escape');
      await page.locator('#sidebar').waitFor({state:'hidden'});
      await page.click('#menuBtn');
      await page.click('text=Plan de prueba');
      await page.locator('#sidebar').waitFor({state:'hidden'});
      await page.waitForTimeout(500);   // fin de la animación
      assert.equal(await page.locator('.message.assistant').count(),1);
      assert.deepEqual(await fuera(page),[],`conversación fuera a ${ancho} px`);
      assert.deepEqual(page.errores,[]);
      await page.close();
    }
    console.log('OK móvil: controles a la vista y menú de conversaciones');

    const ancha=await abrir(browser,1280,true);
    assert.equal(await ancha.locator('#sidebar').isVisible(),true);
    assert.equal(await ancha.locator('#menuBtn').isVisible(),false);
    await ancha.close();
    console.log('OK escritorio: barra lateral fija');

    for(const librerias of [false,'colgadas']){
      const page=await abrir(browser,1280,librerias);
      await page.click('text=Plan de prueba');
      const burbuja=page.locator('.message.assistant .bubble');
      assert.equal(await burbuja.innerText(),TEXTO);
      assert.equal(await burbuja.locator('img').count(),0);
      assert.equal(await page.evaluate(()=>window.atacado),undefined);
      assert.deepEqual(page.errores,[]);
      await page.close();
    }
    console.log('OK sin librerías: la app arranca y el texto sale escapado');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exit(1);});
