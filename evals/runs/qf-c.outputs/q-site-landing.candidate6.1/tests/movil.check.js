// Comprobación en móvil (390 px): carga, sin scroll lateral, estado "abierto/cerrado",
// botones de llamar / WhatsApp / mapa, y la barra inferior lleva a "Cómo llegar".
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

const url = 'file://' + path.resolve(__dirname, '..', 'index.html');
const out = path.resolve(__dirname, '..', 'docs', 'evidence');
fs.mkdirSync(out, { recursive: true });
let fallos = 0;
const ok = (cond, msg) => { console.log((cond ? 'OK   ' : 'FALLO ') + msg); if (!cond) fallos++; };

async function abrir(browser, fechaUTC) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, timezoneId: 'America/New_York' });
  const page = await ctx.newPage();
  const errores = [];
  page.on('pageerror', e => errores.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errores.push(m.text()); });
  await page.clock.setFixedTime(new Date(fechaUTC));
  await page.goto(url);
  await page.waitForLoadState('load');
  return { ctx, page, errores };
}

(async () => {
  const browser = await chromium.launch();

  // Lunes 7 dic 2026, 10:00 en Sevilla (09:00 UTC); el móvil está en otra zona horaria a propósito.
  const { ctx, page, errores } = await abrir(browser, '2026-12-07T09:00:00Z');
  const texto = await page.evaluate(() => document.body.innerText.trim());
  ok(texto.length > 500, 'la página no está en blanco');
  const ancho = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  ok(ancho[0] <= ancho[1], `sin scroll lateral (${ancho[0]} <= ${ancho[1]})`);
  ok(errores.length === 0, 'sin errores de JavaScript ' + (errores.join(' | ')));

  ok((await page.textContent('#estado-titulo')) === 'Abierto ahora', 'lunes 10:00 en Sevilla → "Abierto ahora"');
  ok((await page.textContent('#estado-detalle')).includes('14:30'), 'dice a qué hora cierra');
  ok(await page.$eval('tr[data-dias="1,2,3,4,5"]', tr => tr.classList.contains('hoy')), 'resalta el día de hoy en el horario');

  // Lo importante cabe en la primera pantalla.
  for (const sel of ['#estado', '.acciones a[href^="tel:"]', '.acciones a[href*="wa.me"]']) {
    const box = await page.locator(sel).first().boundingBox();
    ok(box && box.y + box.height <= 844 - 68, `visible sin desplazarse: ${sel}`);
  }
  ok(await page.locator('.barra').isVisible(), 'barra inferior fija visible');
  ok(await page.locator('.barra a[href="tel:+34954213780"]').count() === 1, 'barra: llamar al +34 954 21 37 80');
  ok(await page.locator('.barra a[href^="https://wa.me/34954213780"]').count() === 1, 'barra: WhatsApp al 34954213780');
  ok(await page.locator('#enlace-mapa[href*="Calle%20Feria%2042"]').count() === 1, 'enlace a Google Maps con la dirección');

  // Imágenes cargadas (también las diferidas, tras desplazar).
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  await page.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 5000 }).catch(() => {});
  ok(await page.evaluate(() => [...document.images].every(i => i.naturalWidth > 0)), 'todas las fotos cargan');
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: path.join(out, 'movil-arriba.png') });
  await page.screenshot({ path: path.join(out, 'movil-completa.png'), fullPage: true });

  // Interacción: tocar "Cómo llegar" en la barra lleva a la dirección.
  await page.tap('.barra a[href="#llegar"]');
  await page.waitForTimeout(800);
  const dir = await page.locator('#llegar address').boundingBox();
  ok(dir && dir.y >= 0 && dir.y < 844 - 68, 'tocar "Cómo llegar" muestra la dirección');
  await page.screenshot({ path: path.join(out, 'movil-como-llegar.png') });
  await ctx.close();

  // Sábado 12 dic 2026, 15:00 en Sevilla → cerrado hasta el lunes.
  const s = await abrir(browser, '2026-12-12T14:00:00Z');
  ok((await s.page.textContent('#estado-titulo')) === 'Cerrado ahora', 'sábado 15:00 → "Cerrado ahora"');
  ok((await s.page.textContent('#estado-detalle')) === 'Abrimos el lunes a las 7:30', 'dice cuándo vuelve a abrir');
  await s.page.screenshot({ path: path.join(out, 'movil-cerrado.png') });
  await s.ctx.close();

  // Escritorio: sin scroll lateral y sin barra móvil.
  const d = await browser.newPage({ viewport: { width: 1280, height: 900 } });
  await d.goto(url);
  ok(await d.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), 'escritorio sin scroll lateral');
  ok(!(await d.locator('.barra').isVisible()), 'escritorio sin barra móvil');
  await d.screenshot({ path: path.join(out, 'escritorio.png'), fullPage: true });

  await browser.close();
  console.log(fallos ? `${fallos} fallo(s)` : 'Todo OK');
  process.exit(fallos ? 1 : 0);
})();
