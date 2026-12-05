const { chromium } = require('playwright');
const port = process.argv[2];
const origin = `http://127.0.0.1:${port}`;
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const near = (a, b, t = 1e-6) => typeof a === 'number' && Math.abs(a - b) <= t;

(async () => {
  const browser = await chromium.launch();
  let openFail = null;
  const open = async (opts = {}, url = '/index.html?manual=1') => {
    if (openFail) throw new Error(openFail);
    const ctx = await browser.newContext(opts.mobile ? { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true } : { viewport: { width: 900, height: 700 } });
    const page = await ctx.newPage();
    const hosts = new Set(); const errors = [];
    page.on('request', (r) => { try { const u = new URL(r.url()); if (!['data:', 'blob:', 'about:'].includes(u.protocol) && u.origin !== origin) hosts.add(u.origin); } catch (e) { /* ignore */ } });
    page.on('pageerror', (e) => errors.push(String(e)));
    page.setDefaultTimeout(5000);
    try {
      await page.goto(origin + url);
      await page.waitForFunction(() => window.game && typeof window.game.state === 'function', null, { timeout: 2500 });
    } catch (e) { openFail = 'the page does not expose window.game (index.html, game.js)'; await ctx.close(); throw new Error(openFail); }
    page.hosts = hosts; page.errors = errors; page.ctx = ctx;
    return page;
  };
  const st = (p) => p.evaluate(() => window.game.state());
  const step = (p, dt) => p.evaluate((d) => window.game.step(d), dt);
  const clear = (p) => p.evaluate(() => { window.game.setRings([]); window.game.setRocks([]); });
  const check = async (id, fn, opts) => {
    let page;
    try { page = await open(opts || {}); const why = await fn(page); out(id, !why, why); }
    catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0].slice(0, 90)); }
    finally { if (page) await page.ctx.close(); }
  };

  await check('R1', async (p) => {
    const c = await p.evaluate(() => { const e = document.getElementById('view'); return e && e.tagName === 'CANVAS' ? [e.width, e.height] : null; });
    if (!c || c[0] !== 480 || c[1] !== 320) return `canvas #view is ${JSON.stringify(c)}`;
    const s = await st(p);
    if (!s.ship || !s.camera || s.ship.x !== 0 || s.ship.y !== 0 || s.ship.z !== 0) return `initial state ${JSON.stringify(s)}`;
    s.ship.z = 99; if ((await st(p)).ship.z !== 0) return 'state() returns the live object, not a copy';
    await sleep(400); if ((await st(p)).ship.z !== 0) return 'the loop runs with ?manual=1';
    if (p.hosts.size) return `requests to ${[...p.hosts]}`;
    if (p.errors.length) return `page error ${p.errors[0]}`;
    await p.ctx.close();
    const q = await open({}, '/index.html'); p.ctx = q.ctx;
    await sleep(700);
    if ((await st(q)).ship.z <= 0) return 'without ?manual=1 the ship does not move on its own';
    return null;
  });

  await check('R2', async (p) => {
    const shot = () => p.locator('#view').screenshot();
    const a = await shot();
    if (a.length < 2500) return `canvas looks empty (${a.length} bytes)`;
    await step(p, 1);
    const b = await shot();
    return a.equals(b) ? 'the canvas does not change after a step' : null;
  });

  await check('R3', async (p) => {
    const proj = (pt) => p.evaluate((x) => window.game.project(x), pt);
    for (const mv of [0, 1.7]) {
      if (mv) { await clear(p); await p.keyboard.down('ArrowRight'); await step(p, mv); await p.keyboard.up('ArrowRight'); }
      const c = (await st(p)).camera;
      for (const pt of [{ x: 3, y: 5, z: 20 }, { x: -2, y: -1, z: 40 }]) {
        const d = pt.z - c.z; const r = await proj(pt);
        if (!near(r.x, 240 + 300 * (pt.x - c.x) / d, 1e-4) || !near(r.y, 160 - 300 * (pt.y - c.y) / d, 1e-4) || r.visible !== true) return `project(${JSON.stringify(pt)}) = ${JSON.stringify(r)}`;
      }
      const behind = await proj({ x: 0, y: 0, z: c.z + 0.05 });
      if (behind.visible !== false) return 'a point 0.05 in front of the camera is marked visible';
    }
    return null;
  });

  await check('R4', async (p) => {
    await clear(p);
    await step(p, 0.5);
    let s = await st(p); if (!near(s.ship.z, 5, 1e-6)) return `z after 0.5 s is ${s.ship.z}, want 5`;
    await p.keyboard.down('ArrowRight'); await p.keyboard.down('ArrowUp'); await step(p, 0.5);
    s = await st(p); if (!near(s.ship.x, 4, 1e-6) || !near(s.ship.y, 4, 1e-6)) return `right+up for 0.5 s gave x=${s.ship.x} y=${s.ship.y}`;
    await p.keyboard.up('ArrowRight'); await p.keyboard.up('ArrowUp'); await step(p, 0.5);
    s = await st(p); if (!near(s.ship.x, 4) || !near(s.ship.y, 4)) return 'ship keeps steering after the keys are released';
    await p.keyboard.down('ArrowLeft'); await p.keyboard.down('ArrowDown'); await step(p, 0.25);
    s = await st(p); if (!near(s.ship.x, 2) || !near(s.ship.y, 2)) return `left+down gave x=${s.ship.x} y=${s.ship.y}`;
    await step(p, 5);
    s = await st(p); if (!near(s.ship.x, -10) || !near(s.ship.y, -6)) return `clamping: x=${s.ship.x} y=${s.ship.y}, want -10 and -6`;
    await p.keyboard.up('ArrowLeft'); await p.keyboard.up('ArrowDown');
    await p.keyboard.down('ArrowRight'); await p.keyboard.down('ArrowUp'); await step(p, 5);
    s = await st(p); return near(s.ship.x, 10) && near(s.ship.y, 6) ? null : `clamping: x=${s.ship.x} y=${s.ship.y}, want 10 and 6`;
  });

  await check('R5', async (p) => {
    await p.evaluate(() => { window.game.start(1); window.game.setRocks([]); window.game.setRings([{ x: 1, y: 1, z: 5 }, { x: 3.5, y: 0, z: 8 }, { x: 3, y: 0, z: 12 }, { x: 0, y: 0, z: 16 }]); });
    let s = await st(p);
    if (s.rings.length !== 4 || s.rings.some((r) => r.passed !== false)) return `rings after setRings: ${JSON.stringify(s.rings)}`;
    if (s.score !== 0) return 'score is not 0 at the start';
    await step(p, 0.4); if ((await st(p)).score !== 0) return 'scored before crossing the ring';
    await step(p, 0.2); s = await st(p);
    if (s.score !== 10 || s.rings[0].passed !== true) return `ring 1 (xy distance 1.4): score ${s.score}, passed ${s.rings[0].passed}`;
    await step(p, 0.4); s = await st(p);
    if (s.score !== 10 || s.rings[1].passed !== false) return `ring 2 at distance 3.5 counted: score ${s.score}`;
    await step(p, 0.2); s = await st(p);
    if (s.score !== 20 || s.rings[2].passed !== true) return `a ring exactly 3 from the ship should count: score ${s.score}`;
    await step(p, 0.4); s = await st(p);
    if (s.score !== 30) return `ring in the middle: score ${s.score}`;
    await step(p, 1); if ((await st(p)).score !== 30) return 'a ring is counted twice';
    return null;
  });

  await check('R6', async (p) => {
    await p.evaluate(() => { window.game.start(1); window.game.setRings([]); window.game.setRocks([{ x: 1, y: 0, z: 5 }, { x: 0, y: 1.5, z: 8 }, { x: 5, y: 0, z: 12 }, { x: 1.6, y: 0, z: 14 }]); });
    let s = await st(p);
    if (s.lives !== 3 || s.rocks.length !== 4) return `lives ${s.lives}, rocks ${s.rocks.length} after setRocks`;
    await step(p, 0.6); s = await st(p); if (s.lives !== 2) return `rock at distance 1 gave lives ${s.lives}, want 2`;
    await step(p, 0.3); s = await st(p); if (s.lives !== 1) return `rock at distance 1.5 gave lives ${s.lives}, want 1`;
    await step(p, 0.3); s = await st(p); if (s.lives !== 1) return `rock at distance 5 cost a life (${s.lives})`;
    await step(p, 0.2); s = await st(p); return s.lives === 1 && s.score === 0 ? null : `rock at distance 1.6: lives ${s.lives}, score ${s.score}`;
  });

  await check('R7', async (p) => {
    await p.evaluate(() => { window.game.start(1); window.game.setRings([]); window.game.setRocks([{ x: 0, y: 0, z: 5 }, { x: 0, y: 0, z: 10 }, { x: 0, y: 0, z: 15 }]); });
    await step(p, 0.6); await step(p, 0.5);
    let s = await st(p); if (s.lives !== 1 || s.over !== false) return `after two hits: lives ${s.lives}, over ${s.over}`;
    await step(p, 0.5); s = await st(p);
    if (s.lives !== 0 || s.over !== true) return `after three hits: lives ${s.lives}, over ${s.over}`;
    const z = s.ship.z; await step(p, 1); await p.keyboard.down('ArrowRight'); await step(p, 1); await p.keyboard.up('ArrowRight');
    s = await st(p); return s.ship.z === z && s.ship.x === 0 ? null : 'the ship still moves after game over';
  });

  await check('R8', async (p) => {
    for (const n of [1, 2, 4]) {
      await p.evaluate((l) => { window.game.step(1); window.game.start(l); }, n);
      const s = await st(p);
      if (s.level !== n || s.score !== 0 || s.lives !== 3 || s.over !== false || s.ship.z !== 0 || (s.rocks || []).length) return `start(${n}) state ${JSON.stringify({ l: s.level, sc: s.score, li: s.lives, o: s.over, z: s.ship.z })}`;
      if (s.rings.length !== 3 + n) return `start(${n}) builds ${s.rings.length} rings, want ${3 + n}`;
      for (let k = 1; k <= 3 + n; k++) { const r = s.rings[k - 1]; if (!near(r.z, 30 * k) || !near(r.x, ((k % 3) - 1) * 4) || !near(r.y, 0) || r.passed !== false) return `ring ${k} at level ${n} is ${JSON.stringify(r)}`; }
      await step(p, 1); const z = (await st(p)).ship.z;
      if (!near(z, 10 + 2 * (n - 1), 1e-6)) return `level ${n}: ship moves ${z} in 1 s, want ${10 + 2 * (n - 1)}`;
    }
    return null;
  });

  await check('R9', async (p) => {
    await p.evaluate(() => window.game.start(1));
    let prev = await st(p), now = prev;
    for (let i = 0; i < 200 && now.level === 1; i++) { prev = now; await step(p, 0.25); now = await st(p); }
    if (now.level !== 2) return 'level 1 never completes';
    if (now.rings.length !== 5 || (now.rocks || []).length) return `new level has ${now.rings.length} rings`;
    if (now.ship.z > 1 || now.ship.x !== 0) return `ship not back at the start: ${JSON.stringify(now.ship)}`;
    if (now.score !== prev.score || now.lives !== prev.lives || now.score !== 20) return `score ${prev.score} -> ${now.score}, lives ${prev.lives} -> ${now.lives} over the level change`;
    await step(p, 1); const z = (await st(p)).ship.z; return near(z, 12, 0.5) ? null : `level 2 speed: ${z} in 1 s`;
  });

  await check('R10', async (p) => {
    await clear(p);
    await p.evaluate(() => window.game.setRings([{ x: 0, y: 0, z: 5 }, { x: 0, y: 0, z: 8 }]));
    await step(p, 0.6);
    let s = await st(p); if (s.best !== 10) return `best after a ring is ${s.best}`;
    if (await p.evaluate(() => localStorage.getItem('game3d-best')) !== '10') return `localStorage game3d-best is ${await p.evaluate(() => localStorage.getItem('game3d-best'))}`;
    await p.reload(); await p.waitForFunction(() => window.game);
    s = await st(p); if (s.best !== 10 || s.score !== 0) return `after reload best ${s.best}, score ${s.score}`;
    await p.evaluate(() => window.game.start(1)); if ((await st(p)).best !== 10) return 'start() lowers best';
    await p.evaluate(() => localStorage.setItem('game3d-best', '50')); await p.reload(); await p.waitForFunction(() => window.game);
    await p.evaluate(() => { window.game.setRocks([]); window.game.setRings([{ x: 0, y: 0, z: 5 }]); }); await step(p, 0.6);
    s = await st(p); if (s.best !== 50 || s.score !== 10) return `best ${s.best} with a stored 50 and score ${s.score}`;
    return await p.evaluate(() => localStorage.getItem('game3d-best')) === '50' ? null : 'stored best was lowered';
  });

  const mobileBtn = (p, sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return { w: r.width, h: r.height, x: r.x + r.width / 2, y: r.y + r.height / 2, shown: cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0, inView: r.left >= 0 && r.right <= innerWidth }; }, sel);
  await check('R11', async (p) => {
    const cdp = await p.ctx.newCDPSession(p);
    const touch = (type, x, y) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [{ x, y }] });
    const sw = await p.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth, document.getElementById('view').getBoundingClientRect().width]);
    if (sw[0] > sw[1] + 1) return `sideways scroll: page ${sw[0]} wide in a ${sw[1]} px window`;
    if (sw[2] > sw[1] + 1) return `canvas is ${sw[2]} px wide in a ${sw[1]} px window`;
    await clear(p);
    for (const [id, dx, dy] of [['touch-right', 4, 0], ['touch-left', -4, 0], ['touch-up', 0, 4], ['touch-down', 0, -4]]) {
      const b = await mobileBtn(p, '#' + id);
      if (!b || !b.shown) return `#${id} is not shown on a phone`;
      if (b.w < 43.5 || b.h < 43.5) return `#${id} is ${Math.round(b.w)}x${Math.round(b.h)}`;
      if (!b.inView) return `#${id} is partly off screen`;
      const before = (await st(p)).ship;
      await touch('touchStart', b.x, b.y); await sleep(50);
      await step(p, 0.5);
      let s = (await st(p)).ship;
      if (!near(s.x - before.x, dx, 1e-6) || !near(s.y - before.y, dy, 1e-6)) return `holding #${id} moved x by ${s.x - before.x}, y by ${s.y - before.y}`;
      await touch('touchEnd'); await sleep(50);
      await step(p, 0.5); const after = (await st(p)).ship;
      if (!near(after.x, s.x) || !near(after.y, s.y)) return `the ship keeps steering after releasing #${id}`;
    }
    return null;
  }, { mobile: true });

  await check('R12', async (p) => {
    const vis = (sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return !e.hidden && getComputedStyle(e).display !== 'none' && getComputedStyle(e).visibility !== 'hidden' && r.width > 0 && r.height > 0; }, sel);
    await clear(p);
    if ((await vis('#pause-menu')) !== false) return '#pause-menu missing or shown before pausing';
    const pb = await mobileBtn(p, '#pause-btn'); if (!pb || !pb.shown) return 'no #pause-btn';
    if (pb.w < 43.5 || pb.h < 43.5) return `#pause-btn is ${Math.round(pb.w)}x${Math.round(pb.h)}`;
    await step(p, 1);
    await p.click('#pause-btn'); await sleep(80);
    let s = await st(p); if (s.paused !== true) return 'paused is not true after #pause-btn';
    if ((await vis('#pause-menu')) !== true || (await vis('#resume-btn')) !== true || (await vis('#restart-btn')) !== true) return 'pause menu and its buttons are not all visible when paused';
    const z = s.ship.z; await step(p, 1); if ((await st(p)).ship.z !== z) return 'the ship moves while paused';
    await p.click('#resume-btn'); await sleep(80);
    s = await st(p); if (s.paused !== false || (await vis('#pause-menu')) !== false) return 'resume does not unpause and hide the menu';
    await step(p, 1); if ((await st(p)).ship.z <= z) return 'the ship does not move after resume';
    await p.keyboard.press('p'); await sleep(50); if ((await st(p)).paused !== true) return 'key p does not pause';
    await p.keyboard.press('p'); await sleep(50); if ((await st(p)).paused !== false) return 'key p does not unpause';
    await p.evaluate(() => { window.game.start(3); }); await step(p, 1);
    await p.click('#pause-btn'); await p.click('#restart-btn'); await sleep(80);
    s = await st(p);
    if (s.level !== 1 || s.ship.z !== 0 || s.score !== 0 || s.lives !== 3 || s.paused !== false || (await vis('#pause-menu')) !== false) return `restart gave ${JSON.stringify({ l: s.level, z: s.ship.z, sc: s.score, li: s.lives, p: s.paused })}`;
    return null;
  });

  await check('R13', async (p) => {
    await p.evaluate(() => { window.game.start(1); window.game.setRocks([]); window.game.setRings([{ x: 5, y: 0, z: 5 }, { x: 0, y: 4, z: 8 }, { x: 0, y: 0, z: 11 }, { x: 9, y: 9, z: 14 }]); });
    await step(p, 0.6); let s = await st(p);
    if (s.lives !== 2 || s.score !== 0 || s.rings[0].passed) return `a missed ring: lives ${s.lives}, score ${s.score}`;
    await step(p, 0.3); s = await st(p); if (s.lives !== 1) return `second missed ring: lives ${s.lives}`;
    await step(p, 0.3); s = await st(p); if (s.lives !== 1 || s.score !== 10) return `a passed ring changed lives to ${s.lives} / score ${s.score}`;
    await step(p, 0.3); s = await st(p); return s.lives === 0 && s.over === true ? null : `third miss: lives ${s.lives}, over ${s.over}`;
  });

  await check('R14', async (p) => {
    await clear(p);
    for (const mv of [0, 1.3]) {
      if (mv) { await p.keyboard.down('ArrowRight'); await p.keyboard.down('ArrowUp'); await step(p, mv); await p.keyboard.up('ArrowRight'); await p.keyboard.up('ArrowUp'); }
      const s = await st(p);
      if (!near(s.camera.x, s.ship.x, 1e-6) || !near(s.camera.y, s.ship.y + 2, 1e-6) || !near(s.camera.z, s.ship.z - 8, 1e-6)) return `camera ${JSON.stringify(s.camera)} for ship ${JSON.stringify(s.ship)}, want 2 up and 8 behind`;
    }
    await p.evaluate(() => window.game.start(1));
    const r = await p.evaluate(() => window.game.project({ x: 0, y: 0, z: 10 }));
    return near(r.x, 240, 1e-4) && near(r.y, 160 + 600 / 18, 1e-3) ? null : `project(0,0,10) = ${JSON.stringify(r)}`;
  });

  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
