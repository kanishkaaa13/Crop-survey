"use client";

import { useBackendAccessToken } from "@/hooks/use-access-token";
import { useQuery } from "@tanstack/react-query";
import { analyticsService } from "@/services/analytics-service";
import type { FieldAnalytics } from "@/types/analytics";

export function useAnalytics(fieldId?: string | null) {
  const token = useBackendAccessToken();

  return useQuery<FieldAnalytics>(
    ["analytics", fieldId],
    () => analyticsService.getFieldAnalytics(token, fieldId ?? ""),
    {
      enabled: Boolean(token && fieldId),
      staleTime: 60_000,
      retry: false
    }
  );
}
