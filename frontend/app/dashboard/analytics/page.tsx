"use client";

import { useMemo } from "react";

import { CropStageCard } from "@/components/analytics/CropStageCard";
import { HealthChart } from "@/components/analytics/HealthChart";
import { WeatherOverlay } from "@/components/maps/WeatherOverlay";
import { useAnalytics } from "@/hooks/use-analytics";
import { useFieldStore } from "@/store/field-store";
import { useFields } from "@/hooks/use-fields";

export default function DashboardAnalyticsPage() {
  const selectedFieldId = useFieldStore((state) => state.selectedFieldId);
  const { fields } = useFields();
  const analyticsQuery = useAnalytics(selectedFieldId);

  const selectedField = useMemo(
    () => fields.find((field) => field.id === selectedFieldId),
    [fields, selectedFieldId]
  );

  const centroid = useMemo(() => {
    if (!selectedField?.geometry?.coordinates?.[0]?.[0]) {
      return null;
    }
    const [lng, lat] = selectedField.geometry.coordinates[0][0];
    return { lat, lng };
  }, [selectedField]);

  return (
    <main className="space-y-8">
      <section className="space-y-2">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Weather & analytics</p>
        <h1 className="text-4xl font-semibold tracking-tight">Crop health dashboard</h1>
        <p className="max-w-3xl text-sm text-emerald-900/70 dark:text-emerald-50/70">
          Review the latest health score, crop stage projection, and field weather insights for the selected field.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1fr_360px]">
        <div className="space-y-6">
          <HealthChart history={analyticsQuery.data?.history ?? []} />
          <CropStageCard analytics={analyticsQuery.data ?? undefined} />
        </div>
        <WeatherOverlay lat={centroid?.lat} lng={centroid?.lng} fieldName={selectedField?.properties.name} />
      </div>
    </main>
  );
}
