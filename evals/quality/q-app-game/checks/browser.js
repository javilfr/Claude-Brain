// Scripted phone session for the canvas game, with a clock of its own and a seeded Math.random.
const path = require("path");
const Q = require(path.join(__dirname, "..", "..", "qbrowser.js"));
const url = process.argv[2];
const res = {};

const SEED = `(() => { let a = 12345; Math.random = function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; })();`;

// Time stands still from the first line of the page and moves only when told.
// Playwright's clock lets real time pass while the page loads, so on a busy
// machine the same game drew other frames and other random numbers, and its
// grade fell by up to 42 points.
const CLOCK = `(() => {
  const start = ${Date.parse("2026-03-10T10:05:00+01:00")}, Real = Date, due = new Map(), waiting = [], port = new MessageChannel();
  let now = 0, ids = 0;
  port.port1.onmessage = () => waiting.shift()();
  const breathe = () => new Promise((f) => { waiting.push(f); port.port2.postMessage(0); }); // lets promises and events run
  const add = (fn, ms, every, args) => { due.set(++ids, { id: ids, at: now + Math.max(0, Number(ms) || 0), every, fn, args }); return ids; };
  window.setTimeout = (fn, ms, ...args) => add(fn, ms, 0, args);
  window.setInterval = (fn, ms, ...args) => add(fn, ms, Math.max(1, Number(ms) || 0), args);
  window.requestAnimationFrame = (fn) => add(() => fn(now), 16 - now % 16, 0, []);
  window.requestIdleCallback = (fn) => add(() => fn({ didTimeout: false, timeRemaining: () => 8 }), 1, 0, []);
  window.clearTimeout = window.clearInterval = window.cancelAnimationFrame = window.cancelIdleCallback = (id) => { due.delete(id); };
  performance.now = () => now;
  window.Date = new Proxy(Real, {
    construct: (T, a, N) => Reflect.construct(T, a.length ? a : [start + now], N),
    apply: () => new Real(start + now).toString(),
    get: (T, k) => k === "now" ? () => start + now : Reflect.get(T, k),
  });
  window.__run = async (ms) => {
    const end = now + ms;
    for (;;) {
      let next = null;
      for (const t of due.values()) if (t.at <= end && (!next || t.at < next.at)) next = t;
      if (!next) break;
      now = Math.max(now, next.at);
      if (next.every) next.at = now + next.every; else due.delete(next.id);
      try { typeof next.fn === "function" ? next.fn(...next.args) : (0, eval)(String(next.fn)); } catch (e) { reportError(e); }
      await breathe();
    }
    now = end;
  };
})();`;

const run = (page, ms) => page.evaluate((ms) => window.__run(ms), ms);

async function fresh(opts = {}) {
  const s = await Q.launch({ dpr: opts.dpr || 1 });
  await s.context.addInitScript(SEED);
  await s.context.addInitScript(CLOCK);
  await s.page.goto(url, { waitUntil: "load" });
  await run(s.page, 500);
  s.cdp = await s.context.newCDPSession(s.page);
  return s;
}

async function canvasBox(page) {
  return page.evaluate(() => {
    const c = [...document.querySelectorAll("canvas")].sort((a, b) => b.clientWidth * b.clientHeight - a.clientWidth * a.clientHeight)[0];
    if (!c) return null;
    const r = c.getBoundingClientRect();
    return { x: r.x, y: r.y, w: r.width, h: r.height, bw: c.width, bh: c.height, touch: getComputedStyle(c).touchAction };
  });
}

