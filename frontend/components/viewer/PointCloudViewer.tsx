"use client";

import { Suspense, useEffect, useMemo, useRef } from "react";
import { Canvas, useLoader } from "@react-three/fiber";
import { Html, OrbitControls, useProgress } from "@react-three/drei";
import { PLYLoader } from "three/examples/jsm/loaders/PLYLoader";
import * as THREE from "three";
import { LoadingOverlay } from "@/components/viewer/LoadingOverlay";

interface PointCloudViewerProps {
  url: string;
  wireframe: boolean;
  resetSignal: number;
  onPointCount?: (count: number) => void;
}

function PointCloudScene({ url, wireframe, resetSignal, onPointCount }: PointCloudViewerProps) {
  const geometry = useLoader(PLYLoader, url);
  const controls = useRef<any>(null);
  const { active, progress } = useProgress();

  const pointCloud = useMemo(() => {
    const position = geometry.getAttribute("position");
    const count = position.count;
    const positions = position.array as Float32Array;

    let minZ = Number.POSITIVE_INFINITY;
    let maxZ = Number.NEGATIVE_INFINITY;

    for (let i = 2; i < positions.length; i += 3) {
      minZ = Math.min(minZ, positions[i]);
      maxZ = Math.max(maxZ, positions[i]);
    }

    const colorArray = new Float32Array(count * 3);
    const range = Math.max(maxZ - minZ, 1e-6);

    for (let i = 0; i < count; i += 1) {
      const z = positions[i * 3 + 2];
      const normalized = (z - minZ) / range;
      const color = new THREE.Color().setHSL(0.65 - normalized * 0.5, 0.75, 0.55);
      colorArray[i * 3] = color.r;
      colorArray[i * 3 + 1] = color.g;
      colorArray[i * 3 + 2] = color.b;
    }

    const cloudGeometry = new THREE.BufferGeometry();
    cloudGeometry.setAttribute("position", position.clone());
    cloudGeometry.setAttribute("color", new THREE.BufferAttribute(colorArray, 3));
    cloudGeometry.computeBoundingSphere();

    return cloudGeometry;
  }, [geometry]);

  useEffect(() => {
    onPointCount?.(geometry.getAttribute("position").count);
  }, [geometry, onPointCount]);

  useEffect(() => {
    if (controls.current) {
      controls.current.reset();
    }
  }, [resetSignal]);

  return (
    <>
      {active && (
        <Html fullscreen>
          <LoadingOverlay progress={progress} />
        </Html>
      )}
      <ambientLight intensity={0.8} />
      <directionalLight position={[8, 12, 4]} intensity={1.1} />
      <points geometry={pointCloud} frustumCulled>
        <pointsMaterial vertexColors size={0.03} sizeAttenuation />
      </points>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow>
        <planeGeometry args={[60, 60]} />
        <meshStandardMaterial color="#111827" roughness={1} metalness={0} />
      </mesh>
      <OrbitControls ref={controls} enablePan enableZoom enableRotate />
    </>
  );
}

export function PointCloudViewer({ url, wireframe, resetSignal, onPointCount }: PointCloudViewerProps) {
  return (
    <div className="relative h-full w-full overflow-hidden rounded-3xl border border-white/10 bg-slate-950">
      <Canvas camera={{ position: [0, 3, 8], fov: 45 }} shadows>
        <Suspense fallback={null}>
          <PointCloudScene url={url} wireframe={wireframe} resetSignal={resetSignal} onPointCount={onPointCount} />
        </Suspense>
      </Canvas>
    </div>
  );
}
