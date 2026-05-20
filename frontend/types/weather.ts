export type WeatherForecastPoint = {
  timestamp: string;
  temperature_c: number;
  humidity: number;
  rainfall_mm: number;
  description: string;
};

export type WeatherResponse = {
  latitude: number;
  longitude: number;
  temperature_c: number;
  humidity: number;
  rainfall_mm: number;
  description: string;
  forecast: WeatherForecastPoint[];
};
