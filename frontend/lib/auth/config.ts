import NextAuth from "next-auth";
import Credentials from "next-auth/providers/credentials";
import { z } from "zod";

import { apiClient } from "@/lib/api/client";
import type { AuthTokenResponse } from "@/types/auth";

const credentialsSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8)
});

export const { handlers, signIn, signOut, auth } = NextAuth({
  session: {
    strategy: "jwt"
  },
  pages: {
    signIn: "/login"
  },
  providers: [
    Credentials({
      name: "Credentials",
      credentials: {
        email: { label: "Email", type: "email" },
        password: { label: "Password", type: "password" }
      },
      authorize: async (credentials) => {
        const parsed = credentialsSchema.safeParse(credentials);
        if (!parsed.success) {
          return null;
        }

        const response = await apiClient.post<AuthTokenResponse>("/auth/login", parsed.data);

        return {
          id: response.user.id,
          name: response.user.full_name,
          email: response.user.email,
          role: response.user.role,
          preferredLanguage: response.user.preferred_language,
          accessToken: response.access_token,
          refreshToken: response.refresh_token
        };
      }
    })
  ],
  callbacks: {
    async jwt({ token, user }) {
      if (user) {
        token.sub = user.id;
        token.name = user.name;
        token.email = user.email;
        token.role = user.role;
        token.accessToken = user.accessToken;
        token.refreshToken = user.refreshToken;
      }
      return token;
    },
    async session({ session, token }) {
      if (session.user) {
        session.user.id = token.sub ?? "";
        session.user.role = (token.role as string) ?? "farmer";
        session.user.accessToken = (token.accessToken as string) ?? "";
        session.user.refreshToken = (token.refreshToken as string) ?? "";
      }
      return session;
    },
    authorized({ auth, request: { nextUrl } }) {
      const isLoggedIn = Boolean(auth?.user);
      const isDashboardRoute = nextUrl.pathname.startsWith("/dashboard");

      if (isDashboardRoute) {
        return isLoggedIn;
      }

      return true;
    }
  }
});
