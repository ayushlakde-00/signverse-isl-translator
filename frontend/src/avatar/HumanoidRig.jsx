/**
 * Builds the humanoid rig's Three.js scene graph procedurally from
 * rig_definition.json — no external GLB/FBX model is loaded. Each bone
 * becomes a <group> (the "joint", which the animation engine rotates) with
 * a primitive mesh as its visible child. Bone groups are collected into
 * `bonesRef.current` (a plain object: boneName -> THREE.Group) so
 * AvatarStage can apply the animation engine's computed pose every frame
 * without prop-drilling refs down through the whole hierarchy.
 */
import React, { useMemo, forwardRef, useImperativeHandle, useRef } from 'react';
import rigDefinition from '../assets/models/rig_definition.json';

function buildChildrenMap(bones) {
  const childrenByParent = {};
  for (const [name, bone] of Object.entries(bones)) {
    const parent = bone.parent;
    if (!childrenByParent[parent]) childrenByParent[parent] = [];
    childrenByParent[parent].push(name);
  }
  return childrenByParent;
}

function BoneGeometry({ geometry, color }) {
  const { type, args } = geometry;
  const material = <meshStandardMaterial color={color} roughness={0.6} metalness={0.05} />;

  if (type === 'box') {
    return <mesh castShadow receiveShadow><boxGeometry args={args} />{material}</mesh>;
  }
  if (type === 'sphere') {
    return <mesh castShadow receiveShadow><sphereGeometry args={[...args, 16, 16]} />{material}</mesh>;
  }
  if (type === 'cylinder') {
    // args: [radiusTop, radiusBottom, height] -> offset mesh so it extends
    // downward from the joint origin (matches the position offsets in rig_definition.json)
    const height = args[2];
    return (
      <mesh castShadow receiveShadow position={[0, -height / 2, 0]}>
        <cylinderGeometry args={[args[0], args[1], height, 12]} />
        {material}
      </mesh>
    );
  }
  return null;
}

/**
 * Recursive bone node: a <group> at the bone's local position (this group
 * is what the animation engine rotates), containing its visible geometry
 * plus recursively-rendered children bones.
 */
function BoneNode({ name, bones, childrenByParent, theme, bonesRef }) {
  const bone = bones[name];
  const children = childrenByParent[name] || [];
  const color = theme?.colorOverrides?.[name] || bone.color;

  return (
    <group
      position={bone.position}
      ref={(el) => {
        if (el) bonesRef.current[name] = el;
      }}
    >
      <BoneGeometry geometry={bone.geometry} color={color} />
      {children.map((childName) => (
        <BoneNode
          key={childName}
          name={childName}
          bones={bones}
          childrenByParent={childrenByParent}
          theme={theme}
          bonesRef={bonesRef}
        />
      ))}
    </group>
  );
}

/**
 * Public component. Ref exposes `{ bones: {name: THREE.Group} }` so parent
 * components (AvatarStage) can read/write bone rotations directly each frame.
 */
const HumanoidRig = forwardRef(function HumanoidRig({ theme }, ref) {
  const bonesRef = useRef({});
  const childrenByParent = useMemo(() => buildChildrenMap(rigDefinition.bones), []);
  const rootBoneName = rigDefinition.root_bone;

  useImperativeHandle(ref, () => ({
    get bones() {
      return bonesRef.current;
    },
  }));

  return (
    <group position={[0, -rigDefinition.ground_offset, 0]}>
      <BoneNode
        name={rootBoneName}
        bones={rigDefinition.bones}
        childrenByParent={childrenByParent}
        theme={theme}
        bonesRef={bonesRef}
      />
    </group>
  );
});

export default HumanoidRig;
export { rigDefinition };
