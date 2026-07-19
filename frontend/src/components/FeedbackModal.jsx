import React, { useState } from 'react';
import toast from 'react-hot-toast';
import { submitFeedback } from '../services/feedbackService';
import { extractErrorMessage } from '../services/apiClient';

export default function FeedbackModal({ translationId, onClose, onSubmitted }) {
  const [isCorrect, setIsCorrect] = useState(null);
  const [correctedGloss, setCorrectedGloss] = useState('');
  const [missingSignWord, setMissingSignWord] = useState('');
  const [animationIssue, setAnimationIssue] = useState(false);
  const [comment, setComment] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async () => {
    setSubmitting(true);
    try {
      await submitFeedback({
        translation_id: translationId,
        is_correct: isCorrect,
        corrected_gloss: correctedGloss || undefined,
        missing_sign_word: missingSignWord || undefined,
        reported_animation_issue: animationIssue,
        comment: comment || undefined,
      });
      toast.success('Thanks — feedback submitted!');
      onSubmitted?.();
      onClose();
    } catch (err) {
      toast.error(extractErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4" onClick={onClose}>
      <div
        className="bg-white dark:bg-gray-800 rounded-xl shadow-xl max-w-md w-full p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <h3 className="text-lg font-semibold mb-4">Was this translation correct?</h3>

        <div className="flex gap-3 mb-4">
          <button
            onClick={() => setIsCorrect(true)}
            className={`flex-1 py-2 rounded-lg border-2 ${isCorrect === true ? 'border-green-500 bg-green-50 dark:bg-green-950' : 'border-gray-200 dark:border-gray-700'}`}
          >
            👍 Yes, correct
          </button>
          <button
            onClick={() => setIsCorrect(false)}
            className={`flex-1 py-2 rounded-lg border-2 ${isCorrect === false ? 'border-red-500 bg-red-50 dark:bg-red-950' : 'border-gray-200 dark:border-gray-700'}`}
          >
            👎 Not quite
          </button>
        </div>

        {isCorrect === false && (
          <div className="space-y-3 mb-4">
            <div>
              <label className="block text-sm font-medium mb-1">Suggested corrected gloss (optional)</label>
              <input
                value={correctedGloss} onChange={(e) => setCorrectedGloss(e.target.value)}
                className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2 text-sm"
                placeholder="e.g. HOSPITAL WHERE Q"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Missing sign / word (optional)</label>
              <input
                value={missingSignWord} onChange={(e) => setMissingSignWord(e.target.value)}
                className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2 text-sm"
                placeholder="e.g. CLINIC"
              />
            </div>
          </div>
        )}

        <label className="flex items-center gap-2 text-sm mb-4">
          <input type="checkbox" checked={animationIssue} onChange={(e) => setAnimationIssue(e.target.checked)} />
          The avatar's animation looked wrong
        </label>

        <div className="mb-4">
          <label className="block text-sm font-medium mb-1">Comments (optional)</label>
          <textarea
            value={comment} onChange={(e) => setComment(e.target.value)} rows={3}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2 text-sm"
          />
        </div>

        <div className="flex justify-end gap-3">
          <button onClick={onClose} className="px-4 py-2 text-sm rounded-md border border-gray-300 dark:border-gray-600">
            Cancel
          </button>
          <button
            onClick={handleSubmit} disabled={isCorrect === null || submitting}
            className="px-4 py-2 text-sm rounded-md bg-brand-600 text-white disabled:opacity-50"
          >
            {submitting ? 'Submitting...' : 'Submit Feedback'}
          </button>
        </div>
      </div>
    </div>
  );
}
