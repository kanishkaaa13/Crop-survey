import { apiClient } from "@/lib/api/client";
import type { AnalysisResult } from "@/types/analysis";

export const analysisService = {
  async getAnalysisResult(token: string | null, analysisId: string): Promise<AnalysisResult> {
    const response = await apiClient.get<AnalysisResult | AnalysisResult[]>(`/analysis-jobs/${analysisId}`, token);

    if (Array.isArray(response)) {
      return response.find((item) => item.id === analysisId) ?? response[0];
    }

    return response;
  },
};
