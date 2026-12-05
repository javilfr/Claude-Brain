// Loads the game on a 390px phone with touch, plays, pauses, dies, and checks the record survives a reload.
const { chromium, devices } = require('playwright');
const path = require('path');
const assert = require('assert');
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 3 });
  const page = await ctx.newPage();
  const errors = []; page.on('pageerror', e => errors.push(e.message));
  const url = 'file://' + path.resolve(__dirname, '../index.html');
  await page.goto(url);
  await page.waitForTimeout(300);
  const st = () => page.evaluate(() => ({ state: __esquiva.state, score: __esquiva.score, record: __esquiva.record, x: __esquiva.playerX }));
  // not blank, no sideways scroll
  const dims = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, cw: window.innerWidth }));
  assert(dims.sw <= dims.cw, 'sideways scroll ' + JSON.stringify(dims));
  const colors = await page.evaluate(() => { const c = document.getElementById('game'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; const s = new Set(); for (let i = 0; i < d.length; i += 4000) s.add(d[i] + ',' + d[i+1] + ',' + d[i+2]); return s.size; });
  assert(colors > 5, 'canvas looks blank');
  assert.strictEqual((await st()).state, 'menu');
  await page.screenshot({ path: 'docs/evidence/1-menu.png' });
  // tap to start
  await page.touchscreen.tap(195, 600);
  assert.strictEqual((await st()).state, 'playing');
  // drag left with touch: player moves
  const x0 = (await st()).x;
  const cdp = await ctx.newCDPSession(page);
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  await touch('touchStart', 195, 780); for (let x = 195; x >= 40; x -= 15) { await touch('touchMove', x, 780); await page.waitForTimeout(16); } await touch('touchEnd');
  await page.waitForTimeout(300);
  const x1 = (await st()).x;
  assert(x1 < x0 - 80, `drag did not move player ${x0} -> ${x1}`);
  await page.waitForTimeout(700);
  const s1 = await st(); assert(s1.score > 0 || s1.state === 'over', 'score not rising');
  await page.screenshot({ path: 'docs/evidence/2-playing.png' });
  // pause button top-right
  if ((await st()).state === 'playing') {
    await page.touchscreen.tap(390 - 12 - 22, 12 + 22);
    const a = await st(); assert.strictEqual(a.state, 'paused');
    await page.waitForTimeout(600);
    assert.strictEqual((await st()).score, a.score, 'score moved while paused');
    await page.screenshot({ path: 'docs/evidence/3-paused.png' });
    await page.touchscreen.tap(195, 400);
    assert.strictEqual((await st()).state, 'playing');
  }
  // auto-pause when the app goes to background
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  const b = await st(); assert(b.state === 'paused' || b.state === 'over', 'no auto-pause: ' + b.state);
  if (b.state === 'paused') await page.touchscreen.tap(195, 400);
  // stand still until hit
  for (let i = 0; i < 300 && (await st()).state !== 'over'; i++) await page.waitForTimeout(100);
  const end = await st(); assert.strictEqual(end.state, 'over', 'never got hit');
  assert(end.score > 0 && end.record === end.score, 'record not set ' + JSON.stringify(end));
  await page.waitForTimeout(800);
  await page.screenshot({ path: 'docs/evidence/4-gameover.png' });
  // record survives reload
  await page.reload(); await page.waitForTimeout(300);
  assert.strictEqual((await st()).record, end.score, 'record lost on reload');
  // tap restarts after game over
  await page.touchscreen.tap(195, 600);
  assert.strictEqual((await st()).state, 'playing');
  assert.deepStrictEqual(errors, [], 'page errors');
  await browser.close();
  console.log('browser: all passed, score', end.score);
})().catch(e => { console.error(e); process.exit(1); });
