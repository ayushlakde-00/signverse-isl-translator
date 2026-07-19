import { apiClient } from './apiClient';

export async function fetchUsers({ page = 1, perPage = 20, role, isActive } = {}) {
  const { data } = await apiClient.get('/admin/users', {
    params: { page, per_page: perPage, role, is_active: isActive },
  });
  return data;
}

export async function updateUser(userId, patch) {
  const { data } = await apiClient.patch(`/admin/users/${userId}`, patch);
  return data;
}

export async function fetchAuditLogs({ page = 1, perPage = 20 } = {}) {
  const { data } = await apiClient.get('/admin/audit-logs', { params: { page, per_page: perPage } });
  return data;
}

export async function fetchDictionary({ page = 1, perPage = 50, category } = {}) {
  const { data } = await apiClient.get('/admin/dictionary', { params: { page, per_page: perPage, category } });
  return data;
}

export async function createDictionaryEntry(payload) {
  const { data } = await apiClient.post('/admin/dictionary', payload);
  return data;
}

export async function updateDictionaryEntry(id, payload) {
  const { data } = await apiClient.patch(`/admin/dictionary/${id}`, payload);
  return data;
}

export async function deleteDictionaryEntry(id) {
  const { data } = await apiClient.delete(`/admin/dictionary/${id}`);
  return data;
}
