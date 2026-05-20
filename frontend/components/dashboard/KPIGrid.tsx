"use client";

import React from "react";
import { motion, useMotionValue, useSpring } from "framer-motion";
import { GlassPanel } from "@/components/ui/glass-panel";
import type { DashboardSummary } from "@/types/dashboard";

function AnimatedValue({ value, format }: { value: number; format: (value: number) => string }) {
  const motionValue = useMotionValue(value);
  const springValue = useSpring(motionValue, { damping: 20, stiffness: 140 });
  const [display, setDisplay] = React.useState(value);

  React.useEffect(() => {
    motionValue.set(value);
    const unsubscribe = springValue.on("change", (latest) => {
      setDisplay(Number(latest.toFixed(2)));
    });
    return () => unsubscribe();
  }, [value, motionValue, springValue]);

  return <span>{format(display)}</span>;
}

export function KPIGrid({ summary }: { summary: DashboardSummary }) {
  const items = [
    {
      label: "Total fields",
      value: summary.total_fields,
      hint: "Tracked field assets",
    },
    {
      label: "Total uploads",
      value: summary.total_uploads,
      hint: "Source imagery and datasets",
    },
    {
      label: "Avg. health score",
      value: summary.avg_health_score,
      hint: "Normalized health across active fields",
      format: (value: number) => `${(value * 100).toFixed(0)}%`,
    },
    {
      label: "Active analyses",
      value: summary.active_analyses,
      hint: "Pending or running ML jobs",
    },
  ];

  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {items.map((item) => (
        <GlassPanel key={item.label} className="space-y-3 p-6">
          <div className="text-sm uppercase tracking-[0.24em] text-emerald-700">{item.label}</div>
          <div className="text-4xl font-semibold text-emerald-950">
            <AnimatedValue value={item.value} format={item.format ?? ((value) => value.toLocaleString())} />
          </div>
          <p className="text-sm text-slate-600 dark:text-slate-300">{item.hint}</p>
        </GlassPanel>
      ))}
    </div>
  );
}
