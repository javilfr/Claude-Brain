// Asks the net first, always; what was seen once is there without it.
const KEEP = 'where-next';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const box = await caches.open(KEEP);
    try { const r = await fetch(e.request); if (r.ok) box.put(e.request, r.clone()); return r; } catch { return (await box.match(e.request, { ignoreSearch: true })) || Response.error(); }
  })());
});
