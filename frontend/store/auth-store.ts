import { create } from "zustand";

type AuthStore = {
  backendAccessToken: string | null;
  setBackendAccessToken: (token: string | null) => void;
};

export const useAuthStore = create<AuthStore>((set) => ({
  backendAccessToken: null,
  setBackendAccessToken: (backendAccessToken) => set({ backendAccessToken })
}));
