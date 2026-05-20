"use client";

import { GlassPanel } from "@/components/ui/glass-panel";
import { FieldForm } from "@/components/fields/FieldForm";
import { FieldList } from "@/components/fields/FieldList";

export default function DashboardFieldsPage() {
  return (
    <main className="space-y-8">
      <section className="space-y-2">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Field operations</p>
        <h1 className="text-4xl font-semibold tracking-tight">Field management</h1>
        <p className="max-w-3xl text-sm text-emerald-900/70 dark:text-emerald-50/70">
          Create, review, and manage field boundaries with crop and irrigation metadata for your AgroVision deployment.
        </p>
      </section>

      <div className="grid gap-6 xl:grid-cols-[1fr_420px]">
        <FieldList />
        <FieldForm />
      </div>
    </main>
  );
}
