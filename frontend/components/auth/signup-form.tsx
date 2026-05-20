"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import { zodResolver } from "@hookform/resolvers/zod";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { registerUser } from "@/services/auth-service";

const schema = z.object({
  full_name: z.string().min(2),
  email: z.string().email(),
  password: z.string().min(8),
  role: z.enum(["farmer", "agronomist", "admin"]),
  preferred_language: z.enum(["en", "hi", "mr"])
});

type SignupValues = z.infer<typeof schema>;

export function SignupForm() {
  const router = useRouter();
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  const form = useForm<SignupValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      full_name: "",
      email: "",
      password: "",
      role: "farmer",
      preferred_language: "en"
    }
  });

  const onSubmit = (values: SignupValues) => {
    setErrorMessage(null);
    startTransition(async () => {
      try {
        await registerUser(values);
        router.push("/login");
      } catch (error) {
        setErrorMessage(error instanceof Error ? error.message : "Unable to create account.");
      }
    });
  };

  return (
    <Card className="w-full max-w-lg space-y-6 p-8">
      <div className="space-y-2">
        <p className="text-sm uppercase tracking-[0.24em] text-emerald-700 dark:text-emerald-300">Create account</p>
        <h1 className="text-3xl font-semibold">Start your AgroVision workspace</h1>
        <p className="text-sm text-emerald-900/70 dark:text-emerald-50/70">
          This form writes to the FastAPI authentication API and sets up the foundation roles.
        </p>
      </div>

      <form className="grid gap-4" onSubmit={form.handleSubmit(onSubmit)}>
        <div className="space-y-2">
          <Label htmlFor="full_name">Full name</Label>
          <Input id="full_name" {...form.register("full_name")} />
          <FieldError message={form.formState.errors.full_name?.message} />
        </div>

        <div className="space-y-2">
          <Label htmlFor="email">Email</Label>
          <Input id="email" type="email" {...form.register("email")} />
          <FieldError message={form.formState.errors.email?.message} />
        </div>

        <div className="space-y-2">
          <Label htmlFor="password">Password</Label>
          <Input id="password" type="password" {...form.register("password")} />
          <FieldError message={form.formState.errors.password?.message} />
        </div>

        <div className="grid gap-4 sm:grid-cols-2">
          <div className="space-y-2">
            <Label htmlFor="role">Role</Label>
            <select
              id="role"
              className="flex h-11 w-full rounded-xl border border-border bg-white/70 px-3 text-sm outline-none ring-offset-background transition focus-visible:ring-2 focus-visible:ring-ring dark:bg-card/70"
              {...form.register("role")}
            >
              <option value="farmer">Farmer</option>
              <option value="agronomist">Agronomist</option>
              <option value="admin">Admin</option>
            </select>
          </div>
          <div className="space-y-2">
            <Label htmlFor="preferred_language">Language</Label>
            <select
              id="preferred_language"
              className="flex h-11 w-full rounded-xl border border-border bg-white/70 px-3 text-sm outline-none ring-offset-background transition focus-visible:ring-2 focus-visible:ring-ring dark:bg-card/70"
              {...form.register("preferred_language")}
            >
              <option value="en">English</option>
              <option value="hi">Hindi</option>
              <option value="mr">Marathi</option>
            </select>
          </div>
        </div>

        {errorMessage ? <FieldError message={errorMessage} /> : null}

        <Button className="w-full" type="submit" disabled={isPending}>
          {isPending ? "Creating account..." : "Create account"}
        </Button>
      </form>

      <p className="text-sm text-emerald-900/75 dark:text-emerald-50/70">
        Already have an account?{" "}
        <Link className="font-medium text-emerald-700 underline-offset-4 hover:underline" href="/login">
          Sign in
        </Link>
      </p>
    </Card>
  );
}

function FieldError({ message }: { message?: string }) {
  if (!message) {
    return null;
  }

  return <p className="text-sm text-rose-600">{message}</p>;
}
