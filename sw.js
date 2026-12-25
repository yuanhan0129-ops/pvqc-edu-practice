// 整個練習檔存進手機，之後先讀本機版本；有新版時在背景下載，下次開啟生效
const cacheName = 'pvqc-edu-61449b58e099';
const files = ['./', 'manifest.webmanifest', 'icon-180.png', 'icon-192.png', 'icon-512.png'];
self.addEventListener('install', event => event.waitUntil(caches.open(cacheName).then(cache => cache.addAll(files)).then(() => self.skipWaiting())));
self.addEventListener('activate', event => event.waitUntil(caches.keys()
  .then(keys => Promise.all(keys.filter(key => key.startsWith('pvqc-edu-') && key !== cacheName).map(key => caches.delete(key))))
  .then(() => self.clients.claim())));
self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET' || new URL(event.request.url).origin !== location.origin) return;
  event.respondWith(caches.open(cacheName)
    .then(cache => cache.match(event.request.mode === 'navigate' ? './' : event.request, { ignoreSearch: true }))
    .then(hit => hit || fetch(event.request)));
});
