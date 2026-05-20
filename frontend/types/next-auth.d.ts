import { DefaultSession } from "next-auth";

declare module "next-auth" {
  interface Session {
    user: DefaultSession["user"] & {
      id: string;
      role: string;
      accessToken: string;
      refreshToken: string;
    };
  }

  interface User {
    role: string;
    accessToken: string;
    refreshToken: string;
    preferredLanguage?: string;
  }
}

declare module "next-auth/jwt" {
  interface JWT {
    role?: string;
    accessToken?: string;
    refreshToken?: string;
  }
}
