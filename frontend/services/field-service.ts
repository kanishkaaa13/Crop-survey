import { apiClient } from "@/lib/api/client";
import type { Field, FieldCreate } from "@/types/field";

const resourcePath = "/fields";

export const fieldService = {
  listFields: async (token?: string | null): Promise<Field[]> => {
    const response = await apiClient.get<{ type: "FeatureCollection"; features: Field[] }>(resourcePath, token);
    return response.features ?? [];
  },

  createField: async (token: string | null, payload: FieldCreate): Promise<Field> => {
    return apiClient.post<Field>(resourcePath, payload, token);
  },

  deleteField: async (token: string | null, fieldId: string): Promise<void> => {
    await apiClient.delete<void>(`${resourcePath}/${fieldId}`, token);
  }
};
