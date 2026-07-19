/**
 * Global avatar playback state (zustand). Shared between the Translator
 * page (Module 7, which sets the sequence after a translation), the
 * AvatarStage component (which reads it to drive playback), and the
 * Settings page (which persists speed/theme to the backend Settings API).
 */
import { create } from 'zustand';

export const AVATAR_THEMES = {
  default: { skin: '#e0bd94', clothing: '#4c566a', accent: '#5e81ac' },
  midnight: { skin: '#c9a876', clothing: '#2e3440', accent: '#88c0d0' },
  sunset: { skin: '#e8b98c', clothing: '#bf616a', accent: '#d08770' },
  forest: { skin: '#d8b48a', clothing: '#3b4a3f', accent: '#a3be8c' },
};

export const useAvatarStore = create((set, get) => ({
  // Playback
  sequence: [],          // array of {clip_id, clip_name, gloss_token, duration_ms, blend_ms}
  currentClipIndex: -1,
  isPlaying: false,

  // Preferences (mirrors backend Settings API fields)
  speed: 1.0,
  theme: 'default',
  accessibilityOptions: { high_contrast: false, large_text: false, reduce_motion: false },

  // Actions
  playSequence: (sequence) => set({
    sequence: sequence || [],
    currentClipIndex: sequence && sequence.length ? 0 : -1,
    isPlaying: Boolean(sequence && sequence.length),
  }),

  advanceClip: () => set((state) => {
    const nextIndex = state.currentClipIndex + 1;
    if (nextIndex >= state.sequence.length) {
      return { isPlaying: false, currentClipIndex: -1 };
    }
    return { currentClipIndex: nextIndex };
  }),

  stop: () => set({ isPlaying: false, currentClipIndex: -1, sequence: [] }),

  setSpeed: (speed) => set({ speed: Math.max(0.25, Math.min(3.0, speed)) }),
  setTheme: (theme) => set({ theme: AVATAR_THEMES[theme] ? theme : 'default' }),
  setAccessibilityOptions: (options) => set((state) => ({
    accessibilityOptions: { ...state.accessibilityOptions, ...options },
  })),

  getCurrentClip: () => {
    const state = get();
    if (state.currentClipIndex < 0 || state.currentClipIndex >= state.sequence.length) {
      return null;
    }
    return state.sequence[state.currentClipIndex];
  },
}));
