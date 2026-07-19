/**
 * Top-level avatar viewport. Wires together:
 *   - the Canvas + lighting + camera (react-three-fiber)
 *   - HumanoidRig (the procedurally-built rig)
 *   - SequencePlayer (animationEngine.js) driven every frame via useFrame
 *   - useAvatarStore (zustand) for the current sequence/speed/theme
 *
 * Usage (Module 7's Translator page):
 *   <AvatarStage />
 *   useAvatarStore.getState().playSequence(translationResult.animation_sequence)
 */
import React, { useRef, useMemo, useEffect, useCallback } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls } from '@react-three/drei';

import HumanoidRig from './HumanoidRig';
import { SequencePlayer, DEG2RAD } from './animationEngine';
import { useAvatarStore, AVATAR_THEMES } from '../context/avatarStore';
import clipLibrary from '../assets/animations/clip_library.json';

const IDLE_SEQUENCE = [{ clip_name: 'CLIP_IDLE', duration_ms: 2000, blend_ms: 300 }];

function AnimationDriver({ rigRef }) {
  const playerRef = useRef(new SequencePlayer(clipLibrary));
  const idlePlayerRef = useRef(new SequencePlayer(clipLibrary));
  const sequence = useAvatarStore((s) => s.sequence);
  const speed = useAvatarStore((s) => s.speed);
  const accessibility = useAvatarStore((s) => s.accessibilityOptions);
  const advanceClip = useAvatarStore((s) => s.advanceClip);
  const lastSequenceRef = useRef(null);

  useEffect(() => {
    idlePlayerRef.current.loadSequence(IDLE_SEQUENCE);
  }, []);

  useEffect(() => {
    if (sequence !== lastSequenceRef.current) {
      lastSequenceRef.current = sequence;
      if (sequence && sequence.length > 0) {
        playerRef.current.loadSequence(sequence);
      }
    }
  }, [sequence]);

  const applyPoseToRig = useCallback((pose) => {
    const bones = rigRef.current?.bones;
    if (!bones) return;
    for (const [boneName, rotDeg] of Object.entries(pose)) {
      const boneGroup = bones[boneName];
      if (!boneGroup) continue;
      boneGroup.rotation.set(
        rotDeg[0] * DEG2RAD, rotDeg[1] * DEG2RAD, rotDeg[2] * DEG2RAD, 'XYZ',
      );
    }
  }, [rigRef]);

  useFrame((_, delta) => {
    const deltaMs = delta * 1000;
    const reduceMotion = accessibility?.reduce_motion;
    const effectiveSpeed = reduceMotion ? Math.min(speed, 0.6) : speed;

    const mainResult = playerRef.current.update(deltaMs, effectiveSpeed);

    if (!mainResult.finished) {
      applyPoseToRig(mainResult.pose);
    } else {
      const idleResult = idlePlayerRef.current.update(deltaMs, 1.0);
      if (idleResult.finished) {
        idlePlayerRef.current.loadSequence(IDLE_SEQUENCE);
      } else {
        applyPoseToRig(idleResult.pose);
      }
      if (lastSequenceRef.current && lastSequenceRef.current.length > 0) {
        advanceClip();
        lastSequenceRef.current = null;
      }
    }
  });

  return null;
}

export default function AvatarStage({ height = '480px' }) {
  const rigRef = useRef(null);
  const themeName = useAvatarStore((s) => s.theme);
  const accessibility = useAvatarStore((s) => s.accessibilityOptions);

  const themeColors = AVATAR_THEMES[themeName] || AVATAR_THEMES.default;
  const backgroundColor = accessibility?.high_contrast ? '#000000' : '#e5e9f0';

  const theme = useMemo(() => ({
    colorOverrides: {
      head: themeColors.skin, left_hand: themeColors.skin, right_hand: themeColors.skin,
      chest: themeColors.clothing, spine: themeColors.clothing, hips: themeColors.clothing,
    },
  }), [themeColors]);

  return (
    <div style={{ width: '100%', height, background: backgroundColor, borderRadius: '12px', overflow: 'hidden' }}>
      <Canvas shadows camera={{ position: [0, 0.3, 1.6], fov: 40 }}>
        <ambientLight intensity={accessibility?.high_contrast ? 0.9 : 0.6} />
        <directionalLight
          position={[2, 3, 2]} intensity={1.1} castShadow
          shadow-mapSize-width={1024} shadow-mapSize-height={1024}
        />
        <HumanoidRig ref={rigRef} theme={theme} />
        <AnimationDriver rigRef={rigRef} />
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow>
          <planeGeometry args={[4, 4]} />
          <meshStandardMaterial color={accessibility?.high_contrast ? '#222' : '#cfd6e0'} />
        </mesh>
        <OrbitControls enablePan={false} minDistance={0.8} maxDistance={3} target={[0, 0.35, 0]} />
      </Canvas>
    </div>
  );
}
