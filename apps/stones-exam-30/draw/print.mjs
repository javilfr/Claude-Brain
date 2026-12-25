// Prints the plates: node draw/print.mjs [what,what] [hour,hour] [scale] [folder] [season,season]. Without words: everything, at three pixels a point, into art/.
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'; import { execSync } from 'node:child_process';
const root = path.resolve(import.meta.dirname, '..');
const { chromium } = createRequire(import.meta.url)(path.join(execSync('npm root -g').toString().trim(), 'playwright'));
const [what = 'all', hours = 'all', k = '3', out = path.join(root, 'art'), seasons = 'summer,winter'] = process.argv.slice(2);
const H = hours === 'all' ? ['morning', 'day', 'evening', 'night'] : hours.split(',');
const jobs = []; const { STONES, plate } = await import('../src/lake.js');
for (const h of H) { for (const w of ['bank', 'back', 'beach', 'lilies', 'lilies2', 'front', 'map', 'mapwide']) for (const n of seasons.split(',')) if (what === 'all' || what.split(',').includes(w)) jobs.push([w, h, '', n]); if (what === 'all' || what.split(',').includes('stones')) for (const s of STONES) jobs.push(['stone', h, s.id]); }
const MIME = { '.js': 'text/javascript', '.html': 'text/html', '.woff2': 'font/woff2', '.css': 'text/css' };
const srv = http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { s.writeHead(e ? 404 : 200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); s.end(e ? '' : b); }); }).listen(0);
const b = await chromium.launch({ executablePath: process.env.CHROME || '/usr/bin/google-chrome', args: ['--no-sandbox'] });
fs.mkdirSync(out, { recursive: true });
const work = async () => { const p = await b.newPage(); p.on('pageerror', (e) => { console.error(String(e)); process.exitCode = 1; }); await p.goto(`http://localhost:${srv.address().port}/draw/page.html`); await p.waitForFunction('window.ready');
  for (let j; (j = jobs.shift()); ) { const [w, h, s, n] = j; const url = await p.evaluate(([w, h, s, k, n]) => { const c = w === 'stone' ? D.stone(s, h, k) : D[w](h, k, n === 'winter'); if (!c) return ''; const a = ['bank', 'beach', 'stone', 'lilies', 'lilies2', 'front'].includes(w); return c.toDataURL('image/webp', a ? 0.76 : 0.72); }, [w, h, s, Number(k), n]); const f = path.join(out, `${w === 'stone' ? `stone-${s}-${h}` : plate(w, h, n)}.webp`); fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64')); if (w !== 'stone') console.log(path.basename(f), Math.round(fs.statSync(f).size / 1024) + ' kB'); } await p.close(); };
if (what === 'all' || what.includes('icon')) { const p = await b.newPage(); await p.goto(`http://localhost:${srv.address().port}/draw/page.html`); await p.waitForFunction('window.ready'); for (const n of [180, 192, 512]) { const url = await p.evaluate((n) => D.icon(n).toDataURL('image/png'), n); fs.writeFileSync(path.join(out, `icon-${n}.png`), Buffer.from(url.split(',')[1], 'base64')); } }
await Promise.all([work(), work(), work()]); await b.close(); srv.close();
