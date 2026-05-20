export type AnalysisResult = {
  id: string;
  upload_id: string;
  analysis_type: string;
  status: string;
  celery_task_id: string | null;
  result_payload: Record<string, unknown> | null;
  artifact_paths: {
    point_cloud?: string;
    mesh?: string;
    mtl?: string;
    [key: string]: string | undefined;
  } | null;
  error_message: string | null;
  created_at: string;
  updated_at: string;
};
