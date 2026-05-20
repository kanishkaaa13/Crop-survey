"use client";

import { Suspense, useMemo, useState } from "react";
import { useAnalysisResult } from "@/hooks/use-analysis-result";
import { useBackendAccessToken } from "@/hooks/use-access-token";
import { MeshViewer } from "@/components/viewer/MeshViewer";
import { PointCloudViewer } from "@/components/viewer/PointCloudViewer";
import { ViewerControls } from "@/components/viewer/ViewerControls";
import { LoadingOverlay } from "@/components/viewer/LoadingOverlay";

interface ViewerPageClientProps {
  analysisId: string;
}

export function ViewerPageClient({ analysisId }: ViewerPageClientProps) {
  const token = useBackendAccessToken();
  const { data, isLoading, error } = useAnalysisResult(analysisId);
  const [wireframe, setWireframe] = useState(false);
  const [showPointCloud, setShowPointCloud] = useState(true);
  const [showMesh, setShowMesh] = useState(true);
  const [resetSignal, setResetSignal] = useState(0);
  const [pointCount, setPointCount] = useState<number | null>(null);

  const pointCloudUrl = data?.artifact_paths?.point_cloud;
  const meshUrl = data?.artifact_paths?.mesh;
  const mtlUrl = data?.artifact_paths?.mtl;

  const hasPointCloud = Boolean(pointCloudUrl);
  const hasMesh = Boolean(meshUrl);

  const viewerMode = useMemo(() => {
    if (showPointCloud && hasPointCloud) {
      return "point-cloud";
    }
    if (showMesh && hasMesh) {
      return "mesh";
    }
    return hasPointCloud ? "point-cloud" : hasMesh ? "mesh" : "none";
  }, [showMesh, showPointCloud, hasMesh, hasPointCloud]);

  const handleFullscreen = () => {
    if (document.fullscreenElement) {
      document.exitFullscreen();
      return;
    }

    document.documentElement.requestFullscreen().catch(() => {
      console.warn("Unable to enter fullscreen mode");
    });
  };

  const handleReset = () => setResetSignal((state) => state + 1);

  if (!token) {
    return (
      <div className="min-h-screen bg-slate-950 px-6 py-10 text-white">
        <div className="mx-auto max-w-3xl rounded-3xl border border-white/10 bg-slate-900/80 p-8 shadow-2xl shadow-black/30">
          <h1 className="text-2xl font-semibold">3D Viewer</h1>
          <p className="mt-4 text-slate-300">Authenticate to access the viewer and analysis artifacts.</p>
        </div>
      </div>
    );
  }

  if (isLoading) {
    return <LoadingOverlay message="Fetching analysis details..." progress={20} />;
  }

  if (error || !data) {
    return (
      <div className="min-h-screen bg-slate-950 px-6 py-10 text-white">
        <div className="mx-auto max-w-3xl rounded-3xl border border-red-500/20 bg-slate-900/80 p-8 text-red-200 shadow-2xl shadow-black/30">
          <h1 className="text-2xl font-semibold">Unable to load viewer</h1>
          <p className="mt-4 text-slate-300">There was an error loading analysis result &mdash; please verify the analysis ID or try again later.</p>
          <pre className="mt-4 rounded-xl bg-slate-950/60 p-4 text-xs text-slate-300">{error?.message}</pre>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-slate-950 px-4 py-6 sm:px-6 lg:px-10">
      <div className="mb-6 flex flex-col gap-4 rounded-3xl border border-white/10 bg-slate-900/80 p-6 shadow-2xl shadow-black/20">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.24em] text-emerald-300/80">Analysis Viewer</p>
            <h1 className="mt-2 text-3xl font-semibold text-white">Artifact {data.id}</h1>
            <p className="mt-2 max-w-2xl text-sm text-slate-300">
              Visualize photogrammetry, point clouds, and mesh exports for the selected analysis job.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <span className="rounded-full bg-slate-800/80 px-3 py-2 text-sm text-slate-200">Status: {data.status}</span>
            <span className="rounded-full bg-slate-800/80 px-3 py-2 text-sm text-slate-200">Type: {data.analysis_type}</span>
          </div>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[1.8fr_1fr]">
        <div className="relative min-h-[680px] rounded-3xl bg-slate-900/80 p-4 shadow-2xl shadow-black/20">
          <div className="absolute left-4 top-4 z-10">
            <ViewerControls
              wireframe={wireframe}
              showPointCloud={showPointCloud}
              showMesh={showMesh}
              onToggleWireframe={() => setWireframe((value) => !value)}
              onTogglePointCloud={() => setShowPointCloud((value) => !value)}
              onToggleMesh={() => setShowMesh((value) => !value)}
              onResetCamera={handleReset}
              onFullscreen={handleFullscreen}
            />
          </div>

          <div className="h-full pt-24">
            {viewerMode === "point-cloud" && pointCloudUrl ? (
              <PointCloudViewer url={pointCloudUrl} wireframe={wireframe} resetSignal={resetSignal} onPointCount={setPointCount} />
            ) : viewerMode === "mesh" && meshUrl ? (
              <MeshViewer objUrl={meshUrl} mtlUrl={mtlUrl} wireframe={wireframe} resetSignal={resetSignal} onMeshLoaded={() => null} />
            ) : (
              <div className="flex h-full items-center justify-center rounded-3xl border border-dashed border-slate-700 bg-slate-950/60 p-10 text-center text-slate-300">
                <div>
                  <p className="text-xl font-semibold text-white">No 3D asset available</p>
                  <p className="mt-2 text-sm text-slate-400">This analysis result does not contain a point cloud or mesh artifact.</p>
                </div>
              </div>
            )}
          </div>
        </div>

        <aside className="space-y-6 rounded-3xl border border-white/10 bg-slate-900/80 p-6 shadow-2xl shadow-black/20">
          <div className="space-y-3">
            <h2 className="text-xl font-semibold text-white">Analysis metadata</h2>
            <dl className="grid gap-3 text-sm text-slate-300 sm:grid-cols-2">
              <div className="rounded-2xl bg-slate-950/70 p-4">
                <dt className="text-xs uppercase tracking-[0.24em] text-slate-500">Created</dt>
                <dd className="mt-2 font-medium text-white">{new Date(data.created_at).toLocaleDateString()}</dd>
              </div>
              <div className="rounded-2xl bg-slate-950/70 p-4">
                <dt className="text-xs uppercase tracking-[0.24em] text-slate-500">Capture</dt>
                <dd className="mt-2 font-medium text-white">{data.result_payload?.capture_date ?? "Unknown"}</dd>
              </div>
              <div className="rounded-2xl bg-slate-950/70 p-4">
                <dt className="text-xs uppercase tracking-[0.24em] text-slate-500">Point count</dt>
                <dd className="mt-2 font-medium text-white">{pointCount ? pointCount.toLocaleString() : "Unavailable"}</dd>
              </div>
              <div className="rounded-2xl bg-slate-950/70 p-4">
                <dt className="text-xs uppercase tracking-[0.24em] text-slate-500">Area</dt>
                <dd className="mt-2 font-medium text-white">{data.result_payload?.field_area ?? "Unknown"}</dd>
              </div>
            </dl>
          </div>

          <div className="space-y-3 rounded-3xl border border-slate-800 bg-slate-950/60 p-4">
            <h3 className="text-lg font-semibold text-white">Artifact links</h3>
            <ul className="space-y-3 text-sm text-slate-300">
              {pointCloudUrl && (
                <li>
                  <a href={pointCloudUrl} target="_blank" rel="noreferrer" className="text-emerald-300 hover:text-emerald-200">
                    Download point cloud asset
                  </a>
                </li>
              )}
              {meshUrl && (
                <li>
                  <a href={meshUrl} target="_blank" rel="noreferrer" className="text-emerald-300 hover:text-emerald-200">
                    Download mesh object
                  </a>
                </li>
              )}
              {mtlUrl && (
                <li>
                  <a href={mtlUrl} target="_blank" rel="noreferrer" className="text-emerald-300 hover:text-emerald-200">
                    Download materials file
                  </a>
                </li>
              )}
            </ul>
          </div>
        </aside>
      </div>
    </div>
  );
}
