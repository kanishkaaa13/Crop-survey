export type DashboardAlert = {
  title: string;
  crop_type?: string | null;
  severity?: string | null;
  source: string;
  created_at: string;
};

export type DashboardUploadItem = {
  id: string;
  original_filename: string;
  status: string;
  field_id?: string | null;
  created_at: string;
  updated_at: string;
};

export type DiseaseFrequencyPoint = {
  crop_type: string;
  detections: number;
};

export type HealthTrendPoint = {
  date: string;
  health_score: number;
};

export type DashboardSummary = {
  total_fields: number;
  total_uploads: number;
  avg_health_score: number;
  active_analyses: number;
  recent_uploads: DashboardUploadItem[];
  recent_alerts: DashboardAlert[];
  health_trend: HealthTrendPoint[];
  disease_frequency: DiseaseFrequencyPoint[];
};
