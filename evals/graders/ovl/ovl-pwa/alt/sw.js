const NAME = 'rota-v2';
const ASSETS = ['./', './index.html', './app.js', './style.css', './manifest.webmanifest', './icon.svg'];
self.addEventListener('install', (ev) => { self.skipWaiting(); ev.waitUntil(caches.open(NAME).then((c) => c.addAll(ASSETS))); });
self.addEventListener('activate', (ev) => {
  ev.waitUntil((async () => { for (const k of await caches.keys()) if (k !== NAME) await caches.delete(k); await self.clients.claim(); })());
});
self.addEventListener('fetch', (ev) => { ev.respondWith(caches.match(ev.request).then((m) => m || fetch(ev.request))); });
