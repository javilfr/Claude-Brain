// node build.mjs: everything the phone needs into dist/, and a list of it, so that the game opens without a net and takes a new version by itself.
import fs from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
const here = path.dirname(new URL(import.meta.url).pathname), out = path.join(here, 'dist');
fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out);
for (const f of ['index.html', 'style.css', 'main.js', 'scene.js', 'throw.js', 'world.js', 'best.js', 'say.js', 'sound.js', 'font', 'img']) fs.cpSync(path.join(here, f), path.join(out, f), { recursive: true });
fs.writeFileSync(path.join(out, 'manifest.webmanifest'), JSON.stringify({ name: 'Stones', short_name: 'Stones', start_url: './', scope: './', display: 'standalone', orientation: 'portrait', background_color: '#8abbc2', theme_color: '#8abbc2', icons: [192, 512].map((s) => ({ src: `img/icon-${s}.png`, sizes: `${s}x${s}`, type: 'image/png', purpose: 'any maskable' })) }));
const all = fs.readdirSync(out, { recursive: true }).filter((f) => fs.statSync(path.join(out, f)).isFile()).sort();
const h = createHash('sha256'); for (const f of all) h.update(f).update(fs.readFileSync(path.join(out, f)));
const core = all.filter((f) => !/\.webp$|desk/.test(f)); // a phone reads avif; the rest is kept once it has been asked for
fs.writeFileSync(path.join(out, 'sw.js'), `const V = 'stones-${h.digest('hex').slice(0, 12)}', FILES = ${JSON.stringify(['./', ...core])};
self.addEventListener('install', (e) => e.waitUntil(caches.open(V).then((c) => c.addAll(FILES)).then(() => self.skipWaiting())));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((n) => n.startsWith('stones-') && n !== V).map((n) => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(V).then(async (c) => (await c.match(e.request, { ignoreSearch: true })) || fetch(e.request).then((r) => { if (r.ok) c.put(e.request, r.clone()); return r; })));
});
`);
const bytes = (l) => (l.reduce((s, f) => s + fs.statSync(path.join(out, f)).size, 0) / 1e6).toFixed(1);
console.log(`${all.length} files, ${bytes(all)} MB; kept on the phone ${bytes(core)} MB`);
