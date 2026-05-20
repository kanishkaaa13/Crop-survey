import Link from "next/link";

import { SignOutButton } from "@/components/auth/signout-button";
import { GlassPanel } from "@/components/ui/glass-panel";

type DashboardShellProps = {
  children: React.ReactNode;
  user?: {
    name?: string | null;
    email?: string | null;
    role?: string;
  };
};

const navigation = [
  { href: "/dashboard", label: "Overview" },
  { href: "/dashboard/fields", label: "Fields" },
  { href: "/dashboard/uploads", label: "Uploads" }
];

export function DashboardShell({ children, user }: DashboardShellProps) {
  return (
    <div className="min-h-screen px-6 py-6 lg:px-10">
      <header className="mx-auto flex max-w-7xl flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:gap-8">
          <Link href="/dashboard" className="text-lg font-semibold tracking-tight text-emerald-950 dark:text-emerald-50">
            AgroVision
          </Link>
          <nav className="flex flex-wrap gap-3">
            {navigation.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="rounded-2xl border border-emerald-200/80 bg-white/80 px-4 py-2 text-sm font-medium text-emerald-900 transition hover:border-emerald-300 hover:bg-emerald-50 dark:border-emerald-700/40 dark:bg-card/80 dark:text-emerald-100"
              >
                {item.label}
              </Link>
            ))}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          <GlassPanel className="px-4 py-2 text-sm">
            <div className="font-medium">{user?.name ?? "Authenticated user"}</div>
            <div className="text-xs text-emerald-900/65 dark:text-emerald-50/60">
              {user?.email ?? "Auth foundation active"} {user?.role ? `· ${user.role}` : ""}
            </div>
          </GlassPanel>
          <SignOutButton />
        </div>
      </header>
      <div className="mx-auto mt-8 max-w-7xl">{children}</div>
    </div>
  );
}
