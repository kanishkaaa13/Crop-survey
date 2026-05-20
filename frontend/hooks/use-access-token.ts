"use client";

import { useEffect } from "react";

import { useAuthSession } from "@/hooks/use-auth-session";
import { useAuthStore } from "@/store/auth-store";

export function useBackendAccessToken() {
  const { data: session } = useAuthSession();
  const token = session?.user?.accessToken;
  const setBackendAccessToken = useAuthStore((state) => state.setBackendAccessToken);

  useEffect(() => {
    setBackendAccessToken(token ?? null);
  }, [token, setBackendAccessToken]);

  return token ?? null;
}
