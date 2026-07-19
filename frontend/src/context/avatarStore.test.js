import { describe, it, expect, beforeEach } from 'vitest';
import { useAvatarStore } from './avatarStore';

describe('useAvatarStore', () => {
  beforeEach(() => {
    useAvatarStore.setState({
      sequence: [], currentClipIndex: -1, isPlaying: false,
      speed: 1.0, theme: 'default',
      accessibilityOptions: { high_contrast: false, large_text: false, reduce_motion: false },
    });
  });

  it('playSequence loads a sequence and starts playing', () => {
    const sequence = [{ clip_name: 'CLIP_HELLO', duration_ms: 900, blend_ms: 150 }];
    useAvatarStore.getState().playSequence(sequence);
    const state = useAvatarStore.getState();
    expect(state.sequence).toEqual(sequence);
    expect(state.currentClipIndex).toBe(0);
    expect(state.isPlaying).toBe(true);
  });

  it('playSequence with an empty array does not start playback', () => {
    useAvatarStore.getState().playSequence([]);
    const state = useAvatarStore.getState();
    expect(state.currentClipIndex).toBe(-1);
    expect(state.isPlaying).toBe(false);
  });

  it('advanceClip moves to the next clip', () => {
    useAvatarStore.getState().playSequence([
      { clip_name: 'A' }, { clip_name: 'B' },
    ]);
    useAvatarStore.getState().advanceClip();
    expect(useAvatarStore.getState().currentClipIndex).toBe(1);
  });

  it('advanceClip past the end of the sequence stops playback', () => {
    useAvatarStore.getState().playSequence([{ clip_name: 'A' }]);
    useAvatarStore.getState().advanceClip();
    const state = useAvatarStore.getState();
    expect(state.isPlaying).toBe(false);
    expect(state.currentClipIndex).toBe(-1);
  });

  it('setSpeed clamps to the valid 0.25-3.0 range', () => {
    useAvatarStore.getState().setSpeed(10);
    expect(useAvatarStore.getState().speed).toBe(3.0);
    useAvatarStore.getState().setSpeed(-1);
    expect(useAvatarStore.getState().speed).toBe(0.25);
    useAvatarStore.getState().setSpeed(1.5);
    expect(useAvatarStore.getState().speed).toBe(1.5);
  });

  it('setTheme rejects an unknown theme name and falls back to default', () => {
    useAvatarStore.getState().setTheme('not-a-real-theme');
    expect(useAvatarStore.getState().theme).toBe('default');
    useAvatarStore.getState().setTheme('midnight');
    expect(useAvatarStore.getState().theme).toBe('midnight');
  });

  it('getCurrentClip returns the active sequence entry', () => {
    const sequence = [{ clip_name: 'CLIP_HELLO' }, { clip_name: 'CLIP_WHERE' }];
    useAvatarStore.getState().playSequence(sequence);
    expect(useAvatarStore.getState().getCurrentClip()).toEqual(sequence[0]);
  });

  it('getCurrentClip returns null when nothing is playing', () => {
    expect(useAvatarStore.getState().getCurrentClip()).toBeNull();
  });
});
