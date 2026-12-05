// Browser checks for kits/gates/gate.py. Usage: node browser.js <game3d|pwa|smoke> <url>
// Prints one JSON line per check: {"id","ok","why"}.
let chromium;
try { ({ chromium } = require('playwright')); } catch (e) {
  console.log(JSON.stringify({ id: '_skip', ok: true, why: 'playwright not installed' })); process.exit(0);
}
const [mode, url] = process.argv.slice(2);
const out = (id, ok, why = '') => console.log(JSON.stringify({ id, ok: !!ok, why: String(why).slice(0, 160) }));
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const browser = await chromium.launch();
  try {
    const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: mode === 'game3d' });
    const page = await ctx.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    const resp = await page.goto(url, { waitUntil: 'load' });
    await sleep(500);
    out('load', resp && resp.ok(), resp ? 'HTTP ' + resp.status() : 'no response');
    if (mode === 'smoke') { out('console', errors.length === 0, errors.join(' | ')); return; }

    if (mode === 'game3d') {
      const width = await page.evaluate(() => document.documentElement.scrollWidth);
      out('fits390', width <= 390, 'page is ' + width + ' px wide');
      const snap = () => page.evaluate(() => {
        const s = window.gameState ? JSON.parse(JSON.stringify(window.gameState)) : null;
        const c = document.querySelector('canvas');
        let pix = null; try { pix = c && c.toDataURL().slice(-200); } catch (e) {}
        return { s, pix };
      });
      const core = x => { if (!x.s) return null; const o = { ...x.s }; for (const k of ['frame', 'frames', 't', 'time']) delete o[k]; return JSON.stringify(o); };
      const a = await snap(); await sleep(700); const b = await snap();
      const frameA = a.s && (a.s.frame ?? a.s.frames), frameB = b.s && (b.s.frame ?? b.s.frames);
      out('loop', (frameB > frameA) || (a.pix && a.pix !== b.pix), frameA != null ? `frame ${frameA} -> ${frameB}` : 'no window.gameState.frame and canvas did not change');
      if (!a.s) out('state', false, 'window.gameState is missing, so input cannot be checked');
      const k0 = core(await snap());
      for (const key of ['ArrowRight', 'ArrowUp', 'Space']) await page.keyboard.press(key);
      await sleep(200); const k1 = core(await snap());
      out('key', k0 && k0 !== k1, 'keys ArrowRight/ArrowUp/Space did not change gameState');
      await page.touchscreen.tap(195, 500); await sleep(200); const t1 = core(await snap());
      out('tap', k1 && k1 !== t1, 'a tap did not change gameState');
      const saved = await page.evaluate(() => { const k = Object.keys(localStorage).find(k => /best|high/i.test(k)); return k ? [k, localStorage.getItem(k)] : null; });
      if (!saved) { out('best', false, 'no localStorage key with best/high after playing'); }
      else {
        await page.reload({ waitUntil: 'load' }); await sleep(300);
        const after = await page.evaluate(k => [localStorage.getItem(k), window.gameState && window.gameState.best], saved[0]);
        const ok = after[0] === saved[1] && (after[1] == null || String(after[1]) === String(saved[1]));
        out('best', ok, `best ${saved[1]} became ${after[0]} / gameState.best ${after[1]}`);
      }
      out('console', errors.length === 0, errors.join(' | '));
      return;
    }

    if (mode === 'pwa') {
      const reg = await page.evaluate(async () => {
        if (!('serviceWorker' in navigator)) return 'no serviceWorker API';
        const t = new Promise(r => setTimeout(() => r('timeout'), 6000));
        return Promise.race([navigator.serviceWorker.ready.then(() => 'ok'), t]);
      });
      out('sw', reg === 'ok', 'service worker did not register: ' + reg);
      out('console', errors.length === 0, errors.join(' | '));
      await page.reload({ waitUntil: 'load' }); await sleep(500);
      await ctx.setOffline(true);
      let okOff = false, why = '';
      try {
        const r = await page.reload({ waitUntil: 'load' });
        const txt = await page.evaluate(() => document.body ? document.body.innerText.trim() : '');
        okOff = !!r && r.ok() && txt.length > 0; why = r ? 'HTTP ' + r.status() + ', text ' + txt.length : 'no response';
      } catch (e) { why = e.message.split('\n')[0]; }
      out('offline', okOff, 'page does not load offline: ' + why);
    }
  } catch (e) { out('_crash', false, e.message); }
  finally { await browser.close(); }
})();
