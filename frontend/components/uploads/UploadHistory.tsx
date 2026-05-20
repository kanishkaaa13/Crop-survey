"use client";

import { UploadPreview } from "@/components/uploads/UploadPreview";
import { GlassPanel } from "@/components/ui/glass-panel";
import { useUploads } from "@/hooks/use-uploads";

export function UploadHistory({ fieldId }: { fieldId?: string | null }) {
  const { uploads, isLoading, isError, error } = useUploads(fieldId);

  return (
    <GlassPanel className="space-y-4 p-6">
      <div>
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Upload history</p>
        <h2 className="mt-2 text-2xl font-semibold tracking-tight">Recent imagery uploads</h2>
        <p className="mt-1 text-sm text-emerald-900/75 dark:text-emerald-200/80">
          Review the latest uploads for the selected field or browse all uploads in your AgroVision workspace.
        </p>
      </div>

      {isLoading ? (
        <p className="text-sm text-emerald-900/70 dark:text-emerald-50/70">Loading uploads...</p>
      ) : null}

      {isError ? (
        <p className="text-sm text-red-600">{(error as Error)?.message ?? "Unable to load uploads."}</p>
      ) : null}

      {uploads.length === 0 && !isLoading ? (
        <div className="rounded-3xl border border-dashed border-emerald-200/80 p-6 text-sm text-emerald-900/80 dark:border-emerald-700/40 dark:text-emerald-100/80">
          No uploads yet. Add imagery to start tracking the field upload pipeline.
        </div>
      ) : null}

      <div className="grid gap-4">
        {uploads.map((upload) => (
          <UploadPreview key={upload.id} upload={upload} />
        ))}
      </div>
    </GlassPanel>
  );
}
