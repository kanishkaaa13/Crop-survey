"use client";

import { AlertTriangle } from "lucide-react";
import { GlassPanel } from "@/components/ui/glass-panel";
import type { DashboardAlert } from "@/types/dashboard";

export function AlertsPanel({ alerts }: { alerts: DashboardAlert[] }) {
  return (
    <GlassPanel className="p-6">
      <div className="mb-4 flex items-center gap-3">
        <AlertTriangle className="h-5 w-5 text-rose-500" />
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-rose-600">Active alerts</p>
          <h2 className="text-xl font-semibold text-rose-950">Pest & disease notices</h2>
        </div>
      </div>

      {alerts.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-200/70 bg-slate-50/80 p-6 text-sm text-slate-600 dark:border-slate-700 dark:bg-slate-900/80 dark:text-slate-300">
          No active alerts are available for the selected data set.
        </div>
      ) : (
        <div className="space-y-4">
          {alerts.map((alert, index) => (
            <div key={`${alert.title}-${index}`} className="rounded-3xl border border-emerald-200/40 bg-emerald-50/80 p-4 shadow-sm shadow-emerald-900/5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <p className="font-semibold text-emerald-950">{alert.title}</p>
                <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700">{alert.source}</span>
              </div>
              <p className="mt-2 text-sm text-slate-600">Crop: {alert.crop_type ?? "Unknown"}</p>
              <p className="mt-1 text-xs uppercase tracking-[0.18em] text-slate-500">Severity: {alert.severity ?? "Moderate"}</p>
              <p className="mt-2 text-xs text-slate-500">{new Date(alert.created_at).toLocaleString()}</p>
            </div>
          ))}
        </div>
      )}
    </GlassPanel>
  );
}
