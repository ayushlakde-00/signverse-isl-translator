import React, { useEffect, useState, useCallback } from 'react';
import toast from 'react-hot-toast';
import { Trash2, Search, WifiOff } from 'lucide-react';
import { fetchHistory, deleteHistoryItem } from '../services/historyService';
import { useAvatarStore } from '../context/avatarStore';
import { useOnlineStatus } from '../hooks/useOnlineStatus';
import { cacheTranslations, getCachedTranslations } from '../services/offlineCache';
import ConfidenceBadge from '../components/ConfidenceBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { extractErrorMessage } from '../services/apiClient';

export default function HistoryPage() {
  const [items, setItems] = useState([]);
  const [meta, setMeta] = useState(null);
  const [page, setPage] = useState(1);
  const [language, setLanguage] = useState('');
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(true);
  const [showingOfflineCache, setShowingOfflineCache] = useState(false);
  const isOnline = useOnlineStatus();
  const playSequence = useAvatarStore((s) => s.playSequence);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchHistory({ page, perPage: 10, language: language || undefined, q: query || undefined });
      setItems(data.items);
      setMeta(data.meta);
      setShowingOfflineCache(false);
      cacheTranslations(data.items); // keep the offline cache warm with the latest server data
    } catch (err) {
      // Network failure (likely offline): fall back to whatever we've
      // previously cached in IndexedDB so history remains browsable.
      const cached = await getCachedTranslations();
      if (cached.length > 0) {
        setItems(cached);
        setMeta(null);
        setShowingOfflineCache(true);
      } else {
        toast.error(extractErrorMessage(err));
      }
    } finally {
      setLoading(false);
    }
  }, [page, language, query]);

  useEffect(() => { load(); }, [load]);

  const handleDelete = async (id) => {
    try {
      await deleteHistoryItem(id);
      toast.success('Deleted.');
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-4">Translation History</h1>

      {(!isOnline || showingOfflineCache) && (
        <div className="flex items-center gap-2 mb-4 px-3 py-2 rounded-md bg-yellow-50 dark:bg-yellow-950 text-yellow-800 dark:text-yellow-200 text-sm">
          <WifiOff size={16} />
          You're offline — showing cached translations from this device. Replay still works.
        </div>
      )}

      <div className="flex flex-wrap gap-3 mb-6">
        <div className="relative flex-1 min-w-[200px]">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            value={query} onChange={(e) => { setPage(1); setQuery(e.target.value); }}
            placeholder="Search your history..."
            className="w-full pl-9 pr-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800"
          />
        </div>
        <select
          value={language} onChange={(e) => { setPage(1); setLanguage(e.target.value); }}
          className="px-3 py-2 rounded-md border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800"
        >
          <option value="">All Languages</option>
          <option value="en">English</option>
          <option value="hi">Hindi</option>
          <option value="mr">Marathi</option>
        </select>
      </div>

      {loading ? <LoadingSpinner /> : items.length === 0 ? (
        <p className="text-gray-500 text-center py-12">No translations found.</p>
      ) : (
        <div className="space-y-3">
          {items.map((item) => (
            <div key={item.id} className="p-4 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50">
              <div className="flex justify-between items-start gap-3">
                <div className="flex-1">
                  <p className="font-medium">{item.input_text}</p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 font-mono mt-1">{item.gloss_text}</p>
                  <div className="mt-2"><ConfidenceBadge score={item.confidence_score} source={item.gloss_source} /></div>
                </div>
                <div className="flex gap-2 shrink-0">
                  <button
                    onClick={() => playSequence(item.animation_sequence)}
                    className="text-xs px-2 py-1 rounded-md border border-gray-300 dark:border-gray-600"
                  >
                    Replay
                  </button>
                  {!showingOfflineCache && (
                    <button onClick={() => handleDelete(item.id)} className="p-1.5 rounded-md text-red-500 hover:bg-red-50 dark:hover:bg-red-950">
                      <Trash2 size={16} />
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {meta && meta.total_pages > 1 && (
        <div className="flex justify-center gap-2 mt-6">
          <button disabled={!meta.has_prev} onClick={() => setPage((p) => p - 1)} className="px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600 disabled:opacity-40">
            Previous
          </button>
          <span className="px-3 py-1.5 text-sm">{meta.page} / {meta.total_pages}</span>
          <button disabled={!meta.has_next} onClick={() => setPage((p) => p + 1)} className="px-3 py-1.5 text-sm rounded-md border border-gray-300 dark:border-gray-600 disabled:opacity-40">
            Next
          </button>
        </div>
      )}
    </div>
  );
}
