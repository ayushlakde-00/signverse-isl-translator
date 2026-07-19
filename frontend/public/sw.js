/**
 * Minimal app-shell service worker. Cache-first for the built JS/CSS
 * bundles and the index page (so the SPA itself loads offline once
 * visited); network-first for /api/* (never serve stale API data as if
 * it were fresh — the app's own IndexedDB cache, not this service worker,
 * is what backs offline translation history browsing).
 */
const CACHE_NAME = 'isl-translator-shell-v1';
const APP_SHELL_URLS = ['/', '/index.html'];

self.addEventListener('install', (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME).then((cache) => cache.addAll(APP_SHELL_URLS)).catch(() => {
      // Best-effort: if precaching fails (e.g. dev server), don't block install.
    }),
  );
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((key) => key !== CACHE_NAME).map((key) => caches.delete(key))),
    ),
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const { request } = event;
  const url = new URL(request.url);

  if (request.method !== 'GET') return;

  // Never cache API calls — always hit the network for live data.
  if (url.pathname.startsWith('/api/')) return;

  event.respondWith(
    caches.match(request).then((cached) => {
      if (cached) return cached;
      return fetch(request)
        .then((response) => {
          if (response.ok && (url.origin === self.location.origin)) {
            const responseClone = response.clone();
            caches.open(CACHE_NAME).then((cache) => cache.put(request, responseClone));
          }
          return response;
        })
        .catch(() => caches.match('/index.html'));
    }),
  );
});
