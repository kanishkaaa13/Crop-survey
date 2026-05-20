"use client";

import { useQuery } from "@tanstack/react-query";
import { useBackendAccessToken } from "@/hooks/use-access-token";
import { analysisService } from "@/services/analysis-service";
import type { AnalysisResult } from "@/types/analysis";

export const useAnalysisResult = (analysisId?: string | null) => {
  const token = useBackendAccessToken();

  return useQuery<AnalysisResult, Error>(
    ["analysis-result", analysisId],
    async () => {
      if (!analysisId) {
        throw new Error("Missing analysis ID");
      }
      return analysisService.getAnalysisResult(token, analysisId);
    },
    {
      enabled: Boolean(token && analysisId),
      staleTime: 60_000,
      retry: false,
    }
  );
};
