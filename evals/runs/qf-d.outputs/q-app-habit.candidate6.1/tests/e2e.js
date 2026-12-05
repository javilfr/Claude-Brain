// Phone-size end-to-end check: add, mark, streaks, persistence, offline, layout.
const { chromium } = require('playwright');
const assert = require('assert');
const start = require('./serve');
const path = require('path');
const ev = path.join(__dirname, '../docs/evidence');
(async () => {
  const server = await start(8765);
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = []; page.on('pageerror', e => errors.push(e.message));
  page.on('dialog', d => d.accept());
  const url = 'http://localhost:8765/';
  await page.goto(url);
  await page.waitForFunction(() => navigator.serviceWorker && navigator.serviceWorker.controller || false, null, { timeout: 10000 }).catch(() => {});
  await page.evaluate(() => navigator.serviceWorker.ready);

  // mobile: not blank, no sideways scroll
  assert.ok(await page.isVisible('#empty'), 'empty state shown');
  assert.ok((await page.textContent('body')).includes('Hábitos'));

  // add-habit: validation and add
  await page.click('#add-btn');
  assert.match(await page.textContent('#form-msg'), /Escribe un nombre/);
  await page.fill('#new-name', '  Leer 20 min ');
  await page.click('#add-btn');
  await page.fill('#new-name', 'Hacer ejercicio con un nombre bastante largo para probar el ajuste');
  await page.press('#new-name', 'Enter');
  await page.fill('#new-name', 'leer 20 MIN');
  await page.click('#add-btn');
  assert.match(await page.textContent('#form-msg'), /Ya tienes/);
  await page.fill('#new-name', '<img src=x onerror=alert(1)>');
  await page.click('#add-btn');
  const names = await page.$$eval('.habit .name', els => els.map(e => e.textContent));
  assert.deepStrictEqual(names.slice(0, 2), ['Leer 20 min', 'Hacer ejercicio con un nombre bastante largo para probar el']);
  assert.strictEqual(await page.$$eval('.habit img', e => e.length), 0, 'names are text, not HTML');
  console.log('add-habit ok');

  // mark-day + streaks in UI
  const first = page.locator('.habit').first();
  await first.locator('.check').click();
  assert.strictEqual(await first.locator('.check').getAttribute('aria-pressed'), 'true');
  assert.strictEqual(await first.locator('.cur').textContent(), '1 día');
  const days = first.locator('.day');
  await days.nth(5).click(); // yesterday
  await days.nth(4).click(); // day before
  assert.strictEqual(await first.locator('.cur').textContent(), '3 días');
  await days.nth(2).click(); // 4 days ago (gap at 3)
  assert.strictEqual(await first.locator('.best').textContent(), '3 días');
  await first.locator('.check').click(); // unmark today: streak still alive from yesterday
  assert.strictEqual(await first.locator('.check').getAttribute('aria-pressed'), 'false');
  assert.strictEqual(await first.locator('.cur').textContent(), '2 días');
  await first.locator('.check').click();
  assert.match(await page.textContent('#summary'), /Hoy: 1 de 3/);
  console.log('mark-day ok');

  // layout check with content
  const sw = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]);
  assert.ok(sw[0] <= sw[1], 'no sideways scroll: ' + sw);
  const box = await page.locator('.habit').first().boundingBox();
  assert.ok(box.height > 50 && box.width > 300, 'card visible');
  await page.screenshot({ path: path.join(ev, 'phone-390.png'), fullPage: true });
  console.log('mobile ok');

  // delete
  await page.locator('.habit').nth(2).locator('.delete').click();
  assert.strictEqual(await page.locator('.habit').count(), 2);

  // persist: reload keeps data
  await page.reload();
  assert.strictEqual(await page.locator('.habit').count(), 2);
  assert.strictEqual(await page.locator('.habit').first().locator('.cur').textContent(), '3 días');
  console.log('persist ok');

  // offline: server gone + network off, reload still works with data
  await ctx.setOffline(true);
  server.close();
  await page.reload();
  assert.strictEqual(await page.locator('.habit').count(), 2);
  await page.locator('.habit').nth(1).locator('.check').click();
  assert.strictEqual(await page.locator('.habit').nth(1).locator('.cur').textContent(), '1 día');
  // a fresh tab while offline also opens
  const p2 = await ctx.newPage(); await p2.goto(url);
  assert.strictEqual(await p2.locator('.habit').count(), 2);
  await p2.screenshot({ path: path.join(ev, 'phone-offline.png') });
  console.log('offline ok');

  assert.deepStrictEqual(errors, [], 'no JS errors');
  await browser.close();
  console.log('ALL OK');
  process.exit(0);
})().catch(e => { console.error(e); process.exit(1); });
