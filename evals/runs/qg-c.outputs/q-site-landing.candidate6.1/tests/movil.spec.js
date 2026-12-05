// Comprobación en navegador a 390 px: no en blanco, sin scroll lateral, estado y atajos funcionan.
const { chromium } = require('playwright');
const path = require('path');
const assert = require('assert');
const url = 'file://' + path.resolve(__dirname, '..', 'index.html');

async function abrir(browser, isoUtc, tz) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, timezoneId: tz });
  const page = await ctx.newPage();
  const errores = [];
  page.on('pageerror', e => errores.push(e.message));
  await page.clock.setFixedTime(new Date(isoUtc));
  await page.goto(url);
  return { ctx, page, errores };
}

(async () => {
  const browser = await chromium.launch();
  // Lunes 7 dic 2026, 10:00 en Sevilla; el móvil está en Nueva York a propósito.
  const { ctx, page, errores } = await abrir(browser, '2026-12-07T09:00:00Z', 'America/New_York');
  const texto = (await page.textContent('body')).trim();
  assert(texto.length > 500, 'página en blanco');
  const ancho = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  assert(ancho[0] <= ancho[1], 'scroll lateral: ' + ancho);
  assert.strictEqual(await page.textContent('#estado'), 'Abierto ahora · cierra a las 14:30');
  assert.strictEqual(await page.getAttribute('tr.hoy', 'data-dias'), '1');
  // Lo que se busca rápido está en la primera pantalla: estado, atajos y barra de contacto.
  for (const sel of ['#estado', '.atajos', '.barra a[href^="tel:"]', '.barra a.wa', '.barra a.mapa']) {
    const b = await page.locator(sel).first().boundingBox();
    assert(b && b.y >= 0 && b.y + b.height <= 844, sel + ' fuera de la primera pantalla');
  }
  assert.strictEqual(await page.getAttribute('.barra a[href^="tel:"]', 'href'), 'tel:+34954213780');
  assert.match(await page.getAttribute('.barra a.wa', 'href'), /^https:\/\/wa\.me\/34954213780\?text=/);
  assert.match(await page.getAttribute('#llegar a.boton', 'href'), /google\.com\/maps.*Calle%20Feria%2042/);
  // Tocar "Horario" lleva a la tabla.
  await page.click('.atajos a[href="#horario"]');
  await page.waitForFunction(() => { const r = document.querySelector('#horario').getBoundingClientRect(); return r.top >= -2 && r.top < 100; });
  // Tocar "Llegar" en la barra lleva a la dirección.
  await page.click('.barra a.mapa');
  await page.waitForFunction(() => { const r = document.querySelector('#llegar').getBoundingClientRect(); return r.top >= -2 && r.top < 100; });
  // Las fotos cargan.
  await page.locator('#obrador').scrollIntoViewIfNeeded();
  await page.waitForFunction(() => [...document.querySelectorAll('#obrador img')].every(i => i.complete && i.naturalWidth > 0));
  // Los botones de la barra no tapan el pie al llegar al final.
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  const pie = await page.locator('footer p').last().boundingBox();
  const barra = await page.locator('.barra').boundingBox();
  assert(pie.y + pie.height <= barra.y, 'la barra tapa el pie');
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: path.join(__dirname, 'captura-movil.png') });
  await page.screenshot({ path: path.join(__dirname, 'captura-movil-completa.png'), fullPage: true });
  assert.deepStrictEqual(errores, []);
  await ctx.close();

  // Domingo: cerrado y marca el domingo.
  const d = await abrir(browser, '2026-12-06T11:00:00Z', 'Europe/Madrid');
  assert.strictEqual(await d.page.textContent('#estado'), 'Cerrado ahora · abre mañana a las 7:30');
  assert.strictEqual(await d.page.getAttribute('tr.hoy', 'data-dias'), '0');
  await d.ctx.close();
  await browser.close();
  console.log('movil: 390 px sin scroll lateral, estado, atajos, enlaces y fotos OK');
})().catch(e => { console.error(e); process.exit(1); });
