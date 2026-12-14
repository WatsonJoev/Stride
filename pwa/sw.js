// Stride service worker: offline app shell, cached exercise animations, notification clicks.
// Bump VERSION whenever any app file changes so phones fetch the update.
const VERSION = 'stride-v2.1.0';
const MEDIA = 'stride-media'; // animations you have viewed; kept across versions, in your own browser only
const SHELL = ['./', 'index.html', 'manifest.webmanifest', 'icon.svg', 'icon-192.png', 'icon-512.png'];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(
    caches.keys()
      .then(keys => Promise.all(keys.filter(k => !k.startsWith(VERSION) && k !== MEDIA).map(k => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener('fetch', e => {
  const req = e.request;
  if (req.method !== 'GET') return;
  const u = new URL(req.url);

  if (u.origin === location.origin) {
    e.respondWith(
      caches.match(req, { ignoreSearch: true }).then(hit => hit ||
        fetch(req).then(res => { const copy = res.clone(); caches.open(VERSION).then(c => c.put(req, copy)); return res; })
          .catch(() => caches.match('index.html')))
    );
    return;
  }

  // Exercise animations (Gym visual, via the public exercises-dataset repo): cache what the user has opened.
  if (req.destination === 'image' && /(^|\.)(raw\.githubusercontent\.com|cdn\.jsdelivr\.net)$/.test(u.hostname)) {
    e.respondWith(
      caches.open(MEDIA).then(c => c.match(req).then(hit => hit ||
        fetch(req).then(res => { c.put(req, res.clone()); return res; })))
    );
    return;
  }

  if (/^fonts\.(googleapis|gstatic)\.com$/.test(u.hostname)) {
    e.respondWith(
      caches.open(VERSION + '-fonts').then(c => c.match(req).then(hit => hit ||
        fetch(req).then(res => { c.put(req, res.clone()); return res; })))
    );
  }
});

// Tapping a reminder opens Stride on the relevant tab.
self.addEventListener('notificationclick', e => {
  e.notification.close();
  const tab = (e.notification.data && e.notification.data.tab) || 'today';
  e.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(list => {
      const c = list[0];
      if (c) { c.postMessage({ go: tab }); return c.focus(); }
      return self.clients.openWindow('./#' + tab);
    })
  );
});
