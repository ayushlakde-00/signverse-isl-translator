import { describe, it, expect, beforeEach } from 'vitest';
import { getStoredTokens, storeTokens, clearTokens, extractErrorMessage } from './apiClient';

describe('token storage helpers', () => {
  beforeEach(() => localStorage.clear());

  it('storeTokens persists both tokens to localStorage', () => {
    storeTokens({ access_token: 'abc', refresh_token: 'def' });
    expect(localStorage.getItem('isl_access_token')).toBe('abc');
    expect(localStorage.getItem('isl_refresh_token')).toBe('def');
  });

  it('storeTokens with only an access token leaves the refresh token untouched', () => {
    storeTokens({ access_token: 'first', refresh_token: 'keep-me' });
    storeTokens({ access_token: 'second' });
    expect(localStorage.getItem('isl_access_token')).toBe('second');
    expect(localStorage.getItem('isl_refresh_token')).toBe('keep-me');
  });

  it('getStoredTokens reads back what was stored', () => {
    storeTokens({ access_token: 'abc', refresh_token: 'def' });
    expect(getStoredTokens()).toEqual({ accessToken: 'abc', refreshToken: 'def' });
  });

  it('clearTokens removes both tokens', () => {
    storeTokens({ access_token: 'abc', refresh_token: 'def' });
    clearTokens();
    expect(getStoredTokens()).toEqual({ accessToken: null, refreshToken: null });
  });
});

describe('extractErrorMessage', () => {
  it('extracts the backend error message shape', () => {
    const error = { response: { data: { error: { message: 'Invalid password.' } } } };
    expect(extractErrorMessage(error)).toBe('Invalid password.');
  });

  it('falls back to error.message when the backend shape is absent', () => {
    const error = { message: 'Network Error' };
    expect(extractErrorMessage(error)).toBe('Network Error');
  });

  it('falls back to a generic message when nothing is available', () => {
    expect(extractErrorMessage({})).toBe('Something went wrong. Please try again.');
  });
});
