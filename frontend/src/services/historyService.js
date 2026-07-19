import { apiClient } from './apiClient';

export async function fetchHistory({ page = 1, perPage = 10, language, q } = {}) {
  const { data } = await apiClient.get('/history', {
    params: { page, per_page: perPage, language, q },
  });
  return data;
}

export async function deleteHistoryItem(id) {
  const { data } = await apiClient.delete(`/history/${id}`);
  return data;
}
