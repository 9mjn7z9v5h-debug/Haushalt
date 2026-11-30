// Haushalt – lädt die App bei Netz immer frisch, ohne Netz aus dem Zwischenspeicher.
const C = 'haushalt-v1';
const FILES = ['./', './index.html', './manifest.json', './icon-192.png', './icon-512.png', './icon-180.png',
  './firebase-app-compat.js', './firebase-auth-compat.js', './firebase-firestore-compat.js'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(FILES)).catch(() => {})); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  const u = new URL(r.url);
  // Datenbank und Anmeldung nie über den Zwischenspeicher leiten
  if (u.hostname.endsWith('googleapis.com') && u.hostname !== 'fonts.googleapis.com') return;
  if (u.hostname.includes('firebase')) return;
  // Rezepte von Claude immer frisch vom Server holen
  if (u.pathname.endsWith('/rezepte.json')) return;
  e.respondWith(
    fetch(r).then(res => {
      if (res && (res.ok || res.type === 'opaque')) { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); }
      return res;
    }).catch(() => caches.match(r).then(m => m || caches.match('./index.html')))
  );
});
