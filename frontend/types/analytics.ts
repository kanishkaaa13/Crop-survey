export type HealthHistoryPoint = {
  timestamp: string;
  health_score: number;
  ndvi_mean: number | null;
};

export type FieldAnalytics = {
  field_id: string;
  field_name: string;
  ndvi_average: number;
  health_score: number;
  crop_stage: string;
  days_to_harvest: number;
  history: HealthHistoryPoint[];
};
