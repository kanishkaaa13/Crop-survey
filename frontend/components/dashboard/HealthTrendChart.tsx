"use client";

import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { GlassPanel } from "@/components/ui/glass-panel";
import type { HealthTrendPoint } from "@/types/dashboard";

export function HealthTrendChart({ history }: { history: HealthTrendPoint[] }) {
  const data = history.map((point) => ({
    ...point,
    date: new Date(point.date).toLocaleDateString(undefined, { month: "short", day: "numeric" }),
  }));

  if (!data.length) {
    return (
      <GlassPanel className="p-6 text-slate-700 dark:text-slate-200">
        <p className="text-sm">No health trend data available yet.</p>
      </GlassPanel>
    );
  }

  return (
    <GlassPanel className="p-6">
      <div className="mb-4 flex items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-emerald-700">Health trend</p>
          <h2 className="mt-2 text-xl font-semibold text-emerald-950">Last 30 days</h2>
        </div>
      </div>
      <div className="h-[320px]">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data} margin={{ top: 16, right: 24, left: 0, bottom: 8 }}>
            <defs>
              <linearGradient id="healthGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0%" stopColor="#22c55e" stopOpacity={0.65} />
                <stop offset="100%" stopColor="#22c55e" stopOpacity={0.1} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(16, 185, 129, 0.15)" />
            <XAxis dataKey="date" tick={{ fill: "#065f46", fontSize: 12 }} />
            <YAxis domain={[0, 1]} tick={{ fill: "#065f46", fontSize: 12 }} />
            <Tooltip
              contentStyle={{
                borderRadius: 16,
                borderColor: "rgba(16, 185, 129, 0.12)",
                boxShadow: "0 14px 40px rgba(15, 23, 42, 0.12)",
              }}
              formatter={(value) => [`${Number(value).toFixed(0)}%`, "Health"]}
            />
            <Area type="monotone" dataKey="health_score" stroke="#16a34a" strokeWidth={3} fill="url(#healthGradient)" dot={false} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </GlassPanel>
  );
}
