"use client";

import { ArrowClockwise, Expand, Eye, EyeOff, Frame } from "lucide-react";
import { motion } from "framer-motion";

interface ViewerControlsProps {
  wireframe: boolean;
  showPointCloud: boolean;
  showMesh: boolean;
  onToggleWireframe: () => void;
  onTogglePointCloud: () => void;
  onToggleMesh: () => void;
  onResetCamera: () => void;
  onFullscreen: () => void;
}

export function ViewerControls({
  wireframe,
  showPointCloud,
  showMesh,
  onToggleWireframe,
  onTogglePointCloud,
  onToggleMesh,
  onResetCamera,
  onFullscreen,
}: ViewerControlsProps) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="pointer-events-auto z-20 flex flex-wrap gap-2 rounded-3xl border border-white/10 bg-slate-950/80 p-3 shadow-2xl shadow-black/20 backdrop-blur"
    >
      <button
        type="button"
        onClick={onResetCamera}
        className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-2 text-sm font-medium text-white transition hover:bg-white/20"
      >
        <ArrowClockwise size={16} /> Reset View
      </button>

      <button
        type="button"
        onClick={onFullscreen}
        className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-2 text-sm font-medium text-white transition hover:bg-white/20"
      >
        <Expand size={16} /> Fullscreen
      </button>

      <button
        type="button"
        onClick={onToggleWireframe}
        className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-2 text-sm font-medium text-white transition hover:bg-white/20"
      >
        <Frame size={16} /> {wireframe ? "Solid" : "Wireframe"}
      </button>

      <button
        type="button"
        onClick={onTogglePointCloud}
        className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-2 text-sm font-medium text-white transition hover:bg-white/20"
      >
        {showPointCloud ? <Eye size={16} /> : <EyeOff size={16} />} Point Cloud
      </button>

      <button
        type="button"
        onClick={onToggleMesh}
        className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-2 text-sm font-medium text-white transition hover:bg-white/20"
      >
        {showMesh ? <Eye size={16} /> : <EyeOff size={16} />} Mesh
      </button>
    </motion.div>
  );
}
