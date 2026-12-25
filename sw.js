// 每個檔案依內容版本各自存放：只重新下載有變動的檔案，存到一半中斷也能接續
const files = {"": "c312b56a4b92", "manifest.webmanifest": "326cc9b9e138", "icon-180.png": "8ac95ed3c46f", "icon-192.png": "c960da5fb16a", "icon-512.png": "1804e8270290", "ai/": "dd67b59a0f30", "edu/": "230ab8882390"};
const cacheName = 'pvqc-files';
const scope = self.registration.scope;
const keyOf = path => new URL(`${path}?v=${files[path]}`, scope).href;
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(cacheName);
  for (const path of Object.keys(files)) if (!await cache.match(keyOf(path))) await cache.add(new Request(keyOf(path), { cache: 'reload' }));
  await self.skipWaiting();
})()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  for (const name of await caches.keys()) if (name.startsWith('pvqc-') && name !== cacheName) await caches.delete(name);
  const cache = await caches.open(cacheName);
  const keep = new Set(Object.keys(files).map(keyOf));
  for (const request of await cache.keys()) if (!keep.has(request.url)) await cache.delete(request);
  await self.clients.claim();
})()));
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || !url.href.startsWith(scope)) return;
  const path = url.href.split(/[?#]/)[0].slice(scope.length).replace(/index\.html$/, '');
  if (!Object.hasOwn(files, path)) return;
  event.respondWith(caches.open(cacheName).then(cache => cache.match(keyOf(path))).then(hit => hit || fetch(event.request)));
});
