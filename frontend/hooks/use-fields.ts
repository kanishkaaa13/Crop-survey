"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";

import { useBackendAccessToken } from "@/hooks/use-access-token";
import { fieldService } from "@/services/field-service";
import type { Field, FieldCreate } from "@/types/field";

export function useFields() {
  const token = useBackendAccessToken();
  const queryClient = useQueryClient();

  const query = useQuery<Field[]>(["fields"], () => fieldService.listFields(token), {
    enabled: Boolean(token),
    staleTime: 60_000,
    retry: false
  });

  const createFieldMutation = useMutation((payload: FieldCreate) => fieldService.createField(token, payload), {
    onSuccess: () => {
      queryClient.invalidateQueries(["fields"]);
    }
  });

  const deleteFieldMutation = useMutation((fieldId: string) => fieldService.deleteField(token, fieldId), {
    onSuccess: () => {
      queryClient.invalidateQueries(["fields"]);
    }
  });

  return {
    ...query,
    fields: query.data ?? [],
    createFieldMutation,
    deleteFieldMutation
  };
}