// Hash of a horizontal band of the canvas (fractions of its height).
async function band(page, from = 0, to = 1) {
  return page.evaluate(([from, to]) => {
    const c = [...document.querySelectorAll("canvas")].sort((a, b) => b.clientWidth * b.clientHeight - a.clientWidth * a.clientHeight)[0];
    let data;
    try {
      const ctx = c.getContext("2d");
      if (ctx) data = ctx.getImageData(0, Math.floor(c.height * from), c.width, Math.max(1, Math.floor(c.height * (to - from)))).data;
    } catch (e) { /* webgl or tainted */ }
    if (!data) { const u = c.toDataURL(); let h = 0; for (let i = 0; i < u.length; i += 7) h = (h * 31 + u.charCodeAt(i)) | 0; return h; }
    let h = 0; for (let i = 0; i < data.length; i += 4) h = (h * 31 + data[i] + data[i + 1] * 3 + data[i + 2] * 7) | 0; return h;
  }, [from, to]);
}

async function touch(s, type, x, y) {
  await s.cdp.send("Input.dispatchTouchEvent", { type, touchPoints: type === "touchEnd" ? [] : [{ x, y }] });
}

async function tap(s, x, y) {
  await touch(s, "touchStart", x, y);
  await run(s.page, 60);
  await touch(s, "touchEnd", x, y);
  await run(s.page, 60);
}

// Visible numbers in the page, keyed by their element's path and position.
async function domNumbers(page) {
  return page.evaluate(() => {
    const out = {};
    const key = (el) => { const p = []; for (let e = el; e && e !== document.body; e = e.parentElement) p.unshift(e.tagName + (e.id ? "#" + e.id : "") + ":" + [...e.parentElement.children].indexOf(e)); return p.join(">"); };
    const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    let n;
    while ((n = w.nextNode())) {
      const el = n.parentElement;
      if (!el || !el.getClientRects().length || getComputedStyle(el).visibility === "hidden") continue;
      let i = 0;
      for (const m of n.textContent.matchAll(/\d+/g)) out[key(el) + "/" + i++] = Number(m[0]);
    }
    return out;
  });
}

async function storedNumbers(page) {
  return page.evaluate(() => {
    const out = [];
    for (let i = 0; i < localStorage.length; i++) {
      const v = localStorage.getItem(localStorage.key(i)) || "";
      for (const m of v.matchAll(/\d+(\.\d+)?/g)) out.push(Number(m[0]));
    }
    return out;
  });
}

