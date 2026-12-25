// The same photographs of every build, whatever its design: photo.js <folder of the build> <out folder> <words to open, comma separated>
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const [root, out, open] = [process.argv[2], process.argv[3], (process.argv[4] || '').split(',').filter(Boolean)];
const T = { html: 'text/html', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf', webmanifest: 'application/manifest+json' };
const base = ['.', 'dist', 'public', 'docs', 'app', 'site', 'www', 'src'].map((d) => path.join(root, d)).find((d) => fs.existsSync(path.join(d, 'index.html')));
if (!base) { console.log(JSON.stringify({ error: 'no index.html' })); process.exit(0); }
fs.mkdirSync(out, { recursive: true });
const server = http.createServer((q, r) => {
  let f = path.join(base, decodeURIComponent(q.url.split('?')[0])); if (fs.existsSync(f) && fs.statSync(f).isDirectory()) f = path.join(f, 'index.html');
  if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': T[path.extname(f).slice(1)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
server.listen(0, async () => {
  const url = `http://127.0.0.1:${server.address().port}/`, b = await chromium.launch(), log = { base, errors: [], shots: [] };
  async function visit(name, view, scheme, more, touch) {
    const c = await b.newContext({ viewport: view, deviceScaleFactor: 2, colorScheme: scheme, hasTouch: touch, isMobile: touch, locale: 'en-US' }), p = await c.newPage();
    p.on('pageerror', (e) => log.errors.push(String(e).slice(0, 160)));
    await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(1200);
    const shot = async (n) => { await p.screenshot({ path: path.join(out, `${n}.png`) }); log.shots.push(n); };
    await shot(`${name}-1`);
    const tall = await p.evaluate(() => document.documentElement.scrollHeight); log[`${name}_height`] = tall; log[`${name}_wide`] = await p.evaluate(() => document.documentElement.scrollWidth);
    for (let i = 1; i < more && i * view.height < tall; i += 1) { await p.evaluate((y) => window.scrollTo(0, y), i * view.height); await p.waitForTimeout(500); await shot(`${name}-${i + 1}`); }
    if (name === 'phone') for (const [i, w] of open.entries()) {
      try {
        await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(700);
        const hit = p.getByText(w, { exact: false }).filter({ visible: true }).first();
        await hit.scrollIntoViewIfNeeded({ timeout: 3000 }); await hit.click({ timeout: 3000 }).catch(() => hit.click({ timeout: 3000, force: true })); await p.waitForTimeout(1000); await p.evaluate(() => 0);
        await shot(`page${i + 1}-1`); await p.mouse.move(200, 400); await p.mouse.wheel(0, view.height * 0.85); await p.waitForTimeout(600); await shot(`page${i + 1}-2`);
      } catch (e) { log.errors.push(`could not open ${w}: ${String(e).split('\n')[0].slice(0, 120)}`); }
    }
    await c.close();
  }
  await visit('phone', { width: 390, height: 844 }, 'light', 4, true);
  await visit('dark', { width: 390, height: 844 }, 'dark', 1, true);
  await visit('desk', { width: 1440, height: 900 }, 'light', 1, false);
  await b.close(); server.close(); console.log(JSON.stringify(log));
});
