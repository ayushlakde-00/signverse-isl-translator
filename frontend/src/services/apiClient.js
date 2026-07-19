/**
 * Central axios instance. Two interceptors do the heavy lifting:
 *   1. Request: attaches the access token from localStorage as a Bearer header.
 *   2. Response: on a 401 with code `token_expired`, transparently calls
 *      /api/auth/refresh once, retries the original request, and only
 *      redirects to /login if the refresh itself fails (refresh token also
 *      expired/revoked) — so a user's session survives access-token expiry
 *      without them noticing.
 *
 * Tokens are kept in localStorage (not httpOnly cookies) — the standard
 * tradeoff for a student/demo SPA talking to a separate API origin. A
 * production hardening pass would move refresh tokens to an httpOnly
 * cookie set by the backend; noted in docs/PROGRESS.md and the security
 * section (Module 9) as a known tradeoff, not an oversight.
 */
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api';

export const apiClient = axios.create({ baseURL: API_BASE_URL });

export function getStoredTokens() {
  return {
    accessToken: localStorage.getItem('isl_access_token'),
    refreshToken: localStorage.getItem('isl_refresh_token'),
  };
}

export function storeTokens({ access_token, refresh_token }) {
  if (access_token) localStorage.setItem('isl_access_token', access_token);
  if (refresh_token) localStorage.setItem('isl_refresh_token', refresh_token);
}

export function clearTokens() {
  localStorage.removeItem('isl_access_token');
  localStorage.removeItem('isl_refresh_token');
}

apiClient.interceptors.request.use((config) => {
  const { accessToken } = getStoredTokens();
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`;
  }
  return config;
});

let refreshPromise = null;

async function performRefresh() {
  const { refreshToken } = getStoredTokens();
  if (!refreshToken) throw new Error('No refresh token available');

  const response = await axios.post(
    `${API_BASE_URL}/auth/refresh`, {}, { headers: { Authorization: `Bearer ${refreshToken}` } },
  );
  storeTokens({ access_token: response.data.access_token });
  return response.data.access_token;
}

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    const errorCode = error.response?.data?.error?.code;
    const isAuthEndpoint = original?.url?.includes('/auth/');

    if (error.response?.status === 401 && errorCode === 'token_expired' && !original._retry && !isAuthEndpoint) {
      original._retry = true;
      try {
        refreshPromise = refreshPromise || performRefresh();
        const newAccessToken = await refreshPromise;
        refreshPromise = null;
        original.headers.Authorization = `Bearer ${newAccessToken}`;
        return apiClient(original);
      } catch (refreshError) {
        refreshPromise = null;
        clearTokens();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  },
);

/** Normalizes our backend's {error: {code, message, details}} shape into a plain string for UI toasts. */
export function extractErrorMessage(error) {
  return error?.response?.data?.error?.message || error?.message || 'Something went wrong. Please try again.';
}
