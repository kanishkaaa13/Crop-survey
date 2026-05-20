"use client";

import { Trash2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { GlassPanel } from "@/components/ui/glass-panel";
import { useFields } from "@/hooks/use-fields";
import { useFieldStore } from "@/store/field-store";

export function FieldList() {
  const { fields, isLoading, isError, error, deleteFieldMutation } = useFields();
  const selectedFieldId = useFieldStore((state) => state.selectedFieldId);
  const setSelectedFieldId = useFieldStore((state) => state.setSelectedFieldId);

  if (isLoading) {
    return (
      <GlassPanel className="p-6">
        <p className="text-sm text-emerald-900/70 dark:text-emerald-50/70">Loading fields...</p>
      </GlassPanel>
    );
  }

  if (isError) {
    return (
      <GlassPanel className="p-6">
        <p className="text-sm text-red-700">{(error as Error)?.message ?? "Unable to load fields."}</p>
      </GlassPanel>
    );
  }

  return (
    <GlassPanel className="space-y-4 p-6">
      <div>
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Field list</p>
        <h2 className="mt-2 text-2xl font-semibold tracking-tight">Manage field records</h2>
        <p className="mt-1 text-sm text-emerald-900/75 dark:text-emerald-200/80">
          Select the active field to connect uploads and review recent data for the current season.
        </p>
      </div>

      {fields.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-emerald-200/80 p-6 text-sm text-emerald-900/80 dark:border-emerald-700/40 dark:text-emerald-100/80">
          No field records available yet. Add a field to begin collecting imagery and metadata.
        </div>
      ) : (
        <div className="grid gap-4">
          {fields.map((field) => {
            const isSelected = selectedFieldId === field.id;
            return (
              <div
                key={field.id}
                className={`rounded-3xl border p-5 shadow-sm transition ${
                  isSelected
                    ? "border-emerald-500 bg-emerald-50/50 dark:border-emerald-400/40 dark:bg-emerald-950/10"
                    : "border-emerald-200/80 bg-white/80 dark:border-emerald-700/40 dark:bg-card/80"
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="text-sm uppercase tracking-[0.18em] text-emerald-700 dark:text-emerald-300">{field.properties.name}</p>
                    <p className="mt-1 text-lg font-semibold text-emerald-950 dark:text-emerald-50">{field.properties.crop_type}</p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    <Button
                      variant={isSelected ? "secondary" : "default"}
                      onClick={() => setSelectedFieldId(isSelected ? null : field.id)}
                    >
                      {isSelected ? "Selected" : "Select"}
                    </Button>
                    <Button
                      variant="secondary"
                      onClick={() => deleteFieldMutation.mutate(field.id)}
                      disabled={deleteFieldMutation.isLoading}
                    >
                      <Trash2 className="mr-2 h-4 w-4" />
                      Delete
                    </Button>
                  </div>
                </div>
                <div className="mt-4 grid gap-2 text-sm text-emerald-900/80 dark:text-emerald-100/75 sm:grid-cols-2">
                  <div>Area: {field.properties.area_hectares.toFixed(2)} ha</div>
                  <div>Soil: {field.properties.soil_type}</div>
                  <div>Irrigation: {field.properties.irrigation_type}</div>
                  <div>Field ID: {field.id}</div>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {deleteFieldMutation.error ? (
        <p className="text-sm text-red-600">{(deleteFieldMutation.error as Error)?.message ?? "Unable to delete field."}</p>
      ) : null}
    </GlassPanel>
  );
}
