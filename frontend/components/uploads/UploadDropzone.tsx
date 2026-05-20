"use client";

import { useCallback } from "react";
import { useDropzone } from "react-dropzone";
import { UploadCloud } from "lucide-react";

import { Button } from "@/components/ui/button";
import { GlassPanel } from "@/components/ui/glass-panel";
import { useUploads } from "@/hooks/use-uploads";
import type { UploadCreatePayload } from "@/types/upload";

export function UploadDropzone({ fieldId }: { fieldId?: string | null }) {
  const { createUploadMutation } = useUploads(fieldId);

  const onDrop = useCallback(
    async (acceptedFiles: File[]) => {
      if (acceptedFiles.length === 0) {
        return;
      }

      const payload: UploadCreatePayload = {
        file: acceptedFiles[0],
        field_id: fieldId ?? undefined
      };

      await createUploadMutation.mutateAsync(payload);
    },
    [createUploadMutation, fieldId]
  );

  const { getRootProps, getInputProps, isDragActive, open } = useDropzone({
    onDrop,
    multiple: false,
    accept: {
      "image/*": []
    },
    noClick: true,
    noKeyboard: true
  });

  return (
    <GlassPanel className="space-y-4 p-6">
      <div>
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Image upload</p>
        <h2 className="mt-2 text-2xl font-semibold tracking-tight">Upload field imagery</h2>
        <p className="mt-1 text-sm text-emerald-900/75 dark:text-emerald-200/80">
          Drag an image onto the zone or click to choose a file. The selected field will be linked to the upload.
        </p>
      </div>

      <div
        {...getRootProps()}
        className={
          "rounded-[32px] border border-dashed p-8 text-center transition " +
          (isDragActive
            ? "border-emerald-400 bg-emerald-50/70 dark:border-emerald-300/40 dark:bg-emerald-950/10"
            : "border-emerald-200/80 bg-white/80 hover:border-emerald-300 dark:border-emerald-700/40 dark:bg-card/80")
        }
      >
        <input {...getInputProps()} />
        <UploadCloud className="mx-auto h-12 w-12 text-emerald-700" />
        <p className="mt-4 text-sm font-semibold text-emerald-950 dark:text-emerald-50">Drop or choose a file</p>
        <p className="mt-2 text-sm text-emerald-900/70 dark:text-emerald-200/70">
          Supported formats: JPEG, PNG, TIFF. Use the selected field from the field list to connect uploads.
        </p>
      </div>

      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="text-sm text-emerald-900/75 dark:text-emerald-200/80">
          {fieldId ? `Uploading to field ${fieldId}` : "No field selected — uploads will remain unassigned."}
        </div>
        <Button type="button" onClick={open} disabled={createUploadMutation.isLoading}>
          {createUploadMutation.isLoading ? "Uploading..." : "Choose image"}
        </Button>
      </div>

      {createUploadMutation.error ? (
        <p className="text-sm text-red-600">{(createUploadMutation.error as Error)?.message ?? "Upload failed."}</p>
      ) : null}
    </GlassPanel>
  );
}
