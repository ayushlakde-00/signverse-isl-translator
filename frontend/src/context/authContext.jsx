import React, { createContext, useContext, useEffect, useState, useCallback } from 'react';
import * as authService from '../services/authService';
import { useAvatarStore } from './avatarStore';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const setSpeed = useAvatarStore((s) => s.setSpeed);
  const setTheme = useAvatarStore((s) => s.setTheme);
  const setAccessibilityOptions = useAvatarStore((s) => s.setAccessibilityOptions);

  const syncAvatarPrefsFromUser = useCallback((userData) => {
    if (!userData) return;
    setSpeed(userData.avatar_speed ?? 1.0);
    setTheme(userData.avatar_theme ?? 'default');
    setAccessibilityOptions(userData.accessibility_options ?? {});
  }, [setSpeed, setTheme, setAccessibilityOptions]);

  useEffect(() => {
    async function bootstrap() {
      if (authService.isAuthenticated()) {
        try {
          const currentUser = await authService.fetchCurrentUser();
          setUser(currentUser);
          syncAvatarPrefsFromUser(currentUser);
        } catch {
          setUser(null);
        }
      }
      setIsLoading(false);
    }
    bootstrap();
  }, [syncAvatarPrefsFromUser]);

  const login = useCallback(async (credentials) => {
    const userData = await authService.login(credentials);
    setUser(userData);
    syncAvatarPrefsFromUser(userData);
    return userData;
  }, [syncAvatarPrefsFromUser]);

  const register = useCallback(async (payload) => {
    const userData = await authService.register(payload);
    setUser(userData);
    syncAvatarPrefsFromUser(userData);
    return userData;
  }, [syncAvatarPrefsFromUser]);

  const logout = useCallback(async () => {
    await authService.logout();
    setUser(null);
  }, []);

  const refreshUser = useCallback(async () => {
    const currentUser = await authService.fetchCurrentUser();
    setUser(currentUser);
    return currentUser;
  }, []);

  const value = {
    user, isLoading, isAuthenticated: Boolean(user),
    isAdmin: user?.role === 'admin',
    login, register, logout, refreshUser,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within an AuthProvider');
  return context;
}
