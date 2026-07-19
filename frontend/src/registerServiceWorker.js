/**
 * Registers the app-shell service worker (public/sw.js). Only in
 * production — registering in dev would cache Vite's HMR-served files and
 * cause confusing stale-content bugs while developing.
 */
export function registerServiceWorker() {
  if (!('serviceWorker' in navigator)) return;
  if (import.meta.env.DEV) return;

  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch((err) => {
      console.warn('Service worker registration failed:', err);
    });
  });
}
