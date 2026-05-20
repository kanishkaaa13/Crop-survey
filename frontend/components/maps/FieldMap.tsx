"use client";

import { useEffect, useMemo, useRef, useState } from "react";

import { useFields } from "@/hooks/use-fields";
import { useFieldStore } from "@/store/field-store";
import { cn } from "@/lib/utils";

const getHealthColor = (health: number) => {
  if (health >= 0.75) return "#16a34a";
  if (health >= 0.5) return "#f59e0b";
  return "#dc2626";
};

export function FieldMap() {
  const { fields, isLoading, isError } = useFields();
  const selectedFieldId = useFieldStore((state) => state.selectedFieldId);
  const setSelectedFieldId = useFieldStore((state) => state.setSelectedFieldId);
  const mapContainerRef = useRef<HTMLDivElement | null>(null);
  const [mapError, setMapError] = useState<string | null>(null);
  const [healthMap, setHealthMap] = useState<Record<string, number>>({});

  const geoJson = useMemo(() => {
    return {
      type: "FeatureCollection",
      features: fields.map((field) => ({
        ...field,
        properties: {
          ...field.properties,
          id: field.id,
          health: healthMap[field.id] ?? 0.55,
        },
      })),
    };
  }, [fields, healthMap]);

  useEffect(() => {
    let map: any;
    let mapboxgl: any;

    async function initMap() {
      try {
        const token = process.env.NEXT_PUBLIC_MAPBOX_TOKEN;
        if (!token) {
          setMapError("Mapbox token not configured. Add NEXT_PUBLIC_MAPBOX_TOKEN.");
          return;
        }

        mapboxgl = await import("mapbox-gl");
        await import("mapbox-gl/dist/mapbox-gl.css");
        mapboxgl.default.accessToken = token;

        if (!mapContainerRef.current) {
          return;
        }

        map = new mapboxgl.default.Map({
          container: mapContainerRef.current,
          style: "mapbox://styles/mapbox/light-v11",
          center: [78, 21],
          zoom: 4,
        });

        map.on("load", () => {
          map.addSource("fields", {
            type: "geojson",
            data: geoJson,
          });

          map.addLayer({
            id: "fields-fill",
            type: "fill",
            source: "fields",
            paint: {
              "fill-color": [
                "interpolate",
                ["linear"],
                ["coalesce", ["get", "health"], 0],
                0,
                "#dc2626",
                0.5,
                "#f59e0b",
                1,
                "#16a34a",
              ],
              "fill-opacity": 0.55,
            },
          });

          map.addLayer({
            id: "fields-outline",
            type: "line",
            source: "fields",
            paint: {
              "line-color": "#065f46",
              "line-width": ["case", ["==", ["get", "id"], selectedFieldId], 4, 2],
            },
          });

          map.on("click", "fields-fill", (event: any) => {
            const feature = event.features?.[0];
            if (!feature?.properties?.id) return;
            setSelectedFieldId(feature.properties.id as string);
          });

          map.on("mouseenter", "fields-fill", () => {
            map.getCanvas().style.cursor = "pointer";
          });

          map.on("mouseleave", "fields-fill", () => {
            map.getCanvas().style.cursor = "";
          });
        });
      } catch (error) {
        setMapError("Unable to initialize map. Confirm Mapbox dependency and token.");
        console.error(error);
      }
    }

    initMap();

    return () => {
      if (map) {
        map.remove();
      }
    };
  }, [geoJson, healthMap, selectedFieldId]);

  useEffect(() => {
    const initialHealth: Record<string, number> = {};
    fields.forEach((field) => {
      initialHealth[field.id] = Math.max(0.1, Math.min(1.0, field.properties.area_hectares / 20));
    });
    setHealthMap(initialHealth);
  }, [fields]);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Field map</p>
          <h2 className="text-2xl font-semibold tracking-tight">Field boundaries & health overlay</h2>
        </div>
        <div className="rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-2 text-sm text-emerald-900 dark:border-emerald-700/40 dark:bg-card/80 dark:text-emerald-100">
          {selectedFieldId ? `Selected field ${selectedFieldId}` : "Click a field polygon to inspect."}
        </div>
      </div>

      <div className={cn("h-[560px] overflow-hidden rounded-[32px] border border-emerald-200/80 bg-white/80 shadow-glass dark:border-emerald-700/40 dark:bg-card/80", isLoading && "animate-pulse")}>
        {mapError ? (
          <div className="flex h-full items-center justify-center p-8 text-center text-sm text-rose-700 dark:text-rose-200">
            {mapError}
          </div>
        ) : (
          <div ref={mapContainerRef} className="h-full w-full" />
        )}
      </div>

      {isError ? (
        <div className="rounded-3xl border border-red-200 bg-red-50 p-6 text-sm text-red-700 dark:border-red-700/40 dark:bg-red-950/10 dark:text-red-100">
          Unable to load field polygons. Please refresh to try again.
        </div>
      ) : null}
    </div>
  );
}
