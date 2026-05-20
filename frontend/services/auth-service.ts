import { apiClient } from "@/lib/api/client";
import type { AuthTokenResponse, RegisterInput } from "@/types/auth";

export async function registerUser(payload: RegisterInput): Promise<AuthTokenResponse> {
  const response = await apiClient.post<AuthTokenResponse>("/auth/signup", payload);
  return response;
}
