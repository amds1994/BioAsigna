// Prueba con Playwright y Chrome instalado. Solo se sirve docs/ en loopback.
const {chromium} = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const {execFileSync} = require('node:child_process');
const assert = require('node:assert/strict');
const root = path.resolve('docs');
const out = process.argv[2];
const server = http.createServer((req, res) => {
  const ruta = new URL(req.url, 'http://localhost').pathname;
  const file = path.resolve(root, '.' + (ruta === '/' ? '/index.html' : ruta));
  if (!file.startsWith(root + path.sep) || !fs.existsSync(file)) {
    res.writeHead(404); res.end(); return;
  }
  const tipos = {'.html':'text/html', '.js':'text/javascript', '.json':'application/json', '.css':'text/css'};
  res.setHeader('Content-Type', (tipos[path.extname(file)] || 'text/plain') + '; charset=utf-8');
  fs.createReadStream(file).pipe(res);
});

function cpython(entrada) {
  return JSON.parse(execFileSync('python', ['-X', 'utf8', '-c',
    'import sys; from core.api import ejecutar; print(ejecutar(sys.stdin.read()))'],
    {input:JSON.stringify(entrada), encoding:'utf8'}));
}

const sinTiempo = obj => JSON.parse(JSON.stringify(obj, (k,v) => k === 'tiempo_s' ? undefined : v));

