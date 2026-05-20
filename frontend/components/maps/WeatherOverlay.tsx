"use client";

import { Clock3, Droplet, Thermometer } from "lucide-react";

import { GlassPanel } from "@/components/ui/glass-panel";
import { useWeather } from "@/hooks/use-weather";

export function WeatherOverlay({ lat, lng, fieldName }: { lat?: number; lng?: number; fieldName?: string }) {
  const { data, isLoading, error } = useWeather(lat, lng);

  return (
    <GlassPanel className="space-y-5 p-6">
      <div>
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Weather intelligence</p>
        <h2 className="mt-2 text-2xl font-semibold tracking-tight">Field weather snapshot</h2>
        <p className="mt-1 text-sm text-emerald-900/75 dark:text-emerald-200/80">
          Current weather and short-term forecast for {fieldName ?? "selected field"}.
        </p>
      </div>

      {lat === undefined || lng === undefined ? (
        <p className="text-sm text-emerald-900/75 dark:text-emerald-100/80">Select a field on the map to view local weather.</p>
      ) : isLoading ? (
        <p className="text-sm text-emerald-900/75 dark:text-emerald-100/80">Loading weather data...</p>
      ) : error ? (
        <p className="text-sm text-red-600">Unable to retrieve weather data.</p>
      ) : data ? (
        <div className="space-y-4">
          <div className="grid gap-4 rounded-3xl border border-emerald-200/80 bg-white/80 p-4 text-sm text-emerald-900 shadow-sm dark:border-emerald-700/40 dark:bg-card/80 dark:text-emerald-100">
            <div className="flex items-center gap-3">
              <Thermometer className="h-5 w-5 text-emerald-700" />
              <div>
                <p className="text-xs uppercase tracking-[0.26em] text-emerald-700/80">Temperature</p>
                <p className="text-lg font-semibold">{data.temperature_c.toFixed(1)}°C</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Droplet className="h-5 w-5 text-sky-600" />
              <div>
                <p className="text-xs uppercase tracking-[0.26em] text-emerald-700/80">Humidity</p>
                <p className="text-lg font-semibold">{data.humidity}%</p>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <Clock3 className="h-5 w-5 text-emerald-700" />
              <div>
                <p className="text-xs uppercase tracking-[0.26em] text-emerald-700/80">Rainfall</p>
                <p className="text-lg font-semibold">{data.rainfall_mm.toFixed(1)} mm</p>
              </div>
            </div>
            <p className="text-sm text-emerald-900/80 dark:text-emerald-200/80">{data.description}</p>
          </div>

          <div className="space-y-3">
            <p className="text-sm font-medium uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Forecast</p>
            <div className="grid gap-3">
              {data.forecast.slice(0, 4).map((point) => (
                <div key={point.timestamp} className="rounded-3xl border border-emerald-200/80 bg-white/90 p-4 text-sm dark:border-emerald-700/40 dark:bg-card/80">
                  <p className="font-semibold text-emerald-950 dark:text-emerald-50">
                    {new Date(point.timestamp).toLocaleString(undefined, { hour: "numeric", day: "numeric", month: "short" })}
                  </p>
                  <p className="text-emerald-900/80 dark:text-emerald-200/80">{point.description}</p>
                  <div className="mt-2 flex items-center justify-between text-sm text-emerald-900/75 dark:text-emerald-200/80">
                    <span>{point.temperature_c.toFixed(1)}°C</span>
                    <span>{point.humidity}% RH</span>
                    <span>{point.rainfall_mm.toFixed(1)} mm</span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      ) : null}
    </GlassPanel>
  );
}
