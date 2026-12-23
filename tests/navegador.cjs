const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {pathToFileURL}=require('node:url');
async function run(){
 const browser=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
 try{
  const page=await browser.newPage({viewport:{width:1280,height:940}});
  page.setDefaultTimeout(4000);
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route(/^https?:/,r=>r.abort());
  await page.goto(pathToFileURL('index.html').href);
  assert.equal(await page.locator('article').count(),JSON.parse(fs.readFileSync('index.html','utf8').match(/const catalogo=([\s\S]+?);\n/)[1]).length);
  await page.fill('#buscar','neoretail');
  await page.click('article a');
  assert.match(await page.innerText('#kpi'),/84[. ]?000/);
  assert.match(await page.innerText('#accion'),/Sur/);
  assert.equal(await page.locator('tbody tr:first-child td:last-child').innerText(),'-1.500 €');
  if(process.env.CAPTURA)await page.screenshot({path:'assets/neoretail.png'});
  await page.click('#editar');
  const head=(await page.inputValue('#datos')).split('\n')[0];
  await page.fill('#datos',head+'\nLocal;12,50;0;0;0;0;5;15');
  await page.click('#calcular');
  assert.match(await page.innerText('tbody'),/—/);
  await page.click('#editar');
  await page.fill('#datos',head+'\nLocal;12;20;0;1;0;5;0');
  await page.click('#calcular');
  assert.match(await page.innerText('#error'),/Fila 2/);
  await page.goto(pathToFileURL('herramientas/tesoreria-13-semanas/index.html').href);
  let aceptar=false;
  let mensaje;
  page.on('dialog',d=>{
    mensaje=d.message();
    return aceptar?d.accept():d.dismiss();
  });
  await page.fill('#saldo','123,45');
  await page.click('#vaciar');
  assert.equal(await page.inputValue('#saldo'),'123,45');
  aceptar=true;
  const download=async selector=>{
    const [file]=await Promise.all([page.waitForEvent('download'),page.click(selector)]);
    return fs.readFileSync(await file.path());
  };
  const copia=await download('#backup');
  assert.match((await download('#csv')).toString(),/Saldo final;5623,45/);
  await page.click('#vaciar');
  const borrar=page.locator('[data-del="0"]');
  aceptar=false;
  await borrar.click();
  assert.match(mensaje,/^¿Borrar esta fila\?/);
  assert.equal(await page.locator('[data-del]').count(),3);
  aceptar=true;
  await page.reload();
  await page.click('#undo');
  assert.equal(await page.inputValue('#saldo'),'123,45');
  await page.click('#ej');
  const importar=buffer=>page.setInputFiles('#file',{name:'prevision.json',mimeType:'application/json',buffer});
  await importar(Buffer.from('{}'));
  assert.equal(await page.inputValue('#saldo'),'28000');
  await importar(copia);
  await page.waitForFunction(()=>document.querySelector('#saldo').value==='123,45');
  await page.click('#vaciar');
  await page.fill('#saldo','100');
  for(const [j,valor] of [[0,'1500,50'],[1,'20,25']]){
    const campo=page.locator('[data-j="'+j+'"][data-i="0"]');
    await campo.fill(valor);
    await campo.press('Tab');
  }
  const filas=(await download('#csv')).toString().trim().split(/\r?\n/).slice(1)
    .map(linea=>linea.split(';').slice(1));
  assert.deepEqual(filas.map(f=>f[0]),['1500,50','20,25','0,00','1580,25']);
  for(const fila of filas){
    assert.equal(fila.length,13);
    for(const importe of fila)assert.match(importe,/^-?\d+,\d{2}$/);
  }
  await borrar.click();
  assert.equal(await page.locator('[data-del]').count(),2);
  await page.click('#undo');
  assert.equal(await page.inputValue('[data-j="0"][data-i="0"]'),'1500,50');
  const enterprise=fs.readFileSync('proyectos/neoenterprise/chat.html','utf8');
  await page.setContent(enterprise.slice(enterprise.indexOf('<dialog id="escenarios"')));
  assert.match(await page.textContent('#resultados'),/Base · 100 uds. · resultado 600/);
  await page.locator('#escenarios input').first().evaluate(x=>{x.value=200;x.dispatchEvent(new Event('input',{bubbles:true}))});
  assert.match(await page.textContent('#resultados'),/Base · 200 uds. · resultado 2[.]?400/);
  const app=fs.readFileSync('proyectos/neochat/static/app.js','utf8');
  new Function(app);
  const source=app.slice(app.indexOf('function costHistory'),app.indexOf('function openCap'));
  await page.setContent('<script>const money=String;function el(t,p){return Object.assign(document.createElement(t),p)}'+source+'document.body?.append(costHistory([]))</script><body></body>');
  const summary=await page.evaluate(()=>costHistory([{role:'user'},{model:'A',cost:2},{model:'A',cost:3},{mode:'doble',cost:4}]).textContent);
  assert.match(summary,/A · 5/);
  assert.match(summary,/Doble .conjunto. · 4/);
  assert.deepEqual(errors,[]);
  console.log('OK navegador');
 }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
