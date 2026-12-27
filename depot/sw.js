// Depot-News: mit Netz immer frisch, ohne Netz der zuletzt gespeicherte Stand. Gilt nur für den Ordner depot/.
const C = 'depot-v1';
const FILES = ['./', './manifest.json', './icon-180.png', './icon-192.png',
  './news.json', './aktien.json', './stimmen.json', './kurse.json', './ausbrueche.json', './simulation.json'];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => c.addAll(FILES)).catch(() => {})); });
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
async function gespeichert(r) {
  const c = await caches.open(C), m = await c.match(r, { ignoreSearch: true });
  if (!m) return r.mode === 'navigate' ? (await c.match('./')) || Response.error() : Response.error();
  if (!r.url.endsWith('.json')) return m;
  // Kennzeichen für die Seite: Diese Daten kommen aus dem Speicher
  const h = new Headers(m.headers); h.set('x-gespeichert', '1');
  return new Response(m.body, { status: 200, headers: h });
}
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET') return;
  e.respondWith(fetch(r).then(res => {
    if (res.ok) { const k = res.clone(); e.waitUntil(caches.open(C).then(c => c.put(r, k))); }
    return res;
  }).catch(() => gespeichert(r)));
});
