import { apiClient, storeTokens, clearTokens, getStoredTokens } from './apiClient';

export async function register({ username, email, password }) {
  const { data } = await apiClient.post('/auth/register', { username, email, password });
  storeTokens(data);
  return data.user;
}

export async function login({ identifier, password }) {
  const { data } = await apiClient.post('/auth/login', { identifier, password });
  storeTokens(data);
  return data.user;
}

export async function logout() {
  try {
    await apiClient.post('/auth/logout');
  } finally {
    clearTokens();
  }
}

export async function fetchCurrentUser() {
  const { data } = await apiClient.get('/auth/me');
  return data;
}

export function isAuthenticated() {
  return Boolean(getStoredTokens().accessToken);
}
