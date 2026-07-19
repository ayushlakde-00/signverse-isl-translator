import { describe, it, expect } from 'vitest';
import { getRotationAtTime, blendPoses, computeClipPose, SequencePlayer } from './animationEngine';
import clipLibrary from '../assets/animations/clip_library.json';

describe('getRotationAtTime', () => {
  const kf = [{ t: 0, rot: [0, 0, 0] }, { t: 100, rot: [90, 0, 0] }];

  it('interpolates linearly at the midpoint', () => {
    expect(getRotationAtTime(kf, 50)).toEqual([45, 0, 0]);
  });

  it('clamps to the first keyframe before the range starts', () => {
    expect(getRotationAtTime(kf, -10)).toEqual([0, 0, 0]);
  });

  it('clamps to the last keyframe after the range ends', () => {
    expect(getRotationAtTime(kf, 200)).toEqual([90, 0, 0]);
  });

  it('returns rest pose for an empty keyframe list', () => {
    expect(getRotationAtTime([], 50)).toEqual([0, 0, 0]);
  });

  it('returns the single keyframe value when only one keyframe exists', () => {
    expect(getRotationAtTime([{ t: 0, rot: [30, 0, 0] }], 999)).toEqual([30, 0, 0]);
  });
});

describe('computeClipPose', () => {
  it('computes rotations for every bone in a clip at a given time', () => {
    const clip = {
      bones: {
        right_upper_arm: [{ t: 0, rot: [0, 0, 0] }, { t: 100, rot: [-80, 0, 0] }],
        head: [{ t: 0, rot: [0, 0, 0] }, { t: 100, rot: [0, 10, 0] }],
      },
    };
    const pose = computeClipPose(clip, 50);
    expect(pose.right_upper_arm).toEqual([-40, 0, 0]);
    expect(pose.head).toEqual([0, 5, 0]);
  });

  it('returns an empty pose for a clip with no bones', () => {
    expect(computeClipPose({ bones: {} }, 50)).toEqual({});
  });
});

describe('blendPoses', () => {
  it('blends the union of bones from both poses', () => {
    const blended = blendPoses({ a: [0, 0, 0] }, { a: [10, 0, 0], b: [20, 0, 0] }, 0.5);
    expect(blended.a).toEqual([5, 0, 0]);
    expect(blended.b).toEqual([10, 0, 0]); // eases in from rest pose since 'a' pose has no 'b' entry
  });

  it('alpha=0 returns poseA exactly, alpha=1 returns poseB exactly', () => {
    const poseA = { a: [10, 20, 30] };
    const poseB = { a: [40, 50, 60] };
    expect(blendPoses(poseA, poseB, 0)).toEqual({ a: [10, 20, 30] });
    expect(blendPoses(poseA, poseB, 1)).toEqual({ a: [40, 50, 60] });
  });
});

describe('SequencePlayer', () => {
  const testLibrary = {
    CLIP_A: { duration_ms: 100, bones: { x: [{ t: 0, rot: [0, 0, 0] }, { t: 100, rot: [50, 0, 0] }] } },
    CLIP_B: { duration_ms: 100, bones: { x: [{ t: 0, rot: [0, 0, 0] }, { t: 100, rot: [-50, 0, 0] }] } },
  };

  it('advances through a multi-clip sequence and reports finished', () => {
    const player = new SequencePlayer(testLibrary);
    player.loadSequence([
      { clip_name: 'CLIP_A', duration_ms: 100, blend_ms: 0 },
      { clip_name: 'CLIP_B', duration_ms: 100, blend_ms: 20 },
    ]);

    let result;
    let totalMs = 0;
    let sawSecondClip = false;
    while (totalMs < 260) {
      result = player.update(16, 1.0);
      totalMs += 16;
      if (result.currentEntry?.clip_name === 'CLIP_B') sawSecondClip = true;
      if (result.finished) break;
    }
    expect(result.finished).toBe(true);
    expect(sawSecondClip).toBe(true);
  });

  it('respects the speed multiplier', () => {
    const player = new SequencePlayer(testLibrary);
    player.loadSequence([{ clip_name: 'CLIP_A', duration_ms: 100, blend_ms: 0 }]);
    // 50ms of real time * 2x speed = 100ms elapsed -> should finish a 100ms clip
    const result = player.update(50, 2.0);
    expect(result.finished).toBe(true);
  });

  it('reports finished immediately for an empty sequence', () => {
    const player = new SequencePlayer(testLibrary);
    player.loadSequence([]);
    const result = player.update(16, 1.0);
    expect(result.finished).toBe(true);
  });

  it('plays the real generated clip_library.json end-to-end (Module 6 output)', () => {
    const player = new SequencePlayer(clipLibrary);
    player.loadSequence([
      { clip_name: 'CLIP_HOSPITAL', duration_ms: 1000, blend_ms: 150 },
      { clip_name: 'CLIP_WHERE', duration_ms: 700, blend_ms: 150 },
    ]);
    let result;
    let totalMs = 0;
    while (totalMs < 2000) {
      result = player.update(16, 1.0);
      totalMs += 16;
      if (result.finished) break;
    }
    expect(result.finished).toBe(true);
  });
});
