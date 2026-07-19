/**
 * Avatar Speed Control + Theme Selection UI (spec: "Avatar Speed Control",
 * "Avatar Theme Selection", "Accessibility Options"). Reads/writes
 * useAvatarStore locally for instant feedback, and calls the onPersist
 * callback (wired to the Settings API PATCH in Module 7) so preferences
 * survive a reload.
 */
import React from 'react';
import { useAvatarStore, AVATAR_THEMES } from '../context/avatarStore';

export default function AvatarControls({ onPersist }) {
  const speed = useAvatarStore((s) => s.speed);
  const theme = useAvatarStore((s) => s.theme);
  const accessibility = useAvatarStore((s) => s.accessibilityOptions);
  const setSpeed = useAvatarStore((s) => s.setSpeed);
  const setTheme = useAvatarStore((s) => s.setTheme);
  const setAccessibilityOptions = useAvatarStore((s) => s.setAccessibilityOptions);

  const handleSpeedChange = (event) => {
    const value = parseFloat(event.target.value);
    setSpeed(value);
    onPersist?.({ avatar_speed: value });
  };

  const handleThemeChange = (event) => {
    const value = event.target.value;
    setTheme(value);
    onPersist?.({ avatar_theme: value });
  };

  const handleAccessibilityToggle = (key) => (event) => {
    const updated = { [key]: event.target.checked };
    setAccessibilityOptions(updated);
    onPersist?.({ accessibility_options: { ...accessibility, ...updated } });
  };

  return (
    <div className="flex flex-col gap-4 p-4 rounded-lg border border-gray-200 dark:border-gray-700">
      <div>
        <label className="block text-sm font-medium mb-1" htmlFor="avatar-speed">
          Avatar Speed ({speed.toFixed(2)}x)
        </label>
        <input
          id="avatar-speed" type="range" min="0.25" max="3" step="0.25"
          value={speed} onChange={handleSpeedChange} className="w-full"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1" htmlFor="avatar-theme">Avatar Theme</label>
        <select
          id="avatar-theme" value={theme} onChange={handleThemeChange}
          className="w-full rounded border border-gray-300 dark:border-gray-600 bg-transparent p-2"
        >
          {Object.keys(AVATAR_THEMES).map((name) => (
            <option key={name} value={name}>{name.charAt(0).toUpperCase() + name.slice(1)}</option>
          ))}
        </select>
      </div>

      <div className="flex flex-col gap-2">
        <span className="text-sm font-medium">Accessibility</span>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox" checked={Boolean(accessibility.high_contrast)}
            onChange={handleAccessibilityToggle('high_contrast')}
          />
          High contrast stage
        </label>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox" checked={Boolean(accessibility.large_text)}
            onChange={handleAccessibilityToggle('large_text')}
          />
          Large text
        </label>
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox" checked={Boolean(accessibility.reduce_motion)}
            onChange={handleAccessibilityToggle('reduce_motion')}
          />
          Reduce motion (caps playback speed for comfort)
        </label>
      </div>
    </div>
  );
}
