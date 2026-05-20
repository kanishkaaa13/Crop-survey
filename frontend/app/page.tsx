import Link from "next/link";

import { Button } from "@/components/ui/button";
import { GlassPanel } from "@/components/ui/glass-panel";

export default function HomePage() {
  return (
    <main className="mx-auto flex min-h-screen max-w-7xl flex-col px-6 py-10 lg:px-10">
      <section className="grid flex-1 items-center gap-12 lg:grid-cols-[1.15fr_0.85fr]">
        <div className="space-y-8">
          <div className="inline-flex rounded-full border border-white/40 bg-white/50 px-4 py-2 text-sm font-medium text-emerald-800 shadow-glass backdrop-blur">
            Production foundation for AI crop analytics
          </div>
          <div className="space-y-5">
            <h1 className="max-w-4xl text-5xl font-semibold tracking-tight text-emerald-950 md:text-6xl dark:text-emerald-50">
              AgroVision turns field imagery into crop health, yield, and advisory intelligence.
            </h1>
            <p className="max-w-2xl text-lg text-emerald-900/75 dark:text-emerald-50/70">
              This first phase lays the backend, database, frontend, and authentication foundations for a full
              agriculture SaaS platform.
            </p>
          </div>
          <div className="flex flex-wrap gap-4">
            <Button asChild size="lg">
              <Link href="/signup">Create account</Link>
            </Button>
            <Button asChild size="lg" variant="secondary">
              <Link href="/login">Sign in</Link>
            </Button>
            <Button asChild size="lg" variant="outline">
              <Link href="/dashboard">Open dashboard</Link>
            </Button>
          </div>
        </div>
        <GlassPanel className="grid gap-4 p-6">
          <div className="rounded-3xl bg-emerald-950 p-5 text-emerald-50">
            <p className="text-sm uppercase tracking-[0.2em] text-emerald-200">Phase one</p>
            <h2 className="mt-2 text-2xl font-semibold">Backend + auth + local Windows setup</h2>
            <p className="mt-3 text-sm text-emerald-100/80">
              FastAPI, PostgreSQL, Alembic, Redis, Celery, Next.js 15, React 19, and a protected app shell.
            </p>
          </div>
          <div className="grid gap-3 sm:grid-cols-2">
            {[
              "JWT access and refresh tokens",
              "Role-based users",
              "PostgreSQL-ready models",
              "NextAuth credentials flow"
            ].map((item) => (
              <div key={item} className="rounded-2xl border border-white/50 bg-white/60 p-4 text-sm shadow-glass backdrop-blur">
                {item}
              </div>
            ))}
          </div>
        </GlassPanel>
      </section>
    </main>
  );
}
