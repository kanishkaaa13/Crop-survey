"use client";

import { BarChart3, Seedling, Sparkles } from "lucide-react";

import { GlassPanel } from "@/components/ui/glass-panel";
import type { FieldAnalytics } from "@/types/analytics";

export function CropStageCard({ analytics }: { analytics?: FieldAnalytics }) {
  return (
    <GlassPanel className="space-y-4 p-6">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Crop stage</p>
          <h3 className="mt-2 text-xl font-semibold text-emerald-950 dark:text-emerald-50">Current growth estimate</h3>
        </div>
        <Seedling className="h-8 w-8 text-emerald-700" />
      </div>

      {analytics ? (
        <div className="space-y-4">
          <div className="rounded-3xl border border-emerald-200/80 bg-white/90 p-4 text-sm dark:border-emerald-700/40 dark:bg-card/80">
            <p className="text-xs uppercase tracking-[0.24em] text-emerald-700/80">Stage</p>
            <p className="mt-2 text-2xl font-semibold text-emerald-950 dark:text-emerald-50">{analytics.crop_stage}</p>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div className="rounded-3xl border border-emerald-200/80 bg-white/90 p-4 text-sm dark:border-emerald-700/40 dark:bg-card/80">
              <p className="text-xs uppercase tracking-[0.24em] text-emerald-700/80">Days to harvest</p>
              <p className="mt-2 text-xl font-semibold text-emerald-950 dark:text-emerald-50">{analytics.days_to_harvest}</p>
            </div>
            <div className="rounded-3xl border border-emerald-200/80 bg-white/90 p-4 text-sm dark:border-emerald-700/40 dark:bg-card/80">
              <p className="text-xs uppercase tracking-[0.24em] text-emerald-700/80">NDVI average</p>
              <p className="mt-2 text-xl font-semibold text-emerald-950 dark:text-emerald-50">{analytics.ndvi_average.toFixed(2)}</p>
            </div>
          </div>
          <div className="rounded-3xl border border-emerald-200/80 bg-white/90 p-4 text-sm dark:border-emerald-700/40 dark:bg-card/80">
            <div className="flex items-center gap-2 text-emerald-900 dark:text-emerald-100">
              <BarChart3 className="h-5 w-5" />
              <span className="font-medium">Health score</span>
            </div>
            <div className="mt-3 h-3 overflow-hidden rounded-full bg-emerald-100 dark:bg-emerald-900/40">
              <div
                className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-lime-400"
                style={{ width: `${Math.min(Math.max(analytics.health_score * 100, 5), 100)}%` }}
              />
            </div>
            <p className="mt-3 text-sm text-emerald-900/80 dark:text-emerald-200/80">{(analytics.health_score * 100).toFixed(0)}% crop health</p>
          </div>
        </div>
      ) : (
        <div className="rounded-3xl border border-emerald-200/80 bg-white/90 p-6 text-sm text-emerald-900 dark:border-emerald-700/40 dark:bg-card/80 dark:text-emerald-100">
          Select a field to surface crop stage, projected harvest timing, and NDVI-based health guidance.
        </div>
      )}
    </GlassPanel>
  );
}
