"use client";

import { GlassPanel } from "@/components/ui/glass-panel";
import { KPIGrid } from "@/components/dashboard/KPIGrid";
import { HealthTrendChart } from "@/components/dashboard/HealthTrendChart";
import { DiseaseFrequencyChart } from "@/components/dashboard/DiseaseFrequencyChart";
import { RecentUploadsTable } from "@/components/dashboard/RecentUploadsTable";
import { AlertsPanel } from "@/components/dashboard/AlertsPanel";
import { useDashboardSummary } from "@/hooks/use-dashboard-summary";

export default function DashboardPage() {
  const summaryQuery = useDashboardSummary();

  return (
    <main className="space-y-8">
      <section className="space-y-2">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700">Enterprise analytics</p>
        <h1 className="text-4xl font-semibold tracking-tight">AgroVision dashboard</h1>
        <p className="max-w-3xl text-sm text-emerald-900/70">
          Monitor crop health, uploads, and active analysis workload across your enterprise operations.
        </p>
      </section>

      {summaryQuery.isLoading ? (
        <GlassPanel className="p-10 text-center text-slate-700">Loading enterprise metrics…</GlassPanel>
      ) : summaryQuery.isError ? (
        <GlassPanel className="p-10 text-center text-rose-700">{summaryQuery.error?.message}</GlassPanel>
      ) : summaryQuery.data ? (
        <>
          <KPIGrid summary={summaryQuery.data} />

          <div className="grid gap-6 xl:grid-cols-[2fr_1fr]">
            <div className="space-y-6">
              <HealthTrendChart history={summaryQuery.data.health_trend} />
              <DiseaseFrequencyChart data={summaryQuery.data.disease_frequency} />
            </div>
            <AlertsPanel alerts={summaryQuery.data.recent_alerts} />
          </div>

          <RecentUploadsTable uploads={summaryQuery.data.recent_uploads} />
        </>
      ) : null}
    </main>
  );
}
