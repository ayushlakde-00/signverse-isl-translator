import { apiClient } from './apiClient';

export async function fetchPersonalAnalytics() {
  const { data } = await apiClient.get('/analytics/me');
  return data;
}

export async function fetchGlobalAnalytics() {
  const { data } = await apiClient.get('/analytics/global');
  return data;
}
