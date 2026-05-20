import { env } from "@/lib/env";
import type { Upload, UploadCreatePayload } from "@/types/upload";

const resourcePath = "/uploads";
const apiBaseUrl = env.NEXT_PUBLIC_API_BASE_URL;

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let message = "Upload request failed.";
    try {
      const payload = (await response.json()) as { detail?: string };
      message = payload.detail ?? message;
    } catch {
      message = response.statusText || message;
    }
    throw new Error(message);
  }

  return (await response.json()) as T;
}

export const uploadService = {
  listUploads: async (token?: string | null, fieldId?: string | null): Promise<Upload[]> => {
    const params = new URLSearchParams();
    if (fieldId) {
      params.append("field_id", fieldId);
    }
    const query = params.toString() ? `?${params.toString()}` : "";
    const response = await fetch(`${apiBaseUrl}${resourcePath}${query}`, {
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      cache: "no-store"
    });

    return handleResponse<Upload[]>(response);
  },

  createUpload: async ({ file, field_id }: UploadCreatePayload, token?: string | null): Promise<Upload> => {
    const formData = new FormData();
    formData.append("file", file);
    if (field_id) {
      formData.append("field_id", field_id);
    }

    const response = await fetch(`${apiBaseUrl}${resourcePath}`, {
      method: "POST",
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {})
      },
      body: formData
    });

    return handleResponse<Upload>(response);
  }
};
