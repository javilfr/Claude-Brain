// Brings the pictures of the studio into the app: node tools/join.mjs <folder of the table> [<folder with card/ ten/ signals/> [card,ten]]
import { execFileSync as run } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
const [one, two, only] = process.argv.slice(2), root = path.resolve(import.meta.dirname, '..');
const LOOK = process.env.LOOK || path.resolve(root, '../Claude-Brain/kits/look');
const scene = (from, name) => { console.log(name + '\n' + run('python3', [LOOK + '/scene.py', from, '--to', `${root}/img/${name}`], { encoding: 'utf8' })); };
if (one) {
  fs.rmSync(`${root}/img/table`, { recursive: true, force: true }); scene(one, 'table');
  const at = `${root}/img/table/scene.json`, sc = JSON.parse(fs.readFileSync(at));
  for (const [n, w] of Object.entries(sc.words)) { if (n === 'say') Object.assign(w, { size: 15.5, lead: 1.27 }); if (n === 'say' && w.desk) w.desk[3] = 22; else if (w.desksize && w.desk) w.desk[3] = w.desksize; if (n === "count") Object.assign(w, { small: true, size: 10.2 }); }
  for (const f of ['phone', 'desk']) if (sc[f]?.pieces.chart) { sc[f].pieces.chart.over = 5; sc[f].pieces.bet.over = 6; }
  fs.copyFileSync(one + '/waiting.json', `${root}/data/waiting.json`);
  fs.writeFileSync(at, JSON.stringify(sc));
  const p = JSON.parse(fs.readFileSync(one + '/place.json'));
  run('python3', ['-c', `
from PIL import Image
import os, sys
one, root = sys.argv[1:]
for f in ('red', 'red-desk'):
    if os.path.exists(f'{one}/{f}.png'): Image.open(f'{one}/{f}.png').save(f'{root}/img/{f}.webp', quality=86, method=6)
`, one, root]);
  fs.writeFileSync(`${root}/data/place.json`, JSON.stringify(p, null, 1));
}
for (const v of only ? only.split(',') : ['card', 'ten', 'signals']) if (two && fs.existsSync(`${two}/${v}/phone.png`)) {
  fs.rmSync(`${root}/img/${v}`, { recursive: true, force: true }); scene(`${two}/${v}`, v);
  const at = `${root}/img/${v}/scene.json`, sc = JSON.parse(fs.readFileSync(at)); // the way back stands at the top, the way on at the foot: both have to be reached
  if (!fs.existsSync(`${two}/${v}/desk.png`)) delete sc.desk; // still being drawn
  if (v === 'card' && sc.words.next.phone) sc.words.next.phone[1] = sc.words.deal.phone[1];
  if (v === 'card' && sc.words.head.desk) sc.words.head.desk[3] = 27;
  if (v === 'signals') sc.words.sources = { ...sc.words.prev, phone: [250, sc.words.prev.phone[1], 120, 15], desk: [560, sc.words.prev.desk[1], 180, 15], align: 'right' };
  if (sc.phone) sc.phone.keep = [6, sc.phone.size[1] - 30];
  fs.writeFileSync(at, JSON.stringify(sc));
  if (fs.existsSync(`${two}/${v}/cells.json`)) fs.copyFileSync(`${two}/${v}/cells.json`, `${root}/img/${v}/cells.json`);
}
const all = []; const walk = (d) => { for (const f of fs.readdirSync(path.join(root, d))) { const p = path.join(d, f); if (fs.statSync(path.join(root, p)).isDirectory()) walk(p); else if (!/\.webp$/.test(f) || !fs.existsSync(path.join(root, p.replace(/webp$/, 'avif')))) all.push(p); } };
for (const d of ['js', 'data', 'fonts', 'img']) walk(d);
fs.writeFileSync(root + '/files.json', JSON.stringify(['./', 'app.css', 'credits.html', 'manifest.webmanifest', ...all]));
