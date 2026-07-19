import React, { useEffect, useState, useCallback } from 'react';
import toast from 'react-hot-toast';
import { Star, Trash2 } from 'lucide-react';
import { fetchFavorites, removeFavorite, updateFavorite } from '../services/favoritesService';
import { useAvatarStore } from '../context/avatarStore';
import LoadingSpinner from '../components/LoadingSpinner';
import { extractErrorMessage } from '../services/apiClient';

export default function FavoritesPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const playSequence = useAvatarStore((s) => s.playSequence);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchFavorites();
      setItems(data.items);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const handleRemove = async (id) => {
    try {
      await removeFavorite(id);
      toast.success('Removed from favorites.');
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleRename = async (id, currentLabel) => {
    const label = window.prompt('Rename this favorite:', currentLabel || '');
    if (label === null) return;
    try {
      await updateFavorite(id, label);
      load();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6 flex items-center gap-2"><Star className="text-yellow-500" /> Favorites</h1>

      {loading ? <LoadingSpinner /> : items.length === 0 ? (
        <p className="text-gray-500 text-center py-12">No favorites yet — star a translation to save it here.</p>
      ) : (
        <div className="space-y-3">
          {items.map((fav) => (
            <div key={fav.id} className="p-4 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50">
              <div className="flex justify-between items-start gap-3">
                <div className="flex-1">
                  {fav.label && <p className="text-xs uppercase tracking-wide text-brand-600 dark:text-brand-400 font-semibold mb-1">{fav.label}</p>}
                  <p className="font-medium">{fav.translation.input_text}</p>
                  <p className="text-sm text-gray-500 dark:text-gray-400 font-mono mt-1">{fav.translation.gloss_text}</p>
                </div>
                <div className="flex gap-2 shrink-0">
                  <button onClick={() => playSequence(fav.translation.animation_sequence)} className="text-xs px-2 py-1 rounded-md border border-gray-300 dark:border-gray-600">
                    Replay
                  </button>
                  <button onClick={() => handleRename(fav.id, fav.label)} className="text-xs px-2 py-1 rounded-md border border-gray-300 dark:border-gray-600">
                    Rename
                  </button>
                  <button onClick={() => handleRemove(fav.id)} className="p-1.5 rounded-md text-red-500 hover:bg-red-50 dark:hover:bg-red-950">
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
