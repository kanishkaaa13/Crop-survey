"use client";

import { useMemo } from "react";

import { FieldMap } from "@/components/maps/FieldMap";
import { WeatherOverlay } from "@/components/maps/WeatherOverlay";
import { useFieldStore } from "@/store/field-store";
import { useFields } from "@/hooks/use-fields";

export default function DashboardMapPage() {
  const { fields } = useFields();
  const selectedFieldId = useFieldStore((state) => state.selectedFieldId);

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
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">GIS analytics</p>
        <h1 className="text-4xl font-semibold tracking-tight">Field map & weather intelligence</h1>
        <p className="max-w-3xl text-sm text-emerald-900/70 dark:text-emerald-50/70">
          Explore field polygons on a live Mapbox canvas and review local weather overlays for the selected plot.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1fr_360px]">
        <FieldMap />
        <WeatherOverlay lat={centroid?.lat} lng={centroid?.lng} fieldName={selectedField?.properties.name} />
      </div>
    </main>
  );
}
