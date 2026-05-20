"use client";

import { useBackendAccessToken } from "@/hooks/use-access-token";
import { useQuery } from "@tanstack/react-query";
import { weatherService } from "@/services/weather-service";
import type { WeatherResponse } from "@/types/weather";

export function useWeather(lat?: number, lng?: number) {
  const token = useBackendAccessToken();

  return useQuery<WeatherResponse>(
    ["weather", lat, lng],
    () => weatherService.getWeather(token, lat ?? 0, lng ?? 0),
    {
      enabled: Boolean(token && lat !== undefined && lng !== undefined),
      staleTime: 60_000,
      retry: false
    }
  );
}
