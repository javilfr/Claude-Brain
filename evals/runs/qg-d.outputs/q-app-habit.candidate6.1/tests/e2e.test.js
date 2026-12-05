// Phone-size end-to-end check: add, mark, streaks, persistence, offline, delete.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const path = require('path');
const assert = require('assert');
const PORT = 8765, URL = `http://localhost:${PORT}/`;
(async () => {
  const srv = spawn('python3', ['-m', 'http.server', PORT, '-d', path.join(__dirname, '..')], { stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 800));
  const browser = await chromium.launch();
  try {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(URL);
    assert(await page.isVisible('text=Aún no tienes hábitos'), 'empty state shown');
    await page.fill('#name', 'Leer 20 min');
    await page.click('#add button');
    await page.fill('#name', 'Correr');
    await page.press('#name', 'Enter');
    assert.strictEqual(await page.locator('.habit').count(), 2);
    const first = page.locator('.habit').first();
    assert.strictEqual(await first.locator('.cur').textContent(), '0 días');
    // mark today and yesterday -> streak 2
    await first.locator('.day.today').tap();
    assert.strictEqual(await first.locator('.cur').textContent(), '1 día');
    await first.locator('.day').nth(5).tap();
    assert.strictEqual(await first.locator('.cur').textContent(), '2 días');
    // mark 4 days ago -> best still 2, current 2
    await first.locator('.day').nth(2).tap();
    assert.strictEqual(await first.locator('.best').textContent(), '2 días');
    // unmark today -> current stays 1 (yesterday still counts), best 2
    await first.locator('.day.today').tap();
    assert.strictEqual(await first.locator('.cur').textContent(), '1 día');
    await first.locator('.day.today').tap();
    assert.strictEqual(await page.locator('.habit').nth(1).locator('.cur').textContent(), '0 días');
    // no sideways scroll, not blank
    const w = await page.evaluate(() => [document.documentElement.scrollWidth, innerWidth]);
    assert(w[0] <= w[1], 'no horizontal scroll ' + w);
    await page.screenshot({ path: path.join(__dirname, 'screenshot.png'), fullPage: true });
    // persistence across reload
    await page.reload();
    assert.strictEqual(await page.locator('.habit').count(), 2);
    assert.strictEqual(await page.locator('.habit').first().locator('.cur').textContent(), '2 días');
    // offline: wait for service worker, cut network, reload
    await page.evaluate(() => navigator.serviceWorker.ready);
    await page.reload(); // now controlled by the SW
    await ctx.setOffline(true);
    await page.reload();
    assert.strictEqual(await page.locator('.habit').count(), 2, 'works offline');
    assert.strictEqual(await page.locator('.habit').first().locator('.best').textContent(), '2 días');
    await ctx.setOffline(false);
    // delete with confirm
    page.once('dialog', d => d.accept());
    await page.locator('.habit').nth(1).locator('.del').tap();
    assert.strictEqual(await page.locator('.habit').count(), 1);
    assert.deepStrictEqual(errors, []);
    console.log('e2e tests: ok');
  } finally { await browser.close(); srv.kill(); }
})().catch(e => { console.error(e); process.exit(1); });
