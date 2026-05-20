import { cn } from "@/lib/utils";

export function GlassPanel({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-[28px] border border-white/45 bg-white/55 shadow-glass backdrop-blur dark:border-white/10 dark:bg-card/80",
        className
      )}
      {...props}
    />
  );
}
