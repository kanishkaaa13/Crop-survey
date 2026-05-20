import { apiClient } from "@/lib/api/client";
import type { FieldAnalytics } from "@/types/analytics";

const resourcePath = "/analytics";

export const analyticsService = {
  getFieldAnalytics: async (token: string | null, fieldId: string): Promise<FieldAnalytics> => {
    return apiClient.get<FieldAnalytics>(`${resourcePath}/field/${encodeURIComponent(fieldId)}`, token);
  }
};
