// node steak.js <folder> <out> <small|without>: the same moments of both steak timers, by a clock that is turned forward
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [dir, out, kind] = process.argv.slice(2);
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.json': 'application/json', '.webmanifest': 'application/json' };
const srv = http.createServer((q, r) => { let p = path.join(dir, decodeURIComponent(q.url.split('?')[0])); if (p.endsWith('/')) p += 'index.html'; fs.readFile(p, (e, b) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': TYPES[path.extname(p)] || 'application/octet-stream' }); r.end(b); } }); });
(async () => {
  fs.mkdirSync(out, { recursive: true });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const url = `http://127.0.0.1:${srv.address().port}/`;
  const b = await chromium.launch();
  const errors = [];
  const run = async (name, { wide, dark, steps }) => {
    const c = await b.newContext({ viewport: wide ? { width: 1440, height: 900 } : { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: !wide, hasTouch: !wide, colorScheme: dark ? 'dark' : 'light', timezoneId: 'America/New_York', locale: 'en-US' });
    const p = await c.newPage(); p.on('pageerror', (e) => errors.push(`${name}: ${e.message}`));
    await p.clock.install({ time: new Date('2026-12-26T18:40:00-05:00') });
    await p.goto(url); await p.waitForTimeout(500); await p.clock.runFor(1500);
    for (const s of steps) {
      if (s.tap) await (wide ? p.click(s.tap) : p.tap(s.tap));
      if (s.on) await p.clock.runFor(s.on * 1000);
      await p.waitForTimeout(120);
      if (s.shot) await p.screenshot({ path: path.join(out, `${s.shot}.png`) });
    }
    await c.close();
  };
  // 4 cm (or 1½ in) and medium rare in both
  const pick = kind === 'small' ? [{ tap: 'button.thick[data-thick="2"]', on: 1 }, { tap: 'button.like[data-like="1"]', on: 1 }] : [{ tap: '#more', on: 1 }, { tap: '#done button[data-i="1"]', on: 1 }];
  const go = kind === 'small' ? '#go' : '#start';
  await run('phone', { steps: [{ on: 1, shot: 'phone-1' }, ...pick, { on: 1, shot: 'more-1' }, { tap: go, on: 70, shot: 'more-2' }, { on: 1200, shot: 'later' }] });
  const at = async (secs) => run('turn', { steps: [...pick, { tap: go, on: secs, shot: `t-${secs}` }] });
  for (const s of (process.argv[5] || '').split(',').filter(Boolean)) await at(+s);
  await run('dark', { dark: true, steps: [...pick, { tap: go, on: 70, shot: 'dark-1' }] });
  await run('desk', { wide: true, steps: [{ on: 1, shot: 'desk-1' }, ...pick, { tap: go, on: 70, shot: 'desk-2' }] });
  await b.close(); srv.close(); console.log(kind, JSON.stringify({ errors, shots: fs.readdirSync(out) }));
})().catch((e) => { console.error(e); process.exit(1); });
