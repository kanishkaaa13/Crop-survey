"use client";

import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { GlassPanel } from "@/components/ui/glass-panel";
import type { DiseaseFrequencyPoint } from "@/types/dashboard";

export function DiseaseFrequencyChart({ data }: { data: DiseaseFrequencyPoint[] }) {
  if (!data.length) {
    return (
      <GlassPanel className="p-6 text-slate-700 dark:text-slate-200">
        <p className="text-sm">No disease detections have been reported yet.</p>
      </GlassPanel>
    );
  }

  return (
    <GlassPanel className="p-6">
      <div className="mb-4">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700">Disease frequency</p>
        <h2 className="mt-2 text-xl font-semibold text-emerald-950">By crop type</h2>
      </div>
      <div className="h-[320px]">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 16, right: 24, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(16, 185, 129, 0.12)" />
            <XAxis dataKey="crop_type" tick={{ fill: "#065f46", fontSize: 12 }} />
            <YAxis tick={{ fill: "#065f46", fontSize: 12 }} />
            <Tooltip
              contentStyle={{
                borderRadius: 16,
                borderColor: "rgba(16, 185, 129, 0.12)",
                boxShadow: "0 14px 40px rgba(15, 23, 42, 0.12)",
              }}
            />
            <Bar dataKey="detections" fill="#16a34a" radius={[8, 8, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </GlassPanel>
  );
}
