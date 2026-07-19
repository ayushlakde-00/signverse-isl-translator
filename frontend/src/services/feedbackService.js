import { apiClient } from './apiClient';

export async function submitFeedback(payload) {
  const { data } = await apiClient.post('/feedback', payload);
  return data;
}

export async function fetchFeedbackForTranslation(translationId) {
  const { data } = await apiClient.get(`/feedback/translation/${translationId}`);
  return data.items;
}

export async function reviewFeedback(feedbackId) {
  const { data } = await apiClient.patch(`/feedback/${feedbackId}/review`);
  return data;
}