async function probar(browser) {
  const page = await browser.newPage({viewport:{width:1280, height:940}, deviceScaleFactor:1.25});
  page.setDefaultTimeout(95000);
  const errores = [], capturas = [];
  page.on('pageerror', err => errores.push(err.message));
  page.on('console', msg => {if (msg.type() === 'error') errores.push(msg.text());});
  page.on('requestfailed', r => console.log('HTTP', r.url(), r.failure().errorText));
  const el = id => page.locator('#' + id);
  const texto = id => el(id).innerText();
  const elegir = (id, v) => el(id).selectOption(v);
  const listo = async () => {
    await page.waitForFunction(() => /listo|No se pudo/.test(document.querySelector('#estadoMotor').textContent));
    const motor = await texto('estadoMotor');
    console.log(motor);
    assert.match(motor, /listo/);
  };
  async function capturar(nombre, id, evidencia) {
    if (!out) return;
    const archivo = nombre + '.png';
    const target = id ? el(id) : page;
    await target.screenshot({path:path.join(out, archivo), animations:'disabled'});
    const datos = await page.evaluate(() => ({
      escenario: estado.esc.id, modo: $('modo').value, parametros:leerParametros(),
      presupuesto:Number($('presupuesto').value), cambios:estado.cambios,
      estado:estado.resultado?.ag.estado, acierto:estado.resultado?.ag.acierto
    }));
    capturas.push({archivo, fecha:new Date().toISOString(), origen:'HTTP local · Chrome · Pyodide', evidencia, ...datos});
  }
  const ejecutar = async (id='btnEjecutar') => {
    await el(id).click();
    await page.waitForFunction(() => !estado.ocupado && (!$('resultados').hidden || !$('errores').hidden));
    assert.ok(await el('errores').isHidden(), await el('errores').textContent());
    const actual = await page.evaluate(() => estado.resultado);
    console.log(id, actual.ag.estado, actual.ag.J, actual.ag.evaluaciones, actual.ag.acierto);
    return actual;
  };
  const comparar = async resultado => {
    const entrada = await page.evaluate(() => ({instancia:estado.actual, modo:$('modo').value,
      parametros:leerParametros(), presupuesto:Number($('presupuesto').value)}));
    assert.deepEqual(sinTiempo(resultado), sinTiempo(cpython(entrada)));
    console.log('CPython = Pyodide salvo tiempos', entrada.modo);
  };
  await page.goto('http://127.0.0.1:' + server.address().port + '/');
  await listo();
  await capturar('02_interfaz', null, 'Selector al iniciar');
  await elegir('escenario','heterogeneidad_30x6');
  await el('p_semilla').fill('1');
  await el('datos').locator('summary').click();
  await capturar('03_escenario','datos','Capacidades y solicitudes antes de ejecutar');
  await el('datos').locator('summary').click();
  await comparar(await ejecutar());
  await capturar('04_original','resultados','AG original acotado');
  await elegir('modo','cognitivo');
  const cognitivo = await ejecutar();
  await comparar(cognitivo);
  const competencias = await page.locator('#traza tr').filter({hasText:'Competencias'}).locator('td').nth(1).innerText();
  assert.equal(competencias, 'T1 (2 personas activas) · T2 (3 personas activas) · T3 (2 personas activas) · T4 (2 personas activas) · T5 (3 personas activas)');
  console.log('Competencias visibles', competencias);
  await capturar('05_cognitivo','resultados','Cognitivo con historial vacío');
  assert.equal(cognitivo.ag.intentos.length, 2);
  await capturar('06_metacognicion','seguimiento','Ajuste real y resultado de los dos intentos');
  const pm = cognitivo.ag.intentos[cognitivo.ag.ganador].parametros.p_mutacion;
  await page.reload();
  await listo();
  await elegir('escenario','heterogeneidad_30x6');
  await elegir('modo','cognitivo');
  await el('p_mutacion').fill('0.17');
  const repeticion = await ejecutar();
  assert.ok(repeticion.ag.acierto);
  assert.equal(repeticion.ag.intentos[0].parametros.p_mutacion, pm);
  assert.notEqual(pm, .17);
  await capturar('07_memoria','resultados','Tras recargar, la tasa recuperada sustituye 0,17');
  await elegir('escenario','cambio_entorno');
  await el('btnRestablecer').click();
  await ejecutar();
  const cambio = await ejecutar('btnCambiosEscenario');
  assert.ok(cambio.ag.eventos.some(e => e.tipo === 'ausencia'));
  console.log(await texto('textoReasignadas'));
  await capturar('08_adaptacion','resultados','Reasignaciones tras los cambios del escenario');
  await elegir('escenario','saturacion');
  assert.equal((await ejecutar()).ag.estado,'infactible_demostrada');
  await capturar('09_infactibilidad','resultados','Diagnóstico previo a la búsqueda');
  await el('limpiar').click();
  assert.equal(await page.evaluate(() => localStorage.getItem(CLAVE)), null);
  await elegir('escenario','carga_moderada_20x5');
  await elegir('modo','comparar');
  await comparar(await ejecutar());
  await capturar('10_comparacion','resultados','Cinco métodos en la misma entrada');
  await elegir('modo','historico');
  const legado = await ejecutar();
  assert.equal(legado.ag.evaluaciones, 4855);
  assert.equal(legado.ag.J, 0.323825);
  await elegir('modo','comparar');
  await el('p_torneo').fill('90');
  await el('btnEjecutar').click();
  await el('errores').waitFor({state:'visible'});
  assert.match(await texto('errores'), /torneo/);
  await el('btnRestablecer').click();
  await page.evaluate(() => localStorage.setItem(CLAVE, '{'));
  assert.equal((await ejecutar()).ag.estado_memoria,'inválida');
  await page.evaluate(() => {Storage.prototype.setItem = () => {throw new DOMException('QuotaExceededError');};});
  await ejecutar();
  assert.match(await texto('avisoMemoria'), /sin espacio/);
  await page.evaluate(() => {Storage.prototype.getItem = () => {throw new Error('denegado');};});
  assert.equal((await ejecutar()).ag.acierto, false);
  await page.setViewportSize({width:390,height:844});
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  assert.deepEqual(errores, []);
  console.log('Chrome',browser.version(),' · consola limpia, validación, persistencia, borrado, cuota y vista móvil OK');
  if (out) fs.writeFileSync(path.join(out, 'capturas.json'), JSON.stringify(capturas,null,2), {flag:'wx'});
}

server.listen(0,'127.0.0.1', async () => {
  let browser;
  try {
    if (out) fs.mkdirSync(out);
    browser = await chromium.launch({channel:'chrome', headless:true});
    await probar(browser);
  } catch (err) {
    console.error(err);
    process.exitCode = 1;
  } finally {
    if (browser) await browser.close();
    server.close();
  }
});
