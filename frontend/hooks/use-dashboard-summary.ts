"use client";

import { useBackendAccessToken } from "@/hooks/use-access-token";
import { useQuery } from "@tanstack/react-query";
import { dashboardService } from "@/services/dashboard-service";
import type { DashboardSummary } from "@/types/dashboard";

export function useDashboardSummary() {
  const token = useBackendAccessToken();

  return useQuery<DashboardSummary, Error>(
    ["dashboard", "summary"],
    async () => {
      if (!token) {
        throw new Error("Authentication required for dashboard summary.");
      }
      return dashboardService.getSummary(token);
    },
    {
      enabled: Boolean(token),
      staleTime: 60_000,
      retry: false,
    }
  );
}
