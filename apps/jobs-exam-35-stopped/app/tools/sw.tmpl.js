// The net first, for pictures too, so that a change is seen at once; without a net the last copy. One store that outlives a release: only what is gone leaves it.
// Version __V__
const S = 'nora', CORE = __CORE__, ALL = new Set(__ALL__);
self.addEventListener('install', (e) => { self.skipWaiting(); e.waitUntil(caches.open(S).then((c) => Promise.allSettled(CORE.map((f) => c.add(new Request(f, { cache: 'no-cache' })))))); });
self.addEventListener('activate', (e) => e.waitUntil((async () => {
  const c = await caches.open(S), root = new URL('./', location).href;
  for (const q of await c.keys()) { const f = decodeURIComponent(q.url.split('?')[0].slice(root.length)); if (f && !ALL.has(f)) await c.delete(q); }
  await self.clients.claim();
})()));
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith((async () => {
    const c = await caches.open(S), had = await c.match(e.request, { ignoreSearch: true }), slow = new AbortController(), t = setTimeout(() => slow.abort(), had ? 4000 : 30000);
    try { const r = await fetch(e.request, { signal: slow.signal, cache: 'no-cache' }); if (r.ok) c.put(e.request, r.clone()); return r; }
    catch { return had || (e.request.mode === 'navigate' && (await c.match('./'))) || Response.error(); }
    finally { clearTimeout(t); }
  })());
});
