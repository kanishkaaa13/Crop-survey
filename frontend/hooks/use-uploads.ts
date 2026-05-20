"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

import { useBackendAccessToken } from "@/hooks/use-access-token";
import { uploadService } from "@/services/upload-service";
import type { UploadCreatePayload, Upload } from "@/types/upload";

export function useUploads(fieldId?: string | null) {
  const token = useBackendAccessToken();
  const queryClient = useQueryClient();

  const query = useQuery<Upload[]>(["uploads", fieldId], () => uploadService.listUploads(token, fieldId), {
    enabled: Boolean(token),
    staleTime: 60_000,
    retry: false
  });

  const createUploadMutation = useMutation((payload: UploadCreatePayload) => uploadService.createUpload(payload, token), {
    onSuccess: () => {
      queryClient.invalidateQueries(["uploads", fieldId]);
    }
  });

  return {
    ...query,
    uploads: query.data ?? [],
    createUploadMutation
  };
}
