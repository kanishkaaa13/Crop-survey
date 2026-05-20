import { apiClient } from "@/lib/api/client";
import type { WeatherResponse } from "@/types/weather";

const resourcePath = "/weather";

export const weatherService = {
  getWeather: async (token: string | null, lat: number, lng: number): Promise<WeatherResponse> => {
    return apiClient.get<WeatherResponse>(`${resourcePath}?lat=${encodeURIComponent(lat)}&lng=${encodeURIComponent(lng)}`, token);
  }
};
