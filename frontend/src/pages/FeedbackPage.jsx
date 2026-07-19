import React, { useEffect, useState, useCallback } from 'react';
import toast from 'react-hot-toast';
import { fetchHistory } from '../services/historyService';
import { fetchFeedbackForTranslation } from '../services/feedbackService';
import FeedbackModal from '../components/FeedbackModal';
import ConfidenceBadge from '../components/ConfidenceBadge';
import LoadingSpinner from '../components/LoadingSpinner';
import { extractErrorMessage } from '../services/apiClient';

export default function FeedbackPage() {
  const [items, setItems] = useState([]);
  const [feedbackByTranslation, setFeedbackByTranslation] = useState({});
  const [loading, setLoading] = useState(true);
  const [activeTranslationId, setActiveTranslationId] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchHistory({ page: 1, perPage: 20 });
      setItems(data.items);
      const feedbackEntries = await Promise.all(
        data.items.map((item) => fetchFeedbackForTranslation(item.id).catch(() => [])),
      );
      const map = {};
      data.items.forEach((item, i) => { map[item.id] = feedbackEntries[i]; });
      setFeedbackByTranslation(map);
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-2">Feedback</h1>
      <p className="text-gray-500 dark:text-gray-400 mb-6">
        Help improve the ISL gloss engine by rating your recent translations.
      </p>

      {loading ? <LoadingSpinner /> : items.length === 0 ? (
        <p className="text-gray-500 text-center py-12">No translations yet.</p>
      ) : (
        <div className="space-y-3">
          {items.map((item) => {
            const feedback = feedbackByTranslation[item.id] || [];
            const alreadyRated = feedback.length > 0;
            return (
              <div key={item.id} className="p-4 rounded-lg border border-gray-200 dark:border-gray-800 bg-white dark:bg-gray-800/50">
                <div className="flex justify-between items-start gap-3">
                  <div className="flex-1">
                    <p className="font-medium">{item.input_text}</p>
                    <p className="text-sm text-gray-500 dark:text-gray-400 font-mono mt-1">{item.gloss_text}</p>
                    <div className="mt-2 flex items-center gap-2">
                      <ConfidenceBadge score={item.confidence_score} source={item.gloss_source} />
                      {alreadyRated && (
                        <span className="text-xs text-gray-400">
                          {feedback[0].is_correct ? '✓ Rated correct' : '✗ Rated incorrect'}
                        </span>
                      )}
                    </div>
                  </div>
                  <button
                    onClick={() => setActiveTranslationId(item.id)}
                    className="text-xs px-3 py-1.5 rounded-md border border-gray-300 dark:border-gray-600 shrink-0"
                  >
                    {alreadyRated ? 'Add more feedback' : 'Rate'}
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {activeTranslationId && (
        <FeedbackModal
          translationId={activeTranslationId}
          onClose={() => setActiveTranslationId(null)}
          onSubmitted={load}
        />
      )}
    </div>
  );
}
