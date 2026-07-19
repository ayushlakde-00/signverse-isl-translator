import React, { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { AvatarControls } from '../avatar';
import { useTheme } from '../context/themeContext';
import { fetchSettings, updateSettings } from '../services/settingsService';
import { extractErrorMessage } from '../services/apiClient';
import LoadingSpinner from '../components/LoadingSpinner';

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const [settings, setSettings] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchSettings().then((data) => {
      setSettings(data);
      setTheme(data.ui_theme);
    }).catch((err) => toast.error(extractErrorMessage(err))).finally(() => setLoading(false));
  }, [setTheme]);

  const handlePersist = async (patch) => {
    try {
      const updated = await updateSettings(patch);
      setSettings(updated);
      toast.success('Settings saved.');
    } catch (err) {
      toast.error(extractErrorMessage(err));
    }
  };

  const handleUiThemeChange = async (value) => {
    setTheme(value);
    await handlePersist({ ui_theme: value });
  };

  const handleLanguageChange = async (value) => {
    await handlePersist({ preferred_input_language: value });
  };

  if (loading) return <LoadingSpinner />;

  return (
    <div className="max-w-2xl mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">Settings</h1>

      <div className="space-y-6">
        <section className="bg-white dark:bg-gray-800/50 border border-gray-200 dark:border-gray-800 rounded-xl p-6">
          <h2 className="font-semibold mb-4">Appearance</h2>
          <label className="block text-sm font-medium mb-1">UI Theme</label>
          <select
            value={theme} onChange={(e) => handleUiThemeChange(e.target.value)}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
          >
            <option value="light">Light</option>
            <option value="dark">Dark</option>
          </select>
        </section>

        <section className="bg-white dark:bg-gray-800/50 border border-gray-200 dark:border-gray-800 rounded-xl p-6">
          <h2 className="font-semibold mb-4">Translation</h2>
          <label className="block text-sm font-medium mb-1">Preferred Input Language</label>
          <select
            defaultValue={settings?.preferred_input_language}
            onChange={(e) => handleLanguageChange(e.target.value)}
            className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
          >
            <option value="en">English</option>
            <option value="hi">Hindi</option>
            <option value="mr">Marathi</option>
          </select>
        </section>

        <section className="bg-white dark:bg-gray-800/50 border border-gray-200 dark:border-gray-800 rounded-xl p-6">
          <h2 className="font-semibold mb-4">Avatar</h2>
          <AvatarControls onPersist={handlePersist} />
        </section>
      </div>
    </div>
  );
}
