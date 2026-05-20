"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { GlassPanel } from "@/components/ui/glass-panel";
import { useFields } from "@/hooks/use-fields";
import type { FieldCreate } from "@/types/field";

type FieldFormValues = Omit<FieldCreate, "boundary"> & {
  boundary: string;
};

const defaultBoundary = `{
  "type": "Polygon",
  "coordinates": [
    [
      [72.0, 18.0],
      [72.1, 18.0],
      [72.1, 18.1],
      [72.0, 18.1],
      [72.0, 18.0]
    ]
  ]
}`;

export function FieldForm() {
  const [submissionError, setSubmissionError] = useState<string | null>(null);
  const { register, handleSubmit, reset, formState } = useForm<FieldFormValues>({
    defaultValues: {
      name: "",
      crop_type: "",
      area_hectares: 0,
      soil_type: "",
      irrigation_type: "",
      boundary: defaultBoundary
    }
  });
  const { createFieldMutation } = useFields();

  async function onSubmit(data: FieldFormValues) {
    setSubmissionError(null);

    try {
      const boundary = JSON.parse(data.boundary) as FieldCreate["boundary"];
      if (boundary?.type !== "Polygon" || !Array.isArray(boundary.coordinates)) {
        throw new Error("Boundary must be a valid GeoJSON Polygon.");
      }

      await createFieldMutation.mutateAsync({
        name: data.name,
        crop_type: data.crop_type,
        area_hectares: data.area_hectares,
        soil_type: data.soil_type,
        irrigation_type: data.irrigation_type,
        boundary
      });

      reset({
        name: "",
        crop_type: "",
        area_hectares: 0,
        soil_type: "",
        irrigation_type: "",
        boundary: defaultBoundary
      });
    } catch (error) {
      setSubmissionError(error instanceof Error ? error.message : "Unable to create field.");
    }
  }

  return (
    <GlassPanel className="space-y-6 p-6">
      <div>
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Field management</p>
        <h2 className="mt-2 text-2xl font-semibold tracking-tight">Add a new field</h2>
        <p className="mt-1 text-sm text-emerald-900/75 dark:text-emerald-200/80">
          Create a field record with crop type, soil characteristics, and boundary geometry for upload tracking.
        </p>
      </div>

      <form className="grid gap-4" onSubmit={handleSubmit(onSubmit)}>
        <div className="grid gap-4 sm:grid-cols-2">
          <label className="space-y-2 text-sm text-emerald-900/85 dark:text-emerald-100">
            Field name
            <input
              {...register("name", { required: true, minLength: 2 })}
              className="w-full rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-3 text-sm text-emerald-950 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200"
              placeholder="Kharif plot A"
            />
          </label>

          <label className="space-y-2 text-sm text-emerald-900/85 dark:text-emerald-100">
            Crop type
            <input
              {...register("crop_type", { required: true, minLength: 2 })}
              className="w-full rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-3 text-sm text-emerald-950 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200"
              placeholder="Rice"
            />
          </label>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="space-y-2 text-sm text-emerald-900/85 dark:text-emerald-100">
            Area (ha)
            <input
              type="number"
              step="0.01"
              {...register("area_hectares", { required: true, min: 0.01 })}
              className="w-full rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-3 text-sm text-emerald-950 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200"
              placeholder="1.25"
            />
          </label>

          <label className="space-y-2 text-sm text-emerald-900/85 dark:text-emerald-100">
            Soil type
            <input
              {...register("soil_type", { required: true, minLength: 3 })}
              className="w-full rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-3 text-sm text-emerald-950 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200"
              placeholder="Loamy"
            />
          </label>
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <label className="space-y-2 text-sm text-emerald-900/85 dark:text-emerald-100">
            Irrigation
            <input
              {...register("irrigation_type", { required: true, minLength: 3 })}
              className="w-full rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-3 text-sm text-emerald-950 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200"
              placeholder="Drip"
            />
          </label>
        </div>

        <label className="space-y-2 text-sm text-emerald-900/85 dark:text-emerald-100">
          Boundary GeoJSON
          <textarea
            {...register("boundary", { required: true })}
            rows={8}
            className="min-h-[220px] w-full rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-3 text-sm text-emerald-950 outline-none transition focus:border-emerald-400 focus:ring-2 focus:ring-emerald-200"
          />
        </label>

        {submissionError ? <p className="text-sm text-red-600">{submissionError}</p> : null}

        <Button type="submit" disabled={createFieldMutation.isLoading}>
          {createFieldMutation.isLoading ? "Creating field..." : "Create field"}
        </Button>
      </form>
    </GlassPanel>
  );
}
