/**
 * Offline dictionary/history cache, backed by IndexedDB (native browser
 * API, no dependency). Caches every translation the user successfully
 * creates or fetches from history, so:
 *   - past translations remain viewable offline
 *   - their animation_sequence can still be replayed offline, since the
 *     clip library itself (frontend/src/assets/animations/clip_library.json)
 *     is bundled into the JS at build time and therefore already available
 *     with zero network dependency once the app has loaded.
 *
 * This is intentionally NOT a general-purpose ORM — just the handful of
 * operations the app needs (put/getAll/clear on one object store).
 */
const DB_NAME = 'isl_translator_offline';
const DB_VERSION = 1;
const STORE_NAME = 'cached_translations';
const MAX_CACHED_ITEMS = 100;

function openDatabase() {
  return new Promise((resolve, reject) => {
    if (!('indexedDB' in window)) {
      reject(new Error('IndexedDB is not supported in this browser.'));
      return;
    }
    const request = indexedDB.open(DB_NAME, DB_VERSION);

    request.onupgradeneeded = () => {
      const db = request.result;
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        const store = db.createObjectStore(STORE_NAME, { keyPath: 'id' });
        store.createIndex('created_at', 'created_at', { unique: false });
      }
    };
    request.onsuccess = () => resolve(request.result);
    request.onerror = () => reject(request.error);
  });
}

export async function cacheTranslation(translation) {
  try {
    const db = await openDatabase();
    await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, 'readwrite');
      tx.objectStore(STORE_NAME).put(translation);
      tx.oncomplete = resolve;
      tx.onerror = () => reject(tx.error);
    });
    await trimCacheIfNeeded(db);
  } catch (err) {
    // Offline caching is a nice-to-have, not critical path — never let it
    // break the actual translation flow.
    console.warn('Failed to cache translation offline:', err);
  }
}

export async function cacheTranslations(translations) {
  for (const t of translations) {
    // eslint-disable-next-line no-await-in-loop
    await cacheTranslation(t);
  }
}

export async function getCachedTranslations() {
  try {
    const db = await openDatabase();
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, 'readonly');
      const request = tx.objectStore(STORE_NAME).getAll();
      request.onsuccess = () => {
        const items = request.result || [];
        items.sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
        resolve(items);
      };
      request.onerror = () => reject(request.error);
    });
  } catch (err) {
    console.warn('Failed to read offline cache:', err);
    return [];
  }
}

async function trimCacheIfNeeded(db) {
  const tx = db.transaction(STORE_NAME, 'readwrite');
  const store = tx.objectStore(STORE_NAME);
  const countRequest = store.count();
  await new Promise((resolve) => { countRequest.onsuccess = resolve; });
  if (countRequest.result <= MAX_CACHED_ITEMS) return;

  const index = store.index('created_at');
  const cursorRequest = index.openCursor();
  let deleted = 0;
  const toDelete = countRequest.result - MAX_CACHED_ITEMS;
  await new Promise((resolve) => {
    cursorRequest.onsuccess = (event) => {
      const cursor = event.target.result;
      if (cursor && deleted < toDelete) {
        cursor.delete();
        deleted += 1;
        cursor.continue();
      } else {
        resolve();
      }
    };
  });
}

export async function clearOfflineCache() {
  try {
    const db = await openDatabase();
    await new Promise((resolve, reject) => {
      const tx = db.transaction(STORE_NAME, 'readwrite');
      tx.objectStore(STORE_NAME).clear();
      tx.oncomplete = resolve;
      tx.onerror = () => reject(tx.error);
    });
  } catch (err) {
    console.warn('Failed to clear offline cache:', err);
  }
}
