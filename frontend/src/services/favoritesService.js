import { apiClient } from './apiClient';

export async function fetchFavorites({ page = 1, perPage = 10 } = {}) {
  const { data } = await apiClient.get('/favorites', { params: { page, per_page: perPage } });
  return data;
}

export async function addFavorite(translationId, label) {
  const { data } = await apiClient.post('/favorites', { translation_id: translationId, label });
  return data;
}

export async function updateFavorite(id, label) {
  const { data } = await apiClient.patch(`/favorites/${id}`, { label });
  return data;
}

export async function removeFavorite(id) {
  const { data } = await apiClient.delete(`/favorites/${id}`);
  return data;
}
