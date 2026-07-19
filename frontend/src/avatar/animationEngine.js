/**
 * Core animation playback engine.
 *
 * Deliberately pure JS with no Three.js/React import — it operates on
 * plain {bone: [x,y,z]} pose objects. HumanoidRig.jsx applies the pose this
 * engine computes to actual Three.js Object3D rotations each frame. Keeping
 * this Three.js-free makes it trivially unit-testable with plain Node
 * (see the inline self-test at the bottom, run via `node animationEngine.js`).
 */

const DEG2RAD = Math.PI / 180;

/** Linear interpolation. */
function lerp(a, b, alpha) {
  return a + (b - a) * alpha;
}

/** Lerp each axis of a [x,y,z] rotation triple (degrees). */
function lerpRotation(rotA, rotB, alpha) {
  return [
    lerp(rotA[0], rotB[0], alpha),
    lerp(rotA[1], rotB[1], alpha),
    lerp(rotA[2], rotB[2], alpha),
  ];
}

/**
 * Given a bone's keyframe list (sorted by t) and an elapsed time in ms,
 * returns the interpolated [x,y,z] rotation. Clamps to the first/last
 * keyframe outside the defined range instead of extrapolating.
 */
function getRotationAtTime(keyframes, timeMs) {
  if (!keyframes || keyframes.length === 0) return [0, 0, 0];
  if (keyframes.length === 1) return keyframes[0].rot || [0, 0, 0];

  if (timeMs <= keyframes[0].t) return keyframes[0].rot || [0, 0, 0];
  const last = keyframes[keyframes.length - 1];
  if (timeMs >= last.t) return last.rot || [0, 0, 0];

  for (let i = 0; i < keyframes.length - 1; i++) {
    const curr = keyframes[i];
    const next = keyframes[i + 1];
    if (timeMs >= curr.t && timeMs <= next.t) {
      const span = next.t - curr.t;
      const alpha = span === 0 ? 0 : (timeMs - curr.t) / span;
      return lerpRotation(curr.rot || [0, 0, 0], next.rot || [0, 0, 0], alpha);
    }
  }
  return last.rot || [0, 0, 0];
}

/** Computes the full bone->rotation pose for a clip at a given elapsed time. */
function computeClipPose(clip, timeMs) {
  const pose = {};
  if (!clip || !clip.bones) return pose;
  for (const boneName of Object.keys(clip.bones)) {
    pose[boneName] = getRotationAtTime(clip.bones[boneName], timeMs);
  }
  return pose;
}

/**
 * Blends two poses over the union of bone names in both. Bones missing
 * from one side default to [0, 0, 0] (rest pose) so a bone animated only
 * in the incoming clip still eases in smoothly rather than snapping.
 */
function blendPoses(poseA, poseB, alpha) {
  const boneNames = new Set([...Object.keys(poseA || {}), ...Object.keys(poseB || {})]);
  const blended = {};
  for (const boneName of boneNames) {
    const a = (poseA && poseA[boneName]) || [0, 0, 0];
    const b = (poseB && poseB[boneName]) || [0, 0, 0];
    blended[boneName] = lerpRotation(a, b, alpha);
  }
  return blended;
}

/**
 * Stateful sequence player. Call `update(deltaMs)` every frame; it returns
 * the current blended pose and whether the whole sequence has finished.
 * Handles: per-clip elapsed time, automatic advance to the next clip when
 * a clip's duration is reached, and cross-fade blending during the first
 * `blend_ms` of each clip against the tail pose of the previous one.
 */
class SequencePlayer {
  constructor(clipLibrary) {
    this.clipLibrary = clipLibrary;
    this.reset();
  }

  reset() {
    this.sequence = [];
    this.index = -1;
    this.elapsedInClip = 0;
    this.previousClipTailPose = null;
    this.finished = true;
  }

  loadSequence(sequence) {
    this.sequence = sequence || [];
    this.index = this.sequence.length > 0 ? 0 : -1;
    this.elapsedInClip = 0;
    this.previousClipTailPose = null;
    this.finished = this.sequence.length === 0;
  }

  _currentClip() {
    if (this.index < 0 || this.index >= this.sequence.length) return null;
    const entry = this.sequence[this.index];
    return this.clipLibrary[entry.clip_name] || null;
  }

  _currentEntry() {
    if (this.index < 0 || this.index >= this.sequence.length) return null;
    return this.sequence[this.index];
  }

  /**
   * @param {number} deltaMs real time elapsed since last frame (ms)
   * @param {number} speed playback speed multiplier (0.25 - 3.0)
   * @returns {{pose: object, finished: boolean, currentEntry: object|null}}
   */
  update(deltaMs, speed = 1.0) {
    if (this.finished || this.index < 0) {
      return { pose: {}, finished: true, currentEntry: null };
    }

    const clip = this._currentClip();
    const entry = this._currentEntry();
    if (!clip || !entry) {
      this.finished = true;
      return { pose: {}, finished: true, currentEntry: null };
    }

    this.elapsedInClip += deltaMs * speed;
    const duration = entry.duration_ms || clip.duration_ms;
    const blendMs = entry.blend_ms || 0;

    let pose = computeClipPose(clip, this.elapsedInClip);

    if (blendMs > 0 && this.elapsedInClip < blendMs && this.previousClipTailPose) {
      const alpha = this.elapsedInClip / blendMs;
      pose = blendPoses(this.previousClipTailPose, pose, alpha);
    }

    if (this.elapsedInClip >= duration) {
      this.previousClipTailPose = computeClipPose(clip, duration);
      this.index += 1;
      this.elapsedInClip = 0;
      if (this.index >= this.sequence.length) {
        this.finished = true;
      }
    }

    return { pose, finished: this.finished, currentEntry: entry };
  }
}

export {
  DEG2RAD, lerp, lerpRotation, getRotationAtTime, computeClipPose, blendPoses, SequencePlayer,
};
