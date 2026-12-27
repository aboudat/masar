const CACHE = 'masar-v5';
const ASSETS = [
  './',
  './index.html',
  './questions.js',
  './manifest.json',
  './icon-192.png',
  './icon-512.png',
  './audio/ar/lab.mp3',
  './audio/ar/qafila.mp3',
  './audio/ar/manara.mp3',
  './audio/ar/lughz.mp3',
  './audio/ar/masrah.mp3',
  './audio/ar/duel.mp3',
  './audio/ar/web.mp3',
  './audio/ar/win.mp3',
  './audio/en/lab.mp3',
  './audio/sfx/music.mp3',
  './audio/sfx/pick.mp3',
  './audio/sfx/alarm.mp3',
  './audio/sfx/flip.mp3',
  './audio/sfx/tick.mp3',
  './audio/sfx/tock.mp3',
  './audio/sfx/tick_hot.mp3',
  './audio/sfx/timeup.mp3',
  './audio/sfx/right.mp3',
  './audio/sfx/wrong.mp3',
  './audio/sfx/chip.mp3',
  './audio/sfx/duel.mp3',
  './audio/sfx/win.mp3',
  './audio/sfx/creep.mp3',
  './audio/sfx/web.mp3',
  './audio/en/qafila.mp3',
  './audio/en/manara.mp3',
  './audio/en/lughz.mp3',
  './audio/en/masrah.mp3',
  './audio/en/duel.mp3',
  './audio/en/web.mp3',
  './audio/en/win.mp3'
];

self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(ASSETS)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', (e) => {
  e.respondWith(
    caches.match(e.request).then(hit => hit || fetch(e.request).then(resp => {
      if (resp && resp.status === 200 && resp.type === 'basic') {
        const copy = resp.clone();
        caches.open(CACHE).then(c => c.put(e.request, copy));
      }
      return resp;
    }).catch(() => caches.match('./index.html')))
  );
});
