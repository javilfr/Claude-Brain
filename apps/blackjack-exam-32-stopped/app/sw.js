// Works without a net, and never shows an old version while there is one: the net is asked first, the last answer is kept.
const KEEP = 'third-base-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((all) => Promise.all(all.filter((k) => k !== KEEP).map((k) => caches.delete(k)))).then(() => self.clients.claim())));
self.addEventListener('fetch', (e) => {
  const u = new URL(e.request.url);
  if (e.request.method !== 'GET' || u.origin !== location.origin) return;
  const key = u.pathname.replace(/index\.html$/, '');
  e.respondWith((async () => {
    const store = await caches.open(KEEP);
    const net = fetch(e.request).then((r) => { if (r.ok) store.put(key, r.clone()); return r; });
    const had = await store.match(key);
    if (!had) return net;
    return Promise.race([net.catch(() => had), new Promise((ok) => { setTimeout(() => ok(had), 2500); })]); // a net that hangs does not keep him waiting
  })());
});
// after the first visit everything is fetched once, so that it opens on the plane too
self.addEventListener('message', (e) => { if (Array.isArray(e.data)) e.waitUntil(caches.open(KEEP).then((c) => Promise.all(e.data.map(async (f) => { if (!(await c.match(new URL(f, location).pathname))) await c.add(new Request(f)).catch(() => {}); })))); });
