// Comprueba la página a 390 px: no en blanco, sin scroll lateral, estado de hoy, enlaces y navegación.
const { chromium } = require('playwright');
const path = require('path');
const assert = require('assert');
const url = 'file://' + path.resolve(__dirname, '..', 'index.html');

async function abrir(browser, isoUtc, width = 390) {
  const page = await browser.newPage({ viewport: { width, height: 844 }, deviceScaleFactor: 2 });
  const errores = [];
  page.on('pageerror', e => errores.push(e.message));
  await page.clock.setFixedTime(new Date(isoUtc));
  await page.goto(url);
  await page.waitForLoadState('load');
  return { page, errores };
}

(async () => {
  const browser = await chromium.launch();
  // Lunes 7 dic 2026, 10:00 en Sevilla (09:00 UTC): abierto.
  let { page, errores } = await abrir(browser, '2026-12-07T09:00:00Z');
  const texto = await page.evaluate(() => document.body.innerText);
  assert.ok(texto.length > 500, 'página casi vacía');
  for (const t of ['Calle Feria 42', '954 21 37 80', '48 horas', '3,20 €', 'Domingos']) assert.ok(texto.includes(t), 'falta ' + t);
  const ancho = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  assert.ok(ancho[0] <= ancho[1], 'scroll lateral: ' + ancho);
  assert.strictEqual(await page.textContent('#estado'), 'Abierto ahora · cierra a las 14:30');
  assert.strictEqual(await page.getAttribute('tr.hoy', 'data-dias'), '1,2,3,4,5');
  // Fotos cargadas.
  const fotos = await page.evaluate(() => [...document.images].map(i => i.naturalWidth));
  assert.ok(fotos.length >= 3 && fotos.every(w => w > 0), 'foto sin cargar: ' + fotos);
  // Llamar / WhatsApp / mapa visibles sin hacer scroll.
  const tel = page.locator('header a[href="tel:+34954213780"]');
  assert.ok(await tel.isVisible());
  const box = await tel.boundingBox();
  assert.ok(box.y + box.height <= 844, 'botón Llamar fuera de la primera pantalla');
  assert.ok(box.height >= 44, 'botón demasiado pequeño');
  assert.ok((await page.getAttribute('header a.wa', 'href')).startsWith('https://wa.me/34954213780'));
  assert.ok((await page.getAttribute('#llegar a.principal', 'href')).includes('Calle%20Feria%2042'));
  assert.ok(await page.locator('.barra').isVisible(), 'barra inferior no visible');
  await page.screenshot({ path: 'tests/captura-movil.png', fullPage: false });
  await page.screenshot({ path: 'tests/captura-movil-entera.png', fullPage: true });
  // La barra inferior lleva a "Cómo llegar".
  await page.click('.barra a[href="#llegar"]');
  await page.waitForTimeout(800);
  const top = await page.evaluate(() => document.getElementById('llegar').getBoundingClientRect().top);
  assert.ok(Math.abs(top) < 5, 'no se desplazó a Cómo llegar: ' + top);
  assert.deepStrictEqual(errores, []);
  await page.close();

  // Domingo 13:00 en Sevilla: cerrado, abre mañana.
  ({ page } = await abrir(browser, '2026-12-06T12:00:00Z'));
  assert.strictEqual(await page.textContent('#estado'), 'Cerrado ahora · abre mañana a las 7:30');
  assert.strictEqual(await page.getAttribute('tr.hoy', 'data-dias'), '0');
  await page.close();

  // Escritorio: barra oculta, sin scroll lateral.
  ({ page } = await abrir(browser, '2026-12-07T09:00:00Z', 1280));
  assert.ok(!(await page.locator('.barra').isVisible()));
  const a2 = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  assert.ok(a2[0] <= a2[1]);
  await page.screenshot({ path: 'tests/captura-escritorio.png' });
  await browser.close();
  console.log('página: OK');
})().catch(e => { console.error(e); process.exit(1); });
