import React, { useEffect } from 'react';
import { Routes, Route, useNavigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';

import { AuthProvider, useAuth } from './context/authContext';
import { ThemeProvider, useTheme } from './context/themeContext';
import { useAvatarStore } from './context/avatarStore';

import Navbar from './components/Navbar';
import ProtectedRoute from './components/ProtectedRoute';
import AdminRoute from './components/AdminRoute';

import HomePage from './pages/HomePage';
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import TranslatorPage from './pages/TranslatorPage';
import HistoryPage from './pages/HistoryPage';
import FavoritesPage from './pages/FavoritesPage';
import ProfilePage from './pages/ProfilePage';
import SettingsPage from './pages/SettingsPage';
import AnalyticsPage from './pages/AnalyticsPage';
import FeedbackPage from './pages/FeedbackPage';
import AdminDashboardPage from './pages/AdminDashboardPage';

/** Global keyboard shortcuts (spec: "Keyboard Shortcuts"). */
function useKeyboardShortcuts() {
  const navigate = useNavigate();
  const { toggleTheme } = useTheme();
  const { isAuthenticated } = useAuth();

  useEffect(() => {
    function handleKeyDown(event) {
      const isTypingContext = ['INPUT', 'TEXTAREA'].includes(document.activeElement?.tagName);
      if (isTypingContext) return;

      if (event.shiftKey && event.key.toLowerCase() === 'd') {
        toggleTheme();
      }
      if (isAuthenticated && event.altKey) {
        const routes = { t: '/translator', h: '/history', f: '/favorites', d: '/dashboard' };
        const target = routes[event.key.toLowerCase()];
        if (target) {
          event.preventDefault();
          navigate(target);
        }
      }
    }
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [navigate, toggleTheme, isAuthenticated]);
}

function AppShell() {
  useKeyboardShortcuts();
  const accessibility = useAvatarStore((s) => s.accessibilityOptions);

  return (
    <div className={accessibility?.large_text ? 'large-text' : ''}>
      <Navbar />
      <Toaster position="top-right" toastOptions={{ duration: 3500 }} />
      <main>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route element={<ProtectedRoute />}>
            <Route path="/dashboard" element={<DashboardPage />} />
            <Route path="/translator" element={<TranslatorPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/favorites" element={<FavoritesPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/feedback" element={<FeedbackPage />} />

            <Route element={<AdminRoute />}>
              <Route path="/admin" element={<AdminDashboardPage />} />
            </Route>
          </Route>

          <Route path="*" element={<HomePage />} />
        </Routes>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <ThemeProvider>
      <AuthProvider>
        <AppShell />
      </AuthProvider>
    </ThemeProvider>
  );
}
