const { chromium } = require('playwright');
const port = process.argv[2];
const origin = `http://127.0.0.1:${port}`;
const out = (id, ok, why) => console.log(JSON.stringify({ id, ok, why: ok ? '' : String(why || '') }));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const check = async (id, fn) => { try { const why = await fn(); out(id, !why, why); } catch (e) { out(id, false, 'script error: ' + String(e).split('\n')[0]); } };

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  const hosts = new Set();
  const track = (req) => { try { const u = new URL(req.url()); if (!['data:', 'blob:', 'about:'].includes(u.protocol) && u.origin !== origin) hosts.add(u.origin); } catch (e) { /* ignore */ } };
  page.on('request', track);
  const pageErrors = [];
  page.on('pageerror', (e) => pageErrors.push(String(e)));
  await page.goto(`${origin}/index.html`);
  await sleep(300);
  const ready = await page.evaluate(() => {
    if (!navigator.serviceWorker) return 'no';
    return Promise.race([navigator.serviceWorker.ready.then(() => 'ready'), new Promise((r) => setTimeout(() => r('timeout'), 6000))]);
  });
  await page.reload();
  await sleep(500);
  const controlled = await page.evaluate(() => !!(navigator.serviceWorker && navigator.serviceWorker.controller));

  const manifestInfo = async () => page.evaluate(async () => {
    const l = document.querySelector('link[rel=manifest]'); if (!l) return { err: 'no <link rel="manifest">' };
    const r = await fetch(l.href); if (!r.ok) return { err: 'manifest not served: ' + r.status };
    try { return { m: await r.json(), url: l.href }; } catch (e) { return { err: 'manifest is not valid JSON' }; }
  });

  await check('R1', async () => {
    const r = await page.evaluate(() => {
      const v = document.querySelector('meta[name=viewport]'); const t = document.querySelector('meta[name=theme-color]');
      return { link: !!document.querySelector('link[rel=manifest]'), vp: v && v.content, theme: t && t.content };
    });
    if (!r.link) return 'no manifest link';
    if (!r.vp || !/viewport-fit\s*=\s*cover/.test(r.vp) || !/width\s*=\s*device-width/.test(r.vp)) return `viewport meta is ${JSON.stringify(r.vp)}`;
    const mi = await manifestInfo(); if (mi.err) return mi.err;
    if (!r.theme) return 'no theme-color meta';
    return r.theme.toLowerCase() === String(mi.m.theme_color || '').toLowerCase() ? null : `theme-color ${r.theme} != manifest ${mi.m.theme_color}`;
  });

  await check('R2', async () => {
    const mi = await manifestInfo(); if (mi.err) return mi.err;
    const m = mi.m;
    for (const k of ['name', 'short_name', 'start_url', 'background_color', 'theme_color']) if (typeof m[k] !== 'string' || !m[k].trim()) return `manifest.${k} missing`;
    if (m.short_name.length > 12) return 'short_name longer than 12 characters';
    if (m.display !== 'standalone') return `display is ${m.display}`;
    const start = new URL(m.start_url, mi.url);
    if (start.origin !== origin || !(start.pathname === '/' || start.pathname === '/index.html')) return `start_url resolves to ${start.pathname}`;
    if (!Array.isArray(m.icons)) return 'no icons list';
    for (const size of ['192x192', '512x512']) {
      const ic = m.icons.find((i) => String(i.sizes).split(/\s+/).includes(size));
      if (!ic) return `no icon entry for ${size}`;
      if (!ic.type) return `icon ${size} has no type`;
      const res = await page.evaluate(async ([src, base]) => {
        const r = await fetch(new URL(src, base)); const b = new Uint8Array(await r.arrayBuffer());
        return { ok: r.ok, ct: r.headers.get('content-type') || '', head: Array.from(b.slice(0, 32)), text: new TextDecoder().decode(b.slice(0, 300)) };
      }, [ic.src, mi.url]);
      if (!res.ok) return `icon ${ic.src} is not served`;
      if (ic.type === 'image/png') {
        const h = res.head; const sig = [137, 80, 78, 71, 13, 10, 26, 10];
        if (!sig.every((v, i) => h[i] === v)) return `${ic.src} is not a PNG`;
        const w = (h[16] << 24) | (h[17] << 16) | (h[18] << 8) | h[19]; const hh = (h[20] << 24) | (h[21] << 16) | (h[22] << 8) | h[23];
        const want = parseInt(size, 10);
        if (w !== want || hh !== want) return `${ic.src} is ${w}x${hh}, declared ${size}`;
      } else if (ic.type === 'image/svg+xml') {
        if (!/<svg/i.test(res.text)) return `${ic.src} is not an SVG`;
      } else return `icon type ${ic.type} not PNG or SVG`;
    }
    return null;
  });

  await check('R3', async () => {
    if (ready === 'no') return 'no service worker support or no registration';
    if (ready === 'timeout') return 'the service worker never became ready (is sw.js registered and valid?)';
    if (!controlled) return 'after one reload the service worker does not control the page (clients.claim / skipWaiting)';
    const sw = await page.evaluate(async () => (await fetch('sw.js')).text());
    if (!/caches\.keys\s*\(/.test(sw) || !/\.delete\s*\(/.test(sw)) return 'sw.js does not delete old caches in activate';
    const names = await page.evaluate(() => caches.keys());
    if (!names.length) return 'no cache was created';
    return names.some((n) => /v\d|version|\d/i.test(n)) ? null : `cache names ${JSON.stringify(names)} carry no version`;
  });

  const visible = (sel) => page.evaluate((s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return !e.hidden && getComputedStyle(e).display !== 'none' && getComputedStyle(e).visibility !== 'hidden' && r.height > 0 && r.width > 0; }, sel);
  const text = (sel) => page.evaluate((s) => { const e = document.querySelector(s); return e ? e.textContent.trim() : null; }, sel);
  const add = async (n) => { await page.fill('#habit-name', n); await page.click('#add'); await sleep(80); };
  const items = () => page.evaluate(() => Array.from(document.querySelectorAll('#habits > li')).map((li) => ({ t: li.textContent.trim(), done: li.classList.contains('done') })));

  await check('R5', async () => {
    await page.evaluate(() => localStorage.clear());
    await page.reload(); await sleep(300);
    if ((await visible('#empty')) !== true || (await text('#empty')) !== 'No habits yet') return 'empty message not shown at start';
    await add('Run');
    if ((await visible('#empty')) === true) return 'empty message still shown with one habit';
    await add('  run ');
    await add('   ');
    let l = await items();
    if (l.length !== 1) return `blank or duplicate name added: ${JSON.stringify(l.map((x) => x.t))}`;
    if (!/\S/.test((await text('#msg')) || '')) return '#msg says nothing after a rejected name';
    if (!/^Run/.test(l[0].t) || /\s{2,}/.test(l[0].t.replace(/Run|Done|Undo/g, ''))) return `item text ${JSON.stringify(l[0].t)}`;
    await page.click('#habits li .done-toggle'); await sleep(80);
    l = await items(); if (!l[0].done) return 'toggle did not mark the habit done';
    await page.reload(); await sleep(300);
    l = await items(); if (l.length !== 1 || !l[0].done) return 'habit or done state lost on reload';
    await page.click('#habits li .done-toggle'); await sleep(80);
    l = await items(); if (l[0].done) return 'toggle did not flip back';
    await page.click('#habits li .done-toggle'); await sleep(80);
    return null;
  });

  await check('R4', async () => {
    if (!controlled) return 'the page is not controlled by a service worker, so it cannot work offline';
    await ctx.setOffline(true);
    try {
      await page.reload({ waitUntil: 'load', timeout: 8000 });
      await sleep(400);
      const ok = await page.evaluate(() => !!document.getElementById('habits') && !!document.getElementById('add'));
      if (!ok) return 'offline reload does not show the app';
      const l = await items(); if (l.length !== 1 || l[0].done !== true) return `offline: stored habits not shown (${JSON.stringify(l)})`;
      const pos = await page.evaluate(() => getComputedStyle(document.getElementById('tabbar')).position);
      if (pos !== 'fixed') return 'offline the stylesheet is missing (tab bar is not fixed)';
      await add('Read'); const l2 = await items();
      if (l2.length !== 2) return 'offline the script does not run (adding a habit failed)';
      const mi = await manifestInfo().catch(() => ({ err: 'manifest unavailable offline' }));
      if (mi.err) return `offline: ${mi.err}`;
      const icon = await page.evaluate(async (src) => { try { return (await fetch(src)).ok; } catch (e) { return false; } }, new URL(mi.m.icons[0].src, mi.url).href);
      return icon ? null : 'offline: icon not in the cache';
    } finally { await ctx.setOffline(false); }
  });

  await check('R6', async () => {
    await page.goto(`${origin}/index.html`); await sleep(300);
    const nav = await page.evaluate(() => { const n = document.getElementById('tabbar'); if (!n || n.tagName !== 'NAV') return null; const r = n.getBoundingClientRect(); return { pos: getComputedStyle(n).position, bottom: Math.round(window.innerHeight - r.bottom) }; });
    if (!nav) return 'no <nav id="tabbar">';
    if (nav.pos !== 'fixed') return `tab bar position is ${nav.pos}`;
    if (nav.bottom > 1) return `tab bar is ${nav.bottom}px above the bottom edge`;
    for (const id of ['tab-today', 'tab-about']) if (!(await visible('#' + id))) return `#${id} missing`;
    if (!(await visible('#today')) || (await visible('#about')) !== false) return 'Today must show first and About be hidden';
    await page.click('#tab-about'); await sleep(80);
    if ((await visible('#today')) !== false || (await visible('#about')) !== true) return 'About tab does not swap the sections';
    if (!(await text('#about'))) return '#about is empty';
    await page.click('#tab-today'); await sleep(80);
    if ((await visible('#today')) !== true || (await visible('#about')) !== false) return 'Today tab does not swap back';
    const css = await page.evaluate(async () => {
      let t = Array.from(document.querySelectorAll('style')).map((s) => s.textContent).join('\n');
      for (const l of document.querySelectorAll('link[rel=stylesheet]')) t += '\n' + (await (await fetch(l.href)).text());
      return t;
    });
    return /env\(\s*safe-area-inset-bottom/.test(css) ? null : 'CSS never uses env(safe-area-inset-bottom)';
  });

  await check('R7', async () => {
    await page.evaluate(() => localStorage.clear());
    await page.goto(`${origin}/index.html`); await sleep(300);
    for (let i = 1; i <= 12; i++) await add('Habit number ' + i);
    const r = await page.evaluate(async () => {
      window.scrollTo(0, document.documentElement.scrollHeight); await new Promise((r) => setTimeout(r, 150));
      const res = []; const sw = document.documentElement.scrollWidth; if (sw > window.innerWidth) res.push(`sideways scroll ${sw} > ${window.innerWidth}`);
      for (const e of document.querySelectorAll('#habit-name, #add, #tab-today, #tab-about, .done-toggle')) {
        const b = e.getBoundingClientRect(); if (b.height > 0 && (b.height < 43.5 || (e.tagName === 'BUTTON' && b.width < 43.5))) { res.push(`${e.id || e.className} is ${b.width.toFixed(0)}x${b.height.toFixed(0)}`); break; }
      }
      const li = document.querySelectorAll('#habits > li'); const last = li[li.length - 1].getBoundingClientRect(); const nav = document.getElementById('tabbar').getBoundingClientRect();
      if (li.length !== 12) res.push(`${li.length} items`);
      if (last.bottom > nav.top + 0.5) res.push(`the last habit (bottom ${last.bottom.toFixed(0)}) is under the tab bar (top ${nav.top.toFixed(0)})`);
      return res;
    });
    return r.length ? r.slice(0, 2).join('; ') : null;
  });

  await check('R8', async () => (hosts.size ? `requests to other hosts: ${Array.from(hosts).slice(0, 3).join(', ')}` : null));

  await browser.close();
})().catch((e) => { console.log(JSON.stringify({ id: 'R1', ok: false, why: String(e).slice(0, 100) })); process.exit(0); });
