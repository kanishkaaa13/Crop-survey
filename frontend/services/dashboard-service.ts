import { apiClient } from "@/lib/api/client";
import type { DashboardSummary } from "@/types/dashboard";

const resourcePath = "/dashboard";

export const dashboardService = {
  async getSummary(token: string | null): Promise<DashboardSummary> {
    return apiClient.get<DashboardSummary>(`${resourcePath}/summary`, token);
  },
};
