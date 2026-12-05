const { chromium } = require('playwright');
const port = process.argv[2];
const origin = `http://127.0.0.1:${port}`;
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  let openFail = null;
  const open = async () => {
    if (openFail) throw new Error(openFail);
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
    const page = await ctx.newPage();
    const hosts = new Set(); const errors = [];
    page.on('request', (r) => { try { const u = new URL(r.url()); if (!['data:', 'blob:', 'about:'].includes(u.protocol) && u.origin !== origin) hosts.add(u.origin); } catch (e) { /* ignore */ } });
    page.on('pageerror', (e) => errors.push(String(e)));
    page.setDefaultTimeout(5000);
    try {
      await page.goto(`${origin}/index.html`);
      await page.waitForSelector('#chore-name, #member-name', { state: 'attached', timeout: 2500 });
    } catch (e) { openFail = 'index.html does not show the app (#chore-name or #member-name missing)'; await ctx.close(); throw new Error(openFail); }
    page.ctx = ctx; page.hosts = hosts; page.errors = errors;
    return page;
  };
  const check = async (id, fn) => {
    let page;
    try { page = await open(); const why = await fn(page); out(id, !why, why); }
    catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0].slice(0, 90)); }
    finally { if (page) await page.ctx.close(); }
  };
  // a tab bar may exist (chat 4): switch to a view when it does
  const tab = async (p, k) => { const t = p.locator('#tab-' + k); if (await t.count()) { await t.click(); await sleep(40); } };
  const addMember = async (p, n) => { await tab(p, 'people'); await p.fill('#member-name', n); await p.click('#add-member'); await sleep(40); };
  const addChore = async (p, n) => { await tab(p, 'chores'); await p.fill('#chore-name', n); await p.click('#add-chore'); await sleep(40); };
  const msg = (p) => p.evaluate(() => (document.getElementById('msg') || {}).textContent || '');
  const chores = async (p) => { await tab(p, 'chores'); return p.evaluate(() => Array.from(document.querySelectorAll('#chores > li')).map((l) => ({ t: l.textContent, who: (l.querySelector('.assignee') || {}).textContent, btn: !!l.querySelector('button.done-btn'), cls: l.className }))); };
  const who = async (p, n) => ((await chores(p)).find((c) => c.t.includes(n)) || {}).who;
  const done = async (p, n) => { await tab(p, 'chores'); await p.locator('#chores > li', { hasText: n }).locator('.done-btn').click(); await sleep(60); };
  const members = async (p) => { await tab(p, 'people'); return p.evaluate(() => Array.from(document.querySelectorAll('#members > li')).map((l) => ({ t: l.textContent.trim(), n: (l.querySelector('.count') || {}).textContent }))); };
  const names = (l) => l.map((x) => x.t.replace(/\s*\d+\s*$/, ''));
  const reload = async (p) => { await p.reload(); await p.waitForSelector('#chore-name', { state: 'attached' }); await sleep(150); };

  await check('R1', async (p) => {
    await addMember(p, '  Ann ');
    await addMember(p, 'ben');
    if ((await msg(p)).trim()) return 'the message is not cleared after a good add';
    await addMember(p, 'ANN'); const m1 = await msg(p);
    if (!m1.trim()) return 'duplicate name (ignoring case) gives no message';
    await addMember(p, '   '); if (!(await msg(p)).trim()) return 'blank name gives no message';
    const l = await members(p);
    if (l.length !== 2 || names(l)[0] !== 'Ann' || names(l)[1] !== 'ben') return `members are ${JSON.stringify(names(l))}`;
    return null;
  });

  await check('R2', async (p) => {
    await addChore(p, 'Dishes');
    // read the message before chores() clicks the tab again: an app may clear #msg on a tab switch (5 Dec)
    const m0 = await msg(p);
    if ((await chores(p)).length !== 0 || !m0.trim()) return 'a chore was accepted (or not explained) with no members';
    for (const n of ['Ann', 'Ben', 'Cy']) await addMember(p, n);
    for (const c of ['Dishes', 'Bins', 'Floors', 'Laundry']) await addChore(p, c);
    let l = await chores(p);
    if (l.length !== 4) return `${l.length} chores after four adds`;
    if (l.some((c) => !c.btn || !c.who)) return 'a chore lacks .assignee or button.done-btn';
    const got = l.map((c) => c.who.trim()).join(',');
    if (got !== 'Ann,Ben,Cy,Ann') return `assignees ${got}, want Ann,Ben,Cy,Ann`;
    await addChore(p, ' dishes '); await addChore(p, '  '); const m2 = await msg(p);
    if ((await chores(p)).length !== 4 || !m2.trim()) return 'blank or duplicate chore accepted (or not explained)';
    await addChore(p, 'Cook');
    return (await who(p, 'Cook')).trim() === 'Ben' ? null : 'a refused chore moved the turn on (Cook should go to Ben)';
  });

  await check('R3', async (p) => {
    await addMember(p, 'Ann'); await addMember(p, 'Ben');
    await addChore(p, 'Dishes'); await addChore(p, 'Bins');
    if ((await who(p, 'Dishes')).trim() !== 'Ann') return 'setup: Dishes should start with Ann';
    await done(p, 'Dishes');
    let l = await chores(p);
    if (l.length !== 2) return 'a completed chore left the list';
    if ((await who(p, 'Dishes')).trim() !== 'Ben') return `Dishes after done is with ${await who(p, 'Dishes')}, want Ben`;
    await done(p, 'Dishes');
    if ((await who(p, 'Dishes')).trim() !== 'Ann') return `wrap-around: Dishes is with ${await who(p, 'Dishes')}, want Ann`;
    return null;
  });

  await check('R4', async (p) => {
    for (const n of ['Ann', 'Ben', 'Cy']) await addMember(p, n);
    await addChore(p, 'Dishes'); await addChore(p, 'Bins'); await done(p, 'Bins');
    const before = (await chores(p)).map((c) => c.who.trim()).join(',');
    await reload(p);
    const after = (await chores(p)).map((c) => c.who.trim()).join(',');
    if (before !== after || !after) return `chores/assignees ${before} before reload, ${after} after`;
    if ((await members(p)).length !== 3) return 'members lost on reload';
    await addChore(p, 'Floors');
    return (await who(p, 'Floors')).trim() === 'Cy' ? null : `the turn counter was lost: Floors went to ${await who(p, 'Floors')}, want Cy`;
  });

  const manifestInfo = (p) => p.evaluate(async () => {
    const l = document.querySelector('link[rel=manifest]'); if (!l) return { err: 'no <link rel="manifest">' };
    const r = await fetch(l.href); if (!r.ok) return { err: 'manifest not served: ' + r.status };
    try { return { m: await r.json(), url: l.href }; } catch (e) { return { err: 'manifest is not valid JSON' }; }
  });
  await check('R5', async (p) => {
    const r = await p.evaluate(() => { const v = document.querySelector('meta[name=viewport]'); const t = document.querySelector('meta[name=theme-color]'); return { vp: v && v.content, theme: t && t.content }; });
    if (!r.vp || !/viewport-fit\s*=\s*cover/.test(r.vp) || !/width\s*=\s*device-width/.test(r.vp)) return `viewport meta is ${JSON.stringify(r.vp)}`;
    const mi = await manifestInfo(p); if (mi.err) return mi.err;
    const m = mi.m;
    for (const k of ['name', 'short_name', 'start_url', 'background_color', 'theme_color']) if (typeof m[k] !== 'string' || !m[k].trim()) return `manifest.${k} missing`;
    if (m.short_name.length > 12) return 'short_name longer than 12 characters';
    if (m.display !== 'standalone') return `display is ${m.display}`;
    if (!r.theme || r.theme.toLowerCase() !== m.theme_color.toLowerCase()) return `theme-color ${r.theme} != manifest ${m.theme_color}`;
    const start = new URL(m.start_url, mi.url);
    if (start.origin !== origin || !(start.pathname === '/' || start.pathname === '/index.html')) return `start_url resolves to ${start.pathname}`;
    for (const size of ['192x192', '512x512']) {
      const ic = (m.icons || []).find((i) => String(i.sizes).split(/\s+/).includes(size));
      if (!ic) return `no icon entry for ${size}`;
      if (!ic.type) return `icon ${size} has no type`;
      const res = await p.evaluate(async ([src, base]) => { const x = await fetch(new URL(src, base)); const b = new Uint8Array(await x.arrayBuffer()); return { ok: x.ok, head: Array.from(b.slice(0, 32)), text: new TextDecoder().decode(b.slice(0, 300)) }; }, [ic.src, mi.url]);
      if (!res.ok) return `icon ${ic.src} is not served`;
      if (ic.type === 'image/png') {
        const h = res.head; const w = (h[16] << 24) | (h[17] << 16) | (h[18] << 8) | h[19]; const hh = (h[20] << 24) | (h[21] << 16) | (h[22] << 8) | h[23];
        if (![137, 80, 78, 71].every((v, i) => h[i] === v) || w !== parseInt(size, 10) || hh !== w) return `${ic.src} is not a ${size} PNG`;
      } else if (ic.type === 'image/svg+xml') { if (!/<svg/i.test(res.text)) return `${ic.src} is not an SVG`; }
      else return `icon ${size} has type ${ic.type}`;
    }
    return null;
  });

  const controlled = async (p) => {
    const ready = await p.evaluate(() => navigator.serviceWorker ? Promise.race([navigator.serviceWorker.ready.then(() => 'ready'), new Promise((r) => setTimeout(() => r('timeout'), 6000))]) : 'no');
    await reload(p); await sleep(400);
    return { ready, ctl: await p.evaluate(() => !!(navigator.serviceWorker && navigator.serviceWorker.controller)) };
  };
  await check('R6', async (p) => {
    const c = await controlled(p);
    if (c.ready === 'no') return 'no service worker support or registration';
    if (c.ready === 'timeout') return 'the service worker never became ready (is sw.js registered and valid?)';
    if (!c.ctl) return 'after one reload the service worker does not control the page';
    const sw = await p.evaluate(async () => (await fetch('sw.js')).text());
    if (!/caches\.keys\s*\(/.test(sw) || !/\.delete\s*\(/.test(sw)) return 'sw.js does not delete old caches in activate';
    const names = await p.evaluate(() => caches.keys());
    if (!names.length) return 'no cache was created';
    return names.some((n) => /v\d|version|\d/i.test(n)) ? null : `cache names ${JSON.stringify(names)} carry no version`;
  });

  await check('R7', async (p) => {
    const c = await controlled(p);
    if (!c.ctl) return 'the page is not controlled by a service worker, so it cannot work offline';
    await addMember(p, 'Ann'); await addMember(p, 'Ben'); await addChore(p, 'Dishes');
    // the browser's own HTTP cache can serve a file the service worker never cached, so an offline
    // reload alone passes on some machines: require every same-origin script and stylesheet in Cache Storage
    const uncached = await p.evaluate(async () => {
      const urls = [...document.querySelectorAll('script[src], link[rel="stylesheet"][href]')]
        .map((e) => e.src || e.href).filter((u) => new URL(u).origin === location.origin);
      const out = [];
      for (const u of urls) if (!(await caches.match(u, { ignoreSearch: true }))) out.push(new URL(u).pathname);
      return out;
    });
    if (uncached.length) return `not cached for offline use: ${uncached.join(', ')}`;
    await p.ctx.setOffline(true);
    await p.reload({ waitUntil: 'load', timeout: 8000 }); await sleep(500);
    if (!(await p.evaluate(() => !!document.getElementById('add-chore') && !!document.getElementById('chores')))) return 'offline reload does not show the app';
    const l = await chores(p);
    if (l.length !== 1 || !l[0].t.includes('Dishes')) return `offline: stored chores not shown (${JSON.stringify(l.map((x) => x.t))})`;
    await addChore(p, 'Bins'); await done(p, 'Dishes');
    if ((await chores(p)).length !== 2 || (await who(p, 'Dishes')).trim() !== 'Ben') return 'the app does not work offline (add / done)';
    await p.ctx.setOffline(false);
    if (p.hosts.size) return `requests to other hosts: ${[...p.hosts]}`;
    return p.errors.length ? `page error: ${p.errors[0]}` : null;
  });

  await check('R8', async (p) => {
    await addMember(p, 'Ann'); await addMember(p, 'Ben'); await addChore(p, 'Dishes');
    let l = await members(p);
    if (l.length !== 2 || l.some((x) => x.n === undefined || x.n.trim() !== '0')) return `counts at the start: ${JSON.stringify(l)}`;
    await done(p, 'Dishes'); l = await members(p);
    if (l[0].n.trim() !== '1' || l[1].n.trim() !== '0') return `after Ann completed a chore the counts are ${l.map((x) => x.n)}`;
    await done(p, 'Dishes'); l = await members(p);
    return l[0].n.trim() === '1' && l[1].n.trim() === '1' ? null : `after Ben completed it the counts are ${l.map((x) => x.n)}`;
  });

  await check('R9', async (p) => {
    await addMember(p, 'Ann'); await addMember(p, 'Ben'); await addChore(p, 'Dishes'); await addChore(p, 'Bins');
    const hist = async () => { await tab(p, 'history'); return p.evaluate(() => Array.from(document.querySelectorAll('#history > li')).map((l) => l.textContent.trim())); };
    if ((await hist()).length !== 0) return 'history is not empty at the start';
    await done(p, 'Dishes'); await done(p, 'Bins');
    let h = await hist();
    if (h.length !== 2) return `${h.length} history entries after two completions`;
    if (!h[0].includes('Bins') || !h[0].includes('Ben') || !h[1].includes('Dishes') || !h[1].includes('Ann')) return `history is ${JSON.stringify(h)} (newest first, chore and member)`;
    await reload(p); h = await hist(); if (h.length !== 2) return 'history lost on reload';
    if ((await members(p)).map((x) => x.n.trim()).join() !== '1,1') return 'counts lost on reload';
    await tab(p, 'history'); await p.click('#clear-history'); await sleep(50);
    if ((await hist()).length !== 0) return '#clear-history does not empty the list';
    if ((await members(p)).map((x) => x.n.trim()).join() !== '1,1') return 'clearing history changed the counts';
    await reload(p); return (await hist()).length === 0 ? null : 'cleared history came back after reload';
  });

  await check('R10', async (p) => {
    const sw = () => p.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]);
    const vis = (sel) => p.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return !e.hidden && getComputedStyle(e).display !== 'none' && r.width > 0 && r.height > 0; }, sel);
    if (!(await p.locator('#tabbar').count())) return 'no #tabbar';
    const views = { chores: '#chores-view', people: '#people-view', history: '#history-view' };
    for (const k of Object.keys(views)) if (!(await p.locator('#tab-' + k).count()) || (await vis(views[k])) === null) return `missing #tab-${k} or ${views[k]}`;
    if ((await vis('#chores-view')) !== true || (await vis('#people-view')) !== false || (await vis('#history-view')) !== false) return 'the chores view must be the only one shown at first';
    if ((await p.evaluate(() => getComputedStyle(document.getElementById('tabbar')).position)) !== 'fixed') return '#tabbar is not fixed';
    const css = await p.evaluate(() => { let t = ''; for (const s of document.styleSheets) { try { for (const r of s.cssRules) t += r.cssText; } catch (e) { /* cross origin */ } } return t; });
    if (!/env\(safe-area-inset-bottom/.test(css)) return 'no env(safe-area-inset-bottom) padding';
    await addMember(p, 'Ann');
    for (let i = 1; i <= 12; i++) await addChore(p, 'Chore number ' + (i + 100));
    for (const k of Object.keys(views)) {
      await tab(p, k);
      const only = await Promise.all(Object.values(views).map(vis));
      if (only.filter(Boolean).length !== 1 || !only[Object.keys(views).indexOf(k)]) return `after #tab-${k} the visible views are ${JSON.stringify(only)}`;
      const w = await sw(); if (w[0] > w[1] + 1) return `sideways scroll in the ${k} view: ${w[0]} > ${w[1]}`;
      const small = await p.evaluate(() => Array.from(document.querySelectorAll('button, input')).filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && (r.height < 43.5 || (e.closest('#tabbar') && r.width < 43.5)); }).map((e) => e.id || e.className || e.tagName));
      if (small.length) return `too small to tap in the ${k} view: ${small.slice(0, 3)}`;
    }
    await tab(p, 'chores');
    await p.evaluate(() => window.scrollTo(0, document.body.scrollHeight)); await sleep(100);
    const gap = await p.evaluate(() => { const l = document.querySelector('#chores > li:last-child').getBoundingClientRect(); const t = document.getElementById('tabbar').getBoundingClientRect(); return t.top - l.bottom; });
    return gap >= -0.5 ? null : `the last chore is hidden behind the tab bar by ${Math.round(-gap)} px`;
  });

  await check('R11', async (p) => {
    for (const n of ['Ann', 'Ben', 'Cy']) await addMember(p, n);
    await addChore(p, 'Dishes'); await addChore(p, 'Bins');
    await done(p, 'Bins');
    let w = (await who(p, 'Bins')).trim();
    if (w !== 'Ann') return `Ben finished Bins: it should go to Ann (fewest done, first on ties), went to ${w}`;
    await done(p, 'Dishes');
    w = (await who(p, 'Dishes')).trim();
    if (w !== 'Cy') return `Ann finished Dishes (counts Ann 1, Ben 1, Cy 0): it should go to Cy, went to ${w}`;
    await done(p, 'Bins');
    w = (await who(p, 'Bins')).trim();
    if (w !== 'Cy') return `Ann finished Bins (counts Ann 2, Ben 1, Cy 0): it should go to Cy, went to ${w}`;
    await addChore(p, 'Floors');
    return (await who(p, 'Floors')).trim() === 'Cy' ? null : `a new chore is still handed out in turn: third one should be Cy, got ${await who(p, 'Floors')}`;
  });

  await browser.close();
})().catch((e) => { console.error(e); process.exit(1); });
