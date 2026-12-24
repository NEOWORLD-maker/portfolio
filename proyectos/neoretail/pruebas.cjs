// Ejecutar desde la raíz con node proyectos/neoretail/pruebas.cjs. Necesita Playwright y Node 20.15 o posterior.
// Los libros se crean en memoria con datos ficticios. No se guarda ningún XLSX.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const zlib=require('node:zlib');
const {pathToFileURL}=require('node:url');

const CABECERA=['Tienda','Ventas','Tickets','Unidades','Visitas','Horas','Coste','Objetivo','Mes'];
const escapar=x=>String(x).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');

function zip(partes,{alterar=()=>{}}={}){
  const locales=[],indice=[];
  let pos=0;
  for(const [nombre,contenido] of partes){
    const crudo=Buffer.from(contenido),datos=zlib.deflateRawSync(crudo),n=Buffer.from(nombre);
    const local=Buffer.alloc(30),central=Buffer.alloc(46);
    local.writeUInt32LE(0x04034b50);local.writeUInt16LE(8,8);local.writeUInt16LE(n.length,26);
    central.writeUInt32LE(0x02014b50);central.writeUInt16LE(8,10);
    central.writeUInt32LE(zlib.crc32(crudo),16);central.writeUInt32LE(datos.length,20);
    central.writeUInt32LE(crudo.length,24);central.writeUInt16LE(n.length,28);central.writeUInt32LE(pos,42);
    alterar(central,nombre);
    locales.push(local,n,datos);indice.push(central,n);
    pos+=30+n.length+datos.length;
  }
  const cd=Buffer.concat(indice),fin=Buffer.alloc(22);
  fin.writeUInt32LE(0x06054b50);fin.writeUInt16LE(partes.length,8);fin.writeUInt16LE(partes.length,10);
  fin.writeUInt32LE(cd.length,12);fin.writeUInt32LE(pos,16);
  return Buffer.concat([...locales,cd,fin]);
}
const letra=j=>String.fromCharCode(65+j);
const hojaXML=(filas,antes='')=>antes+'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+
  filas.map((fila,i)=>`<row r="${i+1}">`+fila.map((x,j)=>{
    const r=letra(j)+(i+1);
    if(x===null)return '';
    if(typeof x==='object')return `<c r="${r}" ${x.atributos||''}>${x.xml}</c>`;
    return typeof x==='number'?`<c r="${r}"><v>${x}</v></c>`:`<c r="${r}" t="inlineStr"><is><t>${escapar(x)}</t></is></c>`;
  }).join('')+'</row>').join('')+'</sheetData></worksheet>';
// hojas: [nombre, xml, atributos]
function libro(hojas,{extra=[],propiedades='',...opciones}={}){
  const rel=(id,tipo,ruta)=>`<Relationship Id="${id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/${tipo}" Target="${ruta}"/>`;
  const rels=x=>'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+x+'</Relationships>';
  return zip([
    ['_rels/.rels',rels(rel('r1','officeDocument','xl/workbook.xml'))],
    ['xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'+propiedades+'<sheets>'+
      hojas.map(([n,,a=''],i)=>`<sheet name="${escapar(n)}" sheetId="${i+1}" r:id="h${i}" ${a}/>`).join('')+'</sheets></workbook>'],
    ['xl/_rels/workbook.xml.rels',rels(hojas.map((_,i)=>rel('h'+i,'worksheet','worksheets/h'+i+'.xml')).join('')+rel('t','sharedStrings','/xl/sharedStrings.xml'))],
    ...hojas.map(([,xml],i)=>['xl/worksheets/h'+i+'.xml',xml]),
    ...extra
  ],opciones);
}
const fila=(nombre,mes,cambios={})=>CABECERA.map(c=>({Tienda:nombre,Ventas:1000,Tickets:50,Unidades:80,Visitas:200,Horas:40,Coste:600,Objetivo:1200,Mes:mes,...cambios})[c]);
const simple=(...filas)=>libro([['Datos',hojaXML([CABECERA,...filas])]]);