(async () => {
  try {
    // 1. layout, start, animation, score, game over, record, restart
    let s = await fresh();
    const box = await canvasBox(s.page);
    res.canvas = box;
    res.overflow = await Q.overflow(s.page);
    res.viewport = await s.page.evaluate(() => /width=device-width/.test(document.querySelector("meta[name=viewport]")?.content || ""));
    res.a11y = await Q.a11y(s.page);
    res.targets = await Q.tapTargets(s.page, 44);
    if (box) {
      const cx = box.x + box.w / 2, cy = box.y + box.h / 2;
      await tap(s, cx, cy);
      const n0 = await domNumbers(s.page);
      const a = await band(s.page, 0, 1);
      await run(s.page, 3000);
      const b = await band(s.page, 0, 1);
      res.animates = a !== b;
      const n1 = await domNumbers(s.page);
      const scoreKeys = Object.keys(n1).filter((k) => k in n0 && n1[k] > n0[k]);
      res.score_up = scoreKeys.length > 0;
      // play with no input until the game ends (two minutes of game time at most)
      let over = false, last = await band(s.page, 0, 1);
      for (let i = 0; i < 24 && !over; i++) {
        await run(s.page, 5000);
        const st = await storedNumbers(s.page);
        if (st.some((v) => v > 0)) over = true;
      }
      res.record_saved = (await storedNumbers(s.page)).some((v) => v > 0);
      const before = await domNumbers(s.page);
      // restart with a tap: the score shown resets and play resumes
      await tap(s, cx, cy);
      await run(s.page, 400);
      const after = await domNumbers(s.page);
      const restarted1 = await band(s.page, 0, 1);
      await run(s.page, 800);
      const restarted2 = await band(s.page, 0, 1);
      res.restart = restarted1 !== restarted2 && scoreKeys.some((k) => k in after && k in before && after[k] < before[k]);
      // the record survives a reload
      await s.page.reload({ waitUntil: "load" });
      await run(s.page, 300);
      res.record_kept = (await storedNumbers(s.page)).some((v) => v > 0);
      void last;
    }
    res.errors = s.errors.slice(0, 5);
    await s.browser.close();

    // 2. touch moves the player: same seed, hold left vs hold right, compare the bottom band
    const bottoms = [];
    for (const side of ["left", "right", "none"]) {
      s = await fresh();
      const b2 = await canvasBox(s.page);
      await tap(s, b2.x + b2.w / 2, b2.y + b2.h / 2);
      if (side !== "none") {
        const x = side === "left" ? b2.x + 20 : b2.x + b2.w - 20;
        await touch(s, "touchStart", x, b2.y + b2.h * 0.7);
        await run(s.page, 700);
        await touch(s, "touchEnd", x, b2.y + b2.h * 0.7);
      } else await run(s.page, 700);
      await run(s.page, 16);
      bottoms.push(await band(s.page, 0.8, 1));
      if (side === "left") res.scroll_after_touch = await s.page.evaluate(() => window.scrollY + document.scrollingElement.scrollTop);
      await s.browser.close();
    }
    res.touch_moves = bottoms[0] !== bottoms[1] && bottoms[0] !== bottoms[2];

    // 3. keyboard (desktop) moves the player too
    s = await fresh();
    let b3 = await canvasBox(s.page);
    await tap(s, b3.x + b3.w / 2, b3.y + b3.h / 2);
    await s.page.keyboard.down("ArrowLeft");
    await run(s.page, 700);
    await s.page.keyboard.up("ArrowLeft");
    await run(s.page, 16);
    res.keyboard = (await band(s.page, 0.8, 1)) !== bottoms[2];
    await s.browser.close();

    // 4. pause when the app goes to the background, and with a pause control
    s = await fresh();
    b3 = await canvasBox(s.page);
    await tap(s, b3.x + b3.w / 2, b3.y + b3.h / 2);
    await run(s.page, 1000);
    await s.page.evaluate(() => {
      Object.defineProperty(document, "hidden", { configurable: true, get: () => true });
      Object.defineProperty(document, "visibilityState", { configurable: true, get: () => "hidden" });
      document.dispatchEvent(new Event("visibilitychange"));
    });
    await run(s.page, 100);
    const p1 = [await band(s.page, 0, 1), JSON.stringify(await domNumbers(s.page))];
    await run(s.page, 2000);
    const p2 = [await band(s.page, 0, 1), JSON.stringify(await domNumbers(s.page))];
    res.pause_hidden = p1[0] === p2[0] && p1[1] === p2[1];
    await s.browser.close();

    s = await fresh();
    b3 = await canvasBox(s.page);
    await tap(s, b3.x + b3.w / 2, b3.y + b3.h / 2);
    await run(s.page, 1000);
    const btn = s.page.locator("button:visible, [role=button]:visible").filter({ hasText: /paus|❚|⏸|ll/i });
    const byLabel = s.page.locator("button[aria-label*=aus i]:visible, [role=button][aria-label*=aus i]:visible");
    const target = (await byLabel.count()) ? byLabel.first() : (await btn.count()) ? btn.first() : null;
    if (target) {
      await target.click();
      await run(s.page, 100);
      const q1 = JSON.stringify(await domNumbers(s.page));
      await run(s.page, 2000);
      res.pause_button = q1 === JSON.stringify(await domNumbers(s.page));
    } else res.pause_button = false;
    await s.browser.close();

    // 5. sharp on a 3x phone screen
    s = await fresh({ dpr: 3 });
    const b5 = await canvasBox(s.page);
    res.dpr = !!b5 && b5.bw >= b5.w * 2 - 1;
    await s.browser.close();
  } catch (e) {
    res.crash = String(e).slice(0, 300);
  }
  Q.out(res);
})();
