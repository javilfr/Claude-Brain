// Works without a connection after the first visit. With one, the newest version wins; if the net is slow, the kept one is shown after 2.5 seconds.
const KEPT = 'stones-2';
const CORE = ['./', 'style.css', 'manifest.webmanifest', 'fonts/old-standard-tt-latin-400-normal.woff2', ...['game', 'physics', 'lake', 'water', 'figure', 'store', 'sound', 'map', 'moon'].map((n) => `src/${n}.js`)];
const HOURS = ['morning', 'day', 'evening', 'night'], PLATES = ['bank', 'back', 'beach', 'lilies', 'lilies2', 'map'], WIDE = ['front', 'mapwide'], STONES = ['slate', 'tile', 'granite', 'sandstone', 'serpentine', 'limestone', 'gneiss', 'jasper'];
// The same rule as seasonOf in src/lake.js; the unit test holds the two together.
const SOUTH = /^(Australia|Antarctica|America\/(Argentina|Santiago|Montevideo|Sao_Paulo|Asuncion|La_Paz|Lima)|Africa\/(Johannesburg|Maputo|Harare|Windhoek)|Pacific\/(Auckland|Fiji))/;
const seasonNow = () => { const m = new Date().getMonth(); let south = false; try { south = SOUTH.test(Intl.DateTimeFormat().resolvedOptions().timeZone); } catch { /* north */ } return (south ? m > 4 && m < 8 : m > 10 || m < 2) ? 'winter' : 'summer'; };
const plates = (names, season) => HOURS.flatMap((h) => names.map((n) => `art/${n}${season === 'winter' ? '-winter' : ''}-${h}.webp`));
const ART = [...plates(PLATES, seasonNow()), ...HOURS.flatMap((h) => STONES.map((s) => `art/stone-${s}-${h}.webp`))];
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil(caches.open(KEPT).then(async (c) => { await c.addAll(CORE); await Promise.allSettled(ART.map((a) => c.add(a))); })); });
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((all) => Promise.all(all.filter((k) => k !== KEPT).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
// Once the lake lies open, the rest follows quietly: on a wide screen its own plates, then the other season for the day it comes.
self.addEventListener('message', (e) => { if (!e.data?.rest) return; const now = seasonNow(), later = now === 'winter' ? 'summer' : 'winter'; e.waitUntil(caches.open(KEPT).then(async (c) => { for (const a of [...(e.data.desk ? plates(WIDE, now) : []), ...plates(PLATES, later), ...(e.data.desk ? plates(WIDE, later) : [])]) if (!(await c.match(a))) await c.add(a).catch(() => {}); })); });
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url); if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(KEPT), old = await c.match(e.request, { ignoreSearch: true });
    const fresh = fetch(e.request).then((r) => { if (r.ok) c.put(u.origin + u.pathname, r.clone()); return r; });
    if (!old) return fresh; fresh.catch(() => {});
    if (u.pathname.includes('/art/')) return old; // pictures: at once, renewed for the next time
    return Promise.race([fresh.catch(() => old), new Promise((ok) => setTimeout(ok, 2500, old))]);
  })());
});
