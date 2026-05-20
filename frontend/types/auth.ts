export type UserRole = "farmer" | "agronomist" | "admin";

export type AuthUser = {
  id: string;
  full_name: string;
  email: string;
  role: UserRole;
  preferred_language: "en" | "hi" | "mr";
  is_active: boolean;
  is_verified: boolean;
  created_at: string;
  updated_at: string;
};

export type AuthTokenResponse = {
  access_token: string;
  refresh_token: string;
  token_type: "bearer";
  expires_in: number;
  user: AuthUser;
};

export type RegisterInput = {
  full_name: string;
  email: string;
  password: string;
  role: UserRole;
  preferred_language: "en" | "hi" | "mr";
};
