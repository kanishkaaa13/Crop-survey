"use client";

import { env } from "@/lib/env";
import type { Upload } from "@/types/upload";

function resolveThumbnailUrl(path: string | null): string | null {
  if (!path) {
    return null;
  }

  if (path.startsWith("http")) {
    return path;
  }

  return `${env.NEXT_PUBLIC_API_BASE_URL}${path}`;
}

export function UploadPreview({ upload }: { upload: Upload }) {
  const thumbnailUrl = resolveThumbnailUrl(upload.thumbnail_path);

  return (
    <div className="rounded-3xl border border-emerald-200/80 bg-white/80 p-4 shadow-sm dark:border-emerald-700/40 dark:bg-card/80">
      <div className="flex items-start gap-4">
        <div className="min-h-[96px] min-w-[96px] overflow-hidden rounded-3xl bg-emerald-50/90 dark:bg-emerald-950/20">
          {thumbnailUrl ? (
            <img src={thumbnailUrl} alt={upload.original_filename} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center px-3 text-xs uppercase tracking-[0.25em] text-emerald-900/50 dark:text-emerald-100/40">
              No preview
            </div>
          )}
        </div>
        <div className="flex-1 space-y-2">
          <div className="flex flex-wrap items-center gap-2 text-sm font-semibold text-emerald-950 dark:text-emerald-50">
            <span>{upload.original_filename}</span>
            <span className="rounded-full bg-emerald-100 px-2 py-1 text-[10px] uppercase tracking-[0.26em] text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-200">
              {upload.status}
            </span>
          </div>
          <p className="text-sm text-emerald-900/75 dark:text-emerald-200/80">{upload.mime_type}</p>
          <p className="text-sm text-emerald-900/75 dark:text-emerald-200/80">Size: {Math.round(upload.file_size_bytes / 1024)} KB</p>
          {upload.error_message ? <p className="text-sm text-red-600">Error: {upload.error_message}</p> : null}
          <a
            href={`${env.NEXT_PUBLIC_API_BASE_URL}${upload.stored_path}`}
            className="text-sm font-medium text-emerald-700 underline-offset-2 hover:underline dark:text-emerald-200"
            target="_blank"
            rel="noreferrer"
          >
            View file
          </a>
        </div>
      </div>
    </div>
  );
}
