"use client";

import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { GlassPanel } from "@/components/ui/glass-panel";
import type { HealthHistoryPoint } from "@/types/analytics";

export function HealthChart({ history }: { history: HealthHistoryPoint[] }) {
  if (!history || history.length === 0) {
    return (
      <GlassPanel className="p-6 text-sm text-emerald-900 dark:text-emerald-100">
        No health history is available yet. Run an analysis job or select a field with completed vegetation results.
      </GlassPanel>
    );
  }

  const data = history.map((point) => ({
    ...point,
    timestamp: new Date(point.timestamp).toLocaleDateString(undefined, { month: "short", day: "numeric" }),
  }));

  return (
    <GlassPanel className="p-6">
      <div className="mb-4">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Health trend</p>
        <h3 className="mt-2 text-xl font-semibold text-emerald-950 dark:text-emerald-50">Crop health over time</h3>
      </div>
      <div className="h-[320px]">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={data} margin={{ top: 8, right: 16, left: 0, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(16, 185, 129, 0.15)" />
            <XAxis dataKey="timestamp" stroke="#065f46" tick={{ fill: "#134e4a", fontSize: 12 }} />
            <YAxis domain={[0, 1]} stroke="#065f46" tick={{ fill: "#134e4a", fontSize: 12 }} />
            <Tooltip contentStyle={{ backgroundColor: "#ffffffee", borderRadius: 20, border: "1px solid #d1fae5" }} />
            <Line type="monotone" dataKey="health_score" stroke="#16a34a" strokeWidth={3} dot={{ fill: "#16a34a" }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </GlassPanel>
  );
}
