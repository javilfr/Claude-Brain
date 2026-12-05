// Gate: node tests/game.spec.js  — plays the game in a 390px phone viewport.
const { chromium } = require('playwright');
const path = require('path');
const assert = (c, m) => { if (!c) throw new Error('FAIL: ' + m); console.log('ok -', m); };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const errors = []; page.on('pageerror', e => errors.push(e.message));
  await page.goto('file://' + path.resolve(__dirname, '../index.html'));
  await page.waitForTimeout(300);
  const g = (expr) => page.evaluate(expr);

  // not blank, no sideways scroll
  const colors = await g(() => { const c = document.getElementById('c'); const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; const s = new Set(); for (let i = 0; i < d.length; i += 4 * 997) s.add(d[i] + ',' + d[i+1] + ',' + d[i+2]); return s.size; });
  assert(colors > 5, 'canvas not blank (' + colors + ' colors sampled)');
  assert(await g(() => document.documentElement.scrollWidth <= window.innerWidth), 'no horizontal scroll');
  assert(await g(() => __game.state) === 'menu', 'starts on menu screen');
  await page.screenshot({ path: 'tests/shot-menu.png' });

  // tap to start
  await page.touchscreen.tap(195, 500);
  assert(await g(() => __game.state) === 'play', 'tap starts the game');
  assert(await g(() => getComputedStyle(document.getElementById('pause')).display !== 'none'), 'pause button visible while playing');

  // touch drag moves player
  const x0 = await g(() => __game.player.x);
  const cdp = await ctx.newCDPSession(page);
  const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
  await touch('touchStart', 195, 700); await touch('touchMove', 60, 700);
  await page.waitForTimeout(400);
  const x1 = await g(() => __game.player.x);
  assert(x1 < x0 - 80, `drag left moves player (${x0.toFixed(0)} -> ${x1.toFixed(0)})`);
  await touch('touchMove', 340, 700); await page.waitForTimeout(400);
  const x2 = await g(() => __game.player.x);
  assert(x2 > x1 + 150, `drag right moves player (${x1.toFixed(0)} -> ${x2.toFixed(0)})`);
  await touch('touchEnd');

  // objects fall
  await page.waitForTimeout(800);
  assert(await g(() => __game.rocks.length) > 0, 'objects are falling');

  // pause freezes the game
  await page.touchscreen.tap(363, 34);
  assert(await g(() => __game.state) === 'paused', 'pause button pauses');
  const snap = await g(() => JSON.stringify(__game.rocks.map(r => r.y)));
  await page.waitForTimeout(500);
  assert(await g(() => JSON.stringify(__game.rocks.map(r => r.y))) === snap, 'nothing moves while paused');
  await page.screenshot({ path: 'tests/shot-pause.png' });
  await page.touchscreen.tap(195, 400);
  assert(await g(() => __game.state) === 'play', 'tap resumes');

  // score rises as objects are dodged: steer away from incoming rocks
  const deadline = Date.now() + 20000;
  while (Date.now() < deadline && await g(() => __game.score) < 3 && await g(() => __game.state) === 'play') {
    await g(() => { const p = __game.player; const W = innerWidth; let best = p.x, bestD = -1;
      for (let x = p.r; x <= W - p.r; x += 10) { let d = 1e9; for (const k of __game.rocks) if (k.y < p.y + p.r) d = Math.min(d, Math.abs(k.x - x) - k.r); if (d > bestD) { bestD = d; best = x; } }
      p.x = best; });
    await page.waitForTimeout(50);
  }
  const score = await g(() => __game.score);
  assert(score >= 1, 'score increases when dodging (score ' + score + ')');
  await page.screenshot({ path: 'tests/shot-play.png' });

  // force a hit -> game over, record saved
  await g(() => { const p = __game.player; __game.rocks.push({ x: p.x, y: p.y, r: 20, vy: 0, rot: 0, vr: 0, hue: 0, passed: false }); });
  await page.waitForTimeout(150);
  assert(await g(() => __game.state) === 'over', 'collision ends the game');
  const finalScore = await g(() => __game.score);
  const stored = await g(() => localStorage.getItem('esquiva.best'));
  assert(Number(stored) === finalScore && finalScore > 0, 'record saved on the phone (localStorage=' + stored + ')');
  await page.waitForTimeout(700);
  await page.screenshot({ path: 'tests/shot-over.png' });

  // record survives reload
  await page.reload(); await page.waitForTimeout(300);
  assert(await g(() => __game.best) === finalScore, 'record persists after reopening');

  // replay after game over
  await page.touchscreen.tap(195, 500);
  await g(() => { const p = __game.player; __game.rocks.push({ x: p.x, y: p.y, r: 20, vy: 0, rot: 0, vr: 0, hue: 0, passed: false }); });
  await page.waitForTimeout(800);
  await page.touchscreen.tap(195, 500);
  assert(await g(() => __game.state === 'play' && __game.score === 0), 'tap after game over starts a new game');

  // leaving the app auto-pauses
  await g(() => window.dispatchEvent(new Event('blur')));
  assert(await g(() => __game.state) === 'paused', 'auto-pauses when app loses focus');

  // landscape / small screens: still no sideways scroll
  await page.setViewportSize({ width: 844, height: 390 }); await page.waitForTimeout(200);
  assert(await g(() => document.documentElement.scrollWidth <= window.innerWidth), 'landscape: no horizontal scroll');

  assert(errors.length === 0, 'no JS errors ' + errors.join('; '));
  await browser.close();
  console.log('ALL PASSED');
})().catch(e => { console.error(e.message); process.exit(1); });
