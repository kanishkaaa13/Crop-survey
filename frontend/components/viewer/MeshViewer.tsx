"use client";

import { Suspense, useEffect, useRef } from "react";
import { Canvas, useLoader } from "@react-three/fiber";
import { Html, OrbitControls, useProgress } from "@react-three/drei";
import { OBJLoader } from "three/examples/jsm/loaders/OBJLoader";
import { LoadingOverlay } from "@/components/viewer/LoadingOverlay";

interface MeshViewerProps {
  objUrl: string;
  mtlUrl?: string;
  wireframe: boolean;
  resetSignal: number;
  onMeshLoaded?: () => void;
}

function MeshScene({ objUrl, wireframe, resetSignal, onMeshLoaded }: MeshViewerProps) {
  const object = useLoader(OBJLoader, objUrl);
  const controls = useRef<any>(null);
  const { active, progress } = useProgress();

  useEffect(() => {
    object.traverse((child: any) => {
      if (child.isMesh) {
        child.material.wireframe = wireframe;
        child.castShadow = true;
        child.receiveShadow = true;
      }
    });
    onMeshLoaded?.();
  }, [object, wireframe, onMeshLoaded]);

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
      <ambientLight intensity={0.7} />
      <directionalLight position={[10, 12, 10]} intensity={1.0} />
      <primitive object={object} dispose={null} />
      <gridHelper args={[40, 40, "#6b7280", "#374151"]} />
      <OrbitControls ref={controls} enablePan enableZoom enableRotate />
    </>
  );
}

export function MeshViewer({ objUrl, wireframe, resetSignal, onMeshLoaded }: MeshViewerProps) {
  return (
    <div className="relative h-full w-full overflow-hidden rounded-3xl border border-white/10 bg-slate-950">
      <Canvas camera={{ position: [0, 4, 10], fov: 45 }} shadows>
        <Suspense fallback={null}>
          <MeshScene objUrl={objUrl} wireframe={wireframe} resetSignal={resetSignal} onMeshLoaded={onMeshLoaded} />
        </Suspense>
      </Canvas>
    </div>
  );
}
