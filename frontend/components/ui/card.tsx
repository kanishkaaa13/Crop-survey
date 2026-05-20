import { cn } from "@/lib/utils";

export function Card({
  className,
  ...props
}: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "rounded-[28px] border border-white/40 bg-white/60 shadow-glass backdrop-blur dark:border-white/10 dark:bg-card/75",
        className
      )}
      {...props}
    />
  );
}
