// The net first, always; what was seen before when there is none.
const KEEP = 'nora-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request, { cache: 'no-cache' }).then((r) => { if (r.ok) { const c = r.clone(); caches.open(KEEP).then((k) => k.put(e.request, c)); } return r; }).catch(() => caches.match(e.request).then((r) => r || Response.error())));
});
