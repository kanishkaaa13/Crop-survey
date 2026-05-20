"use client";

import { GlassPanel } from "@/components/ui/glass-panel";
import { UploadDropzone } from "@/components/uploads/UploadDropzone";
import { UploadHistory } from "@/components/uploads/UploadHistory";
import { useFieldStore } from "@/store/field-store";

export default function DashboardUploadsPage() {
  const selectedFieldId = useFieldStore((state) => state.selectedFieldId);

  return (
    <main className="space-y-8">
      <section className="space-y-2">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Imagery uploads</p>
        <h1 className="text-4xl font-semibold tracking-tight">Upload pipeline</h1>
        <p className="max-w-3xl text-sm text-emerald-900/70 dark:text-emerald-50/70">
          Upload and inspect field imagery for photogrammetry, disease detection, and future model training deliveries.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1fr_420px]">
        <UploadDropzone fieldId={selectedFieldId} />
        <UploadHistory fieldId={selectedFieldId} />
      </div>
    </main>
  );
}