async function run(){
  const browser=await chromium.launch(process.env.CHROME_BIN?{executablePath:process.env.CHROME_BIN}:{});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:940}});
    page.setDefaultTimeout(8000);
    const errores=[],red=[];
    page.on('pageerror',e=>errores.push(e.message));
    page.on('request',r=>{if(!/^(file|blob|data):/.test(r.url()))red.push(r.url())});
    page.on('dialog',d=>{errores.push('diálogo');return d.dismiss()});
    await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
    const texto=s=>page.innerText(s);
    const abrir=async(buffer,name='datos.xlsx')=>{
      await page.setInputFiles('#archivo',{name,mimeType:'application/octet-stream',buffer});
      await page.waitForFunction(()=>!document.querySelector('#aviso').textContent.startsWith('Leyendo'));
    };
    const rechaza=async(buffer,motivo,name)=>{
      const antes=await page.inputValue('#datos');
      await abrir(buffer,name);
      assert.match(await texto('#error'),motivo);
      assert.equal(await page.inputValue('#datos'),antes,'un archivo rechazado no debe tocar los datos');
      assert.ok(await page.isVisible('main'));
    };
    const pegar=async t=>{
      await page.evaluate(()=>{document.querySelector('#panel').open=true});
      await page.fill('#datos',t);await page.click('#calcular');
    };

    // Ejemplo, meses y gráficos
    assert.match(await texto('#estado'),/Ejemplo ficticio · 3 tiendas · 6 meses/);
    assert.equal(await page.locator('#mes option').count(),7);
    assert.match(await texto('#kpi'),/84\.000 €[\s\S]*-1,2 % frente a may 2026/);
    assert.match(await texto('#accion'),/Sur · faltan 5\.500 €\. Frente a may 2026: visitas -0,3 %, conversión -0,3 puntos y ticket medio -1 %/);
    assert.equal(await page.locator('.grafico svg').count(),4);
    assert.equal(await page.locator('.grafico .serie').count(),6);
    const sinEscalar=()=>page.evaluate(()=>[...document.querySelectorAll('.grafico svg')].every(x=>x.viewBox.baseVal.width===x.clientWidth));
    assert.ok(await sinEscalar(),'los gráficos deben dibujarse a su tamaño real');
    await page.selectOption('#mes','todo');
    assert.match(await texto('#kpi'),/499\.100 €/);
    assert.doesNotMatch(await texto('#kpi'),/frente a/);
    await page.selectOption('#mes',{label:'ene 2026'});
    assert.match(await texto('#kpi'),/83\.300 €/);
    await page.selectOption('#tienda','Sur');
    assert.match(await page.textContent('#tablaMeses'),/jun 202619\.500 €/);
    const primero=page.locator('.grafico svg').first();
    await primero.focus();await page.keyboard.press('ArrowLeft');
    assert.match(await page.locator('.nota').first().innerText(),/20\.300 €\s*may 2026\s*Objetivo 25\.000 €/);

    // La nota sigue al cursor sin salirse de la tarjeta
    const lados=[];
    for(const tecla of ['ArrowLeft','ArrowLeft','ArrowRight','ArrowRight','ArrowRight','ArrowRight']){
      await page.keyboard.press(tecla);
      lados.push(await page.evaluate(()=>{
        const n=document.querySelector('.nota'),c=n.parentElement;
        return n.offsetLeft>=0&&n.offsetLeft+n.offsetWidth<=c.clientWidth?n.offsetLeft:-1;
      }));
    }
    assert.ok(!lados.includes(-1)&&new Set(lados).size>=3,lados.join());

    // Formatos de mes
    const meses=await page.evaluate(()=>['2026-01','2026-01-15','2026-01-15T00:00:00','202601','01/2026','15/01/2026','ene-26','Enero de 2026','jan 2026','01-2026',
      '01/15/2026','2026-13','2026','1926-01','foo-26','__proto__'].map(leerMes));
    assert.deepEqual(meses,[...Array(10).fill(2026*12),...Array(6).fill(null)]);

    // XLSX correcto: título encima, columnas desordenadas y sobrantes, fechas y otra hoja delante
    const orden=['Mes','Notas','Tienda','Objetivo','Coste','Horas','Visitas','Unidades','Tickets','Ventas'];
    const libre=(mes,nombre,ventas)=>[mes,'x',nombre,1200.5,600,40,200,80,50,ventas];
    await abrir(libro([
      ['Oculta',hojaXML([CABECERA,fila('No',46023)]),'state="hidden"'],
      ['Portada',hojaXML([['Informe']])],
      ['Ventas <b>',hojaXML([['Informe anual'],[],orden,libre(46023,'Lago; Sur',1000.1),libre(46054,'Lago; Sur',1100.299999999)])]]));
    assert.equal(await texto('#error'),'');
    assert.match(await texto('#aviso'),/«Ventas <b>», la primera/);
    assert.equal(await page.inputValue('#datos'),CABECERA.join(';')+
      '\nLago, Sur;1000,10;50;80;200;40;600;1200,50;2026-01-01\nLago, Sur;1100,30;50;80;200;40;600;1200,50;2026-02-01');
    assert.match(await texto('#estado'),/Datos importados · 1 tienda · 2 meses/);

    // Textos compartidos con guía fonética, fórmulas calculadas y calendario de 1904
    await abrir(libro([['A',hojaXML([CABECERA,fila({atributos:'t="s"',xml:'<v>0</v>'},46023-1462,{Ventas:{xml:'<f>500*2</f><v>1000</v>'}})])]],{
      propiedades:'<workbookPr date1904="1"/>',
      extra:[['xl/sharedStrings.xml','<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><si><r><t>Ma</t></r><r><t>r</t></r><rPh><t>NO</t></rPh></si></sst>']]}));
    assert.match(await page.inputValue('#datos'),/\nMar;1000;.*;2026-01-01$/);

    // Los nombres son texto, nunca HTML
    const ataque='<img src=x onerror=alert(1)>';
    await abrir(simple(fila(ataque,'2026-01'),fila(ataque,'2026-02'),fila('__proto__','2026-01'),fila('__proto__','2026-02')));
    assert.equal(await page.locator('main img').count(),0);
    assert.match(await texto('tbody'),/<img src=x[\s\S]*__proto__/);
    assert.equal(await page.locator('#tienda option').count(),3);

    // Mes sin datos: hueco, no cero
    await pegar(CABECERA.join(';')+'\nA;10;1;1;2;1;5;10;2026-01\nA;10;1;1;2;1;5;10;2026-03');
    assert.match(await page.textContent('#tablaMeses'),/feb 2026—————/);
    assert.equal(await page.locator('.grafico .serie').count(),2);
    // Sin columna Mes sigue funcionando
    await pegar(CABECERA.slice(0,8).join(';')+'\nA;10;1;1;2;1;5;10');
    assert.ok(!await page.isVisible('#evolucion')&&!await page.isVisible('#filtro'));

    // Datos dudosos que se rechazan con un motivo
    for(const [lineas,motivo] of [
      ['A;10;1;1;2;1;5;10;2026-01\na;10;1;1;2;1;5;10;01/2026',/Fila 3: la tienda está repetida en el mismo mes/],
      ['A;10;1;1;2;1;5;10;2026-01\nB;10;1;1;2;1;5;10;',/Hay filas sin mes/],
      ['Total;10;1;1;2;1;5;10;2026-01',/fila de totales/],
      ['A;-10;1;1;2;1;5;10;2026-01',/revisa Ventas/],
      ['A;1.500;1;1;2;1;5;10;2026-01',/revisa Ventas/],
      ['A;10;3;1;2;1;5;10;2026-01',/más tickets que visitas/],
      ['A;10;1;1;2;1;5;10;2020-01\nA;10;1;1;2;1;5;10;2026-01',/más de 60 meses/],
      ['A;10;1;1;2;1;5;10;2026-01;9',/más celdas/]]){
      await pegar(CABECERA.join(';')+'\n'+lineas);
      assert.match(await texto('#error'),motivo);
      assert.ok(!await page.isVisible('main'));
    }
    await page.click('#demo');

    // Archivos dañados o maliciosos
    const bueno=simple(fila('A',46023));
    const hoja=(xml,o)=>libro([['A',xml]],o);
    const normal=hojaXML([CABECERA,fila('A',46023)]);
    await rechaza(hoja(hojaXML([CABECERA,fila('&x;',46023)],'<!DOCTYPE a [<!ENTITY x "y">]>')),/definiciones que no se admiten/);
    await rechaza(hoja(normal+' '.repeat(30e6)),/ocupa demasiado/);
    await rechaza(hoja(normal+' '.repeat(30e6),{alterar:c=>c.writeUInt32LE(10,24)}),/ocupa demasiado/);
    await rechaza(hoja(normal,{alterar:(c,n)=>{if(n.includes('h0'))c.writeUInt32LE(1,16)}}),/dañado/);
    await rechaza(hoja(normal,{alterar:c=>c.writeUInt16LE(1,8)}),/no se admite/);
    await rechaza(hoja(normal,{alterar:c=>c.writeUInt32LE(0xfffffff0,42)}),/dañado/);
    await rechaza(hoja(normal,{alterar:c=>c.writeUInt32LE(0xfffffff0,20)}),/dañado/);
    await rechaza(hoja(normal,{extra:[['xl/workbook.xml','<a/>']]}),/partes repetidas/);
    await rechaza(hoja('<worksheet><roto>'),/dañado/);
    await rechaza(bueno.subarray(0,bueno.length-40),/válido|dañado/);
    await rechaza(Buffer.from('PK'),/dañado|válido/);
    await rechaza(zip([['a.txt','hola']]),/no es un libro de Excel/);
    await rechaza(Buffer.from([0xD0,0xCF,0x11,0xE0]),/\.xls/,'viejo.xls');
    await rechaza(Buffer.alloc(5e6+1,65),/5 MB/,'grande.csv');
    await rechaza(simple(fila('A',46023,{Coste:{xml:'<f>A1</f>'}})),/Fila 2 de Excel, columna Coste: .*sin calcular/);
    await rechaza(simple(fila('A',46023,{Ventas:{atributos:'t="e"',xml:'<v>#DIV/0!</v>'}})),/error de Excel/);
    await rechaza(libro([['A',hojaXML([['Tienda','Ventas']])]]),/Ninguna hoja visible/);
    await rechaza(simple(...Array.from({length:5100},(_,i)=>fila('T'+i,46023))),/demasiadas filas/);

    // CSV de Excel en Windows
    await abrir(Buffer.from(CABECERA.join(';')+'\r\nLogroño;10;1;1;2;1;5;10;ene-26\r\n','latin1'),'datos.csv');
    assert.match(await texto('tbody'),/Logroño/);
    // El mismo archivo se puede volver a abrir
    await abrir(bueno);await abrir(bueno);
    assert.match(await texto('#estado'),/1 tienda · 1 mes$/);

    // Móvil: la página no se desborda
    await page.click('#editar');await page.click('#demo');
    await page.setViewportSize({width:360,height:740});
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await page.waitForTimeout(100);
    assert.ok(await sinEscalar());
    assert.deepEqual(errores,[]);
    assert.deepEqual(red,[]);
    console.log('OK NeoRetail');
    if(process.env.CAPTURA){
      await page.setViewportSize({width:1280,height:1420});
      await page.reload();
      await page.screenshot({path:path.join(__dirname,'captura.png')});
    }
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
