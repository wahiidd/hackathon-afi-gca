/*
 * Cache hors-ligne de la carte (connexion lente ou coupée pendant la démo).
 * - Tuiles (satellite, relief, OpenStreetMap), modèles 3D, images : cache d'abord, réseau ensuite.
 * - API de la plateforme (/api/tools/…) : réseau d'abord (4 s max), sinon dernière réponse connue.
 * Le code de l'application n'est PAS mis en cache ici, pour ne jamais servir une version périmée.
 */
const CACHE = 'afi-carte-v1';
const MAX_ENTRIES = 3000;
const CACHE_FIRST = [
  /server\.arcgisonline\.com\/ArcGIS\/rest\/services\/World_Imagery/,
  /elevation-tiles-prod/,
  /tile\.openstreetmap\.org/,
  /tiles\.openfreemap\.org/,
  /unpkg\.com\/@mapbox\/mapbox-gl-rtl-text/,
  /\/models\/.+\.glb$/,
  /\/images\/.+\.(webp|png|jpg|svg)$/,
];

self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = req.url;
  if (CACHE_FIRST.some((re) => re.test(url))) {
    event.respondWith(cacheFirst(req));
  } else if (url.includes('/api/tools/')) {
    event.respondWith(networkFirst(req, 4000));
  }
});

async function cacheFirst(req) {
  const cache = await caches.open(CACHE);
  const hit = await cache.match(req);
  if (hit) return hit;
  const res = await fetch(req);
  if (res.ok || res.type === 'opaque') {
    cache.put(req, res.clone());
    trim(cache);
  }
  return res;
}

async function networkFirst(req, timeoutMs) {
  const cache = await caches.open(CACHE);
  try {
    const res = await Promise.race([
      fetch(req),
      new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), timeoutMs)),
    ]);
    if (res.ok) cache.put(req, res.clone());
    return res;
  } catch (err) {
    const hit = await cache.match(req);
    if (hit) return hit;
    throw err;
  }
}

let trimming = false;
async function trim(cache) {
  if (trimming) return;
  trimming = true;
  try {
    const keys = await cache.keys();
    for (let i = 0; i < keys.length - MAX_ENTRIES; i++) await cache.delete(keys[i]);
  } finally {
    trimming = false;
  }
}
