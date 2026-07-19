import { apiClient } from './apiClient';

export async function fetchSettings() {
  const { data } = await apiClient.get('/settings');
  return data;
}

export async function updateSettings(partialSettings) {
  const { data } = await apiClient.patch('/settings', partialSettings);
  return data;
}
