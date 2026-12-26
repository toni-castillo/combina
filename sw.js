/* © 2026 Toni · Todos los derechos reservados. Ver LICENSE. */
/* Funcionamiento sin conexión: sirve la copia guardada al instante y la actualiza
   en segundo plano (una versión nueva se ve en la siguiente apertura).
   CACHE lleva el número de versión de la app. */
const PREFIX = 'combina-';
const CACHE = PREFIX + '1.4.2';
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon.svg', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png'];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE)
    .then(cache => cache.addAll(FILES.map(url => new Request(url, { cache: 'reload' }))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', event => {
  /* Solo borra cachés propias: en GitHub Pages varias webs comparten dominio. */
  event.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith(PREFIX) && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', event => {
  const { request } = event;
  if (request.method !== 'GET' || !request.url.startsWith(self.registration.scope)) return;
  const response = caches.open(CACHE).then(async cache => {
    const saved = await cache.match(request, { ignoreSearch: true });
    const fresh = fetch(request, { cache: 'no-cache' }).then(async res => {
      if (res.ok && !new URL(request.url).search) await cache.put(request, res.clone());
      return res;
    });
    if (saved) { event.waitUntil(fresh.catch(() => {})); return saved; }
    return fresh.catch(async () => (request.mode === 'navigate' && await cache.match('index.html')) || Response.error());
  });
  event.respondWith(response);
});
