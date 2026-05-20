"use client";

import { GlassPanel } from "@/components/ui/glass-panel";
import type { DashboardUploadItem } from "@/types/dashboard";

const statusStyles: Record<string, string> = {
  pending: "bg-yellow-100 text-yellow-800",
  queued: "bg-sky-100 text-sky-800",
  processing: "bg-emerald-100 text-emerald-800",
  completed: "bg-emerald-100 text-emerald-800",
  failed: "bg-rose-100 text-rose-800",
  error: "bg-rose-100 text-rose-800",
  done: "bg-emerald-100 text-emerald-800",
};

export function RecentUploadsTable({ uploads }: { uploads: DashboardUploadItem[] }) {
  return (
    <GlassPanel className="overflow-hidden p-6">
      <div className="mb-4 flex items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-emerald-700">Recent uploads</p>
          <h2 className="mt-2 text-xl font-semibold text-emerald-950">Last 10 assets</h2>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-slate-200 text-left text-sm text-slate-700">
          <thead>
            <tr>
              <th className="px-3 py-3 font-medium">Filename</th>
              <th className="px-3 py-3 font-medium">Field</th>
              <th className="px-3 py-3 font-medium">Status</th>
              <th className="px-3 py-3 font-medium">Uploaded</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200">
            {uploads.map((upload) => (
              <tr key={upload.id} className="transition hover:bg-slate-50/70 dark:hover:bg-slate-800/60">
                <td className="px-3 py-4 font-medium text-slate-900 dark:text-slate-100">{upload.original_filename}</td>
                <td className="px-3 py-4 text-slate-600 dark:text-slate-300">{upload.field_id ?? "Unassigned"}</td>
                <td className="px-3 py-4">
                  <span className={`inline-flex rounded-full px-3 py-1 text-xs font-semibold ${statusStyles[upload.status] ?? "bg-slate-100 text-slate-800"}`}>
                    {upload.status}
                  </span>
                </td>
                <td className="px-3 py-4 text-slate-600 dark:text-slate-300">{new Date(upload.created_at).toLocaleDateString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </GlassPanel>
  );
}
