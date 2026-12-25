// get.js <places.json> <out dir>: the finished tiles of OpenFreeMap round each place, as metres from its middle (x east, y south)
const fs = require('fs'), path = require('path'), { execFileSync } = require('child_process');
const LOOK = process.env.LOOK, { tile } = require(path.join(LOOK, 'town-tiles.js'));
const P = JSON.parse(fs.readFileSync(process.argv[2])), out = process.argv[3], keep = path.join(out, 'tiles'); fs.mkdirSync(keep, { recursive: true });
const tpl = JSON.parse(execFileSync('curl', ['-s', '-m', '60', '-A', 'town-drawing-tool', 'https://tiles.openfreemap.org/planet'])).tiles[0];
const ask = [], jobs = {};
for (const [id, [la, lo, w]] of Object.entries(P)) {
  const n = 2 ** 14, X = (lo + 180) / 360 * n, Y = (1 - Math.asinh(Math.tan(la * Math.PI / 180)) / Math.PI) / 2 * n, m = 40075017 * Math.cos(la * Math.PI / 180) / n, a = w / 2 / m * 1.06, b = a * 1.19, t = [];
  for (let x = Math.floor(X - a); x <= Math.floor(X + a); x += 1) for (let y = Math.floor(Y - b); y <= Math.floor(Y + b); y += 1) { const f = path.join(keep, `${x}-${y}.pbf`); t.push([x, y, f]); if (!fs.existsSync(f) && !ask.includes(f)) ask.push('-o', f, tpl.replace('{z}', 14).replace('{x}', x).replace('{y}', y)); }
  jobs[id] = { X, Y, m, t };
}
if (ask.length) execFileSync('curl', ['-Z', '--parallel-max', '6', '-f', '-s', '-m', '120', '-A', 'town-drawing-tool', ...ask], { stdio: 'inherit' });
for (const [id, j] of Object.entries(jobs)) {
  const o = [];
  for (const [x, y, f] of j.t) {
    if (!fs.existsSync(f)) { console.log('missing', f); continue; } const L = tile(fs.readFileSync(f)), box = [(x - j.X) * j.m, (y - j.Y) * j.m, (x + 1 - j.X) * j.m, (y + 1 - j.Y) * j.m], l = {};
    for (const n of ['water', 'waterway', 'landcover', 'landuse', 'park', 'building', 'transportation', 'poi']) l[n] = (L[n] || []).map((q) => ({ k: q.kind, t: q.t, g: q.g.map((g) => g.map((p) => [+(((x + p[0] / 4096) - j.X) * j.m).toFixed(2), +(((y + p[1] / 4096) - j.Y) * j.m).toFixed(2)])) }));
    o.push({ box, l });
  }
  fs.writeFileSync(path.join(out, `${id}.json`), JSON.stringify(o)); console.log(id, o.length, o.reduce((s, q) => s + q.l.building.length, 0));
}
