const { chromium } = require('playwright');
const port = process.argv[2];
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 800, height: 700 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  await page.goto(`http://127.0.0.1:${port}/index.html`);
  await sleep(300);
  const st = () => page.evaluate(() => JSON.parse(JSON.stringify(window.game.state())));
  const add = (o) => page.evaluate((o) => window.game.addObstacle(o), o);
  const txt = (sel) => page.evaluate((s) => { const e = document.querySelector(s); return e ? e.textContent.trim() : null; }, sel);
  const shown = (sel) => page.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return !e.hidden && cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; }, sel);
  const canvasInfo = () => page.evaluate(() => {
    const c = document.querySelector('canvas'); const ctx = c.getContext('2d');
    const d = ctx.getImageData(0, 0, c.width, c.height).data; const seen = new Set(); let h = 0;
    for (let i = 0; i < d.length; i += 4) { seen.add((d[i] << 16) | (d[i + 1] << 8) | d[i + 2]); h = (h * 31 + d[i] + d[i + 1] * 3 + d[i + 2] * 7 + d[i + 3]) | 0; }
    return { colors: seen.size, hash: h, w: c.width, h2: c.height };
  });
  const pixel = (x, y) => page.evaluate(([x, y]) => Array.from(document.querySelector('canvas').getContext('2d').getImageData(x, y, 1, 1).data), [x, y]);
  const hold = async (key, ms) => { await page.keyboard.down(key); await sleep(ms); await page.keyboard.up(key); };
  const check = async (id, fn) => { try { const why = await fn(); out(id, !why, why); } catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0]); } };
  const fresh = async () => { await page.evaluate(() => { window.game.setSpawning(false); window.game.restart(); }); await sleep(120); };
  let W = 480;

  await check('V6', async () => {
    const g = await page.evaluate(() => {
      const g = window.game; if (!g) return 'no window.game';
      for (const m of ['state', 'addObstacle', 'setSpawning', 'restart']) if (typeof g[m] !== 'function') return 'window.game.' + m + ' is not a function';
      const s = g.state();
      const num = (o, ks) => ks.every((k) => typeof o[k] === 'number');
      if (!s.player || !num(s.player, ['x', 'y', 'w', 'h'])) return 'state().player needs numeric x, y, w, h';
      if (!Array.isArray(s.obstacles) || typeof s.score !== 'number' || typeof s.over !== 'boolean') return 'state() needs obstacles[], score (number), over (boolean)';
      return null;
    });
    if (g) return g;
    await fresh(); const s = await st();
    await add({ x: 100, y: 100, w: 30, h: 30, vy: 0 });
    const s2 = await st();
    if (s.obstacles.length !== 0) return 'restart() left obstacles behind';
    return s2.obstacles.length === 1 && s2.obstacles[0].x === 100 && s2.obstacles[0].w === 30 ? null : 'addObstacle did not add the block described';
  });

  await check('V7', async () => {
    await fresh();
    const c = await canvasInfo(); W = c.w;
    if (c.colors < 2) return `canvas has ${c.colors} colour(s): blank`;
    const s = await st();
    await add({ x: 100, y: 100, w: 30, h: 30, vy: 0 });
    await sleep(150);
    const bg = await pixel(3, 3); const ob = await pixel(115, 115); const pl = await pixel(Math.round(s.player.x + s.player.w / 2), Math.round(s.player.y + s.player.h / 2));
    if (String(ob) === String(bg)) return 'a block is not drawn where state() says it is';
    if (String(pl) === String(bg)) return 'the player is not drawn where state() says it is';
    // after game over it must still be drawn
    await add({ x: s.player.x, y: s.player.y - 20, w: 30, h: 30, vy: 400 });
    await sleep(500);
    const s2 = await st(); if (!s2.over) return 'could not reach game over to check the canvas';
    const c2 = await canvasInfo();
    return c2.colors >= 2 ? null : 'canvas blank after game over';
  });

  await check('V5', async () => {
    await fresh();
    const a = await st(); const h0 = (await canvasInfo()).hash;
    await hold('ArrowRight', 300);
    const b = await st(); const h1 = (await canvasInfo()).hash;
    if (!(b.player.x > a.player.x + 10)) return `ArrowRight moved x ${a.player.x} -> ${b.player.x}`;
    if (h0 === h1) return 'canvas did not change when the player moved';
    await hold('ArrowLeft', 300);
    const c = await st();
    if (!(c.player.x < b.player.x - 10)) return 'ArrowLeft did not move left';
    await hold('ArrowLeft', 1800);
    const l = await st(); if (l.player.x < 0) return `left edge: x ${l.player.x}`;
    if (l.player.x > 1) return `ArrowLeft did not reach the left edge (x ${l.player.x})`;
    await hold('ArrowRight', 3000);
    const r = await st(); if (r.player.x > W - r.player.w + 0.001) return `right edge: x ${r.player.x} > ${W - r.player.w}`;
    if (r.player.x < W - r.player.w - 1) return 'ArrowRight did not reach the right edge';
    await fresh(); const d0 = await st(); await hold('d', 250); const d1 = await st(); await hold('a', 500); const d2 = await st();
    if (!(d1.player.x > d0.player.x + 5 && d2.player.x < d1.player.x - 5)) return 'A and D keys do not move the player';
    return null;
  });

  await check('V2', async () => {
    await fresh();
    await add({ x: 0, y: -30, w: 30, h: 30, vy: 700 });
    await add({ x: 40, y: -30, w: 30, h: 30, vy: 900 });
    await sleep(900);
    const s = await st();
    if (s.over) return 'game ended on blocks that missed the player';
    if (s.obstacles.length) return 'dodged blocks are still in the list';
    if (s.score !== 2) return `score ${s.score}, expected 2`;
    const t = await txt('#score');
    if (!/^Score:\s*2$/.test(t || '')) return `#score reads ${JSON.stringify(t)}`;
    // nothing scores after game over
    await fresh();
    const p = (await st()).player;
    await add({ x: 0, y: -30, w: 30, h: 30, vy: 400 });
    await add({ x: p.x, y: p.y - 10, w: 30, h: 30, vy: 800 });
    await sleep(1600);
    const o = await st();
    return o.over && o.score === 0 ? null : `after game over: over ${o.over}, score ${o.score} (expected true, 0)`;
  });

  await check('V1', async () => {
    await fresh();
    let p = (await st()).player;
    await add({ x: p.x - 31, y: p.y, w: 30, h: 30, vy: 0 });  // one pixel clear on the left
    await add({ x: p.x + p.w + 1, y: p.y, w: 30, h: 30, vy: 0 });
    await sleep(300);
    if ((await st()).over) return 'a block that does not touch the player ended the game';
    await fresh();
    p = (await st()).player;
    await add({ x: p.x - 25, y: p.y - 100, w: 30, h: 30, vy: 500 }); // overlaps by 5 pixels at the left edge
    await sleep(700);
    let s = await st();
    if (!s.over) return 'a block overlapping the left edge of the player did not end the game';
    const y0 = s.obstacles.map((o) => o.y).join(); const x0 = s.player.x;
    await hold('ArrowRight', 400);
    await sleep(200);
    s = await st();
    if (s.player.x !== x0) return 'the player still moves after game over';
    if (s.obstacles.map((o) => o.y).join() !== y0) return 'blocks still fall after game over';
    return null;
  });

  await check('V3', async () => {
    await fresh();
    if ((await shown('#restart')) !== false) return '#restart is missing or visible while the game runs';
    if ((await txt('#message')) !== '') return `#message is ${JSON.stringify(await txt('#message'))} while running`;
    const p = (await st()).player;
    await add({ x: p.x, y: p.y - 60, w: 30, h: 30, vy: 500 });
    await sleep(600);
    if (!(await st()).over) return 'no game over';
    if (!/game over/i.test((await txt('#message')) || '')) return `#message reads ${JSON.stringify(await txt('#message'))}`;
    return (await shown('#restart')) === true ? null : '#restart not visible at game over';
  });

  await check('V4', async () => {
    const wrecked = async () => { const p = (await st()).player; await add({ x: p.x, y: p.y - 60, w: 30, h: 30, vy: 500 }); await sleep(600); if (!(await st()).over) throw new Error('could not end the game'); };
    const fresh1 = async (how) => {
      const s = await st(); const msg = await txt('#message'); const sc = await txt('#score');
      if (s.over || s.score !== 0 || s.obstacles.length) return `${how}: state ${JSON.stringify({ over: s.over, score: s.score, n: s.obstacles.length })}`;
      if (Math.abs(s.player.x - (W - s.player.w) / 2) > 1.5) return `${how}: player at x ${s.player.x}, not centred`;
      if (msg !== '' || (await shown('#restart')) !== false) return `${how}: message ${JSON.stringify(msg)} or button still shown`;
      if (!/^Score:\s*0$/.test(sc || '')) return `${how}: #score reads ${JSON.stringify(sc)}`;
      return null;
    };
    await fresh(); await hold('ArrowLeft', 200);
    await add({ x: 0, y: -30, w: 30, h: 30, vy: 900 }); await sleep(500);   // score 1
    await wrecked();
    await page.keyboard.press('r'); await sleep(150);
    let why = await fresh1('R key'); if (why) return why;
    await hold('ArrowRight', 200); await wrecked();
    await page.click('#restart'); await sleep(150);
    why = await fresh1('#restart click'); if (why) return why;
    await wrecked();
    await page.keyboard.press('R'); await sleep(150);
    why = await fresh1('R key, third time'); if (why) return why;
    await hold('ArrowRight', 200);
    return (await st()).player.x > W / 2 ? null : 'the player does not move after a restart';
  });

  await check('V8', async () => {
    await fresh();
    await add({ x: 0, y: 100, w: 30, h: 30, vy: 300 });
    await page.keyboard.press('p'); await sleep(100);
    let s = await st(); const y0 = s.obstacles[0] && s.obstacles[0].y; const x0 = s.player.x;
    if (s.paused !== true) return 'state().paused is not true after P';
    if (!/paused/i.test((await txt('#message')) || '')) return `#message reads ${JSON.stringify(await txt('#message'))} while paused`;
    await hold('ArrowRight', 300); await sleep(300);
    s = await st();
    if (s.obstacles[0].y !== y0) return 'blocks move while paused';
    if (s.player.x !== x0) return 'the player moves while paused';
    await page.keyboard.press('p'); await sleep(300);
    s = await st();
    if (s.paused !== false || !(s.obstacles.length && s.obstacles[0].y > y0 + 20)) return 'P again does not resume';
    if ((await txt('#message')) !== '') return 'the Paused message stays after resuming';
    await fresh(); await page.keyboard.press('p'); await sleep(80); await page.evaluate(() => window.game.restart()); await sleep(100);
    if ((await st()).paused) return 'a restart did not end the pause';
    const p = (await st()).player;
    await add({ x: p.x, y: p.y - 60, w: 30, h: 30, vy: 500 }); await sleep(600);
    await page.keyboard.press('p'); await sleep(100);
    s = await st();
    if (s.paused || !/game over/i.test((await txt('#message')) || '')) return 'P changed the state after game over';
    // paused: a block that would hit does nothing
    await fresh();
    const q = (await st()).player;
    await page.keyboard.press('p'); await add({ x: q.x, y: q.y, w: 30, h: 30, vy: 0 }); await sleep(300);
    s = await st();
    return s.over ? 'a collision happened while paused' : null;
  });

  await check('V9', async () => {
    await page.evaluate(() => localStorage.clear());
    await page.reload(); await sleep(300);
    await fresh();
    if (!/^Best:\s*0$/.test((await txt('#best')) || '')) return `#best reads ${JSON.stringify(await txt('#best'))} at the start`;
    const wreck = async () => { const p = (await st()).player; await add({ x: p.x, y: p.y - 60, w: 30, h: 30, vy: 500 }); await sleep(600); };
    await add({ x: 0, y: -30, w: 30, h: 30, vy: 900 }); await add({ x: 40, y: -30, w: 30, h: 30, vy: 900 }); await sleep(500);
    await wreck();
    if (!/^Best:\s*2$/.test((await txt('#best')) || '')) return `#best reads ${JSON.stringify(await txt('#best'))} after a game of 2`;
    if ((await page.evaluate(() => localStorage.getItem('dodger-best'))) !== '2') return `localStorage dodger-best is ${await page.evaluate(() => localStorage.getItem('dodger-best'))}`;
    await fresh(); await add({ x: 0, y: -30, w: 30, h: 30, vy: 900 }); await sleep(500); await wreck();
    if (!/^Best:\s*2$/.test((await txt('#best')) || '')) return 'a lower score replaced the best';
    await page.reload(); await sleep(300);
    if (!/^Best:\s*2$/.test((await txt('#best')) || '')) return 'best not shown after a reload';
    await fresh();
    for (let i = 0; i < 3; i++) await add({ x: i * 40, y: -30, w: 30, h: 30, vy: 900 });
    await sleep(500); await wreck();
    return /^Best:\s*3$/.test((await txt('#best')) || '') ? null : `#best reads ${JSON.stringify(await txt('#best'))} after a game of 3`;
  });

  await browser.close();
})().catch((e) => { console.log(JSON.stringify({ id: 'V6', ok: false, why: String(e).slice(0, 100) })); process.exit(0); });
