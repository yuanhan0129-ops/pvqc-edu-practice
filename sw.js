// 每個檔案依內容版本各自存放：只重新下載有變動的檔案，存到一半中斷也能接續
const files = {"": "6cbea94647de", "manifest.webmanifest": "326cc9b9e138", "icon-180.png": "8ac95ed3c46f", "icon-192.png": "c960da5fb16a", "icon-512.png": "1804e8270290", "ai/": "965f5d8bf453", "edu/": "1b8e1e2b427e"};
const cacheName = 'pvqc-pages';
const audioCache = 'pvqc-audio'; // 由頁面自己下載與清理
const scope = self.registration.scope;
const keyOf = path => new URL(`${path}?v=${files[path]}`, scope).href;
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(cacheName);
  for (const path of Object.keys(files)) if (!await cache.match(keyOf(path))) await cache.add(new Request(keyOf(path), { cache: 'reload' }));
  await self.skipWaiting();
})()));
self.addEventListener('activate', event => event.waitUntil((async () => {
  const old = (await caches.keys()).filter(name => name.startsWith('pvqc-') && name !== cacheName && name !== audioCache);
  for (const name of old) await caches.delete(name);
  const cache = await caches.open(cacheName);
  const keep = new Set(Object.keys(files).map(keyOf));
  for (const request of await cache.keys()) if (!keep.has(request.url)) await cache.delete(request);
  await self.clients.claim();
  // 舊版頁面不會自己換新，第一次升級時由這裡重新載入
  if (old.length) for (const client of await self.clients.matchAll({ type: 'window' })) client.navigate(client.url).catch(() => {});
})()));
self.addEventListener('fetch', event => {
  const url = new URL(event.request.url);
  if (event.request.method !== 'GET' || !url.href.startsWith(scope)) return;
  const path = url.href.split(/[?#]/)[0].slice(scope.length).replace(/index\.html$/, '');
  if (!Object.hasOwn(files, path)) return;
  event.respondWith(caches.open(cacheName).then(cache => cache.match(keyOf(path))).then(hit => hit || fetch(event.request)));
});
