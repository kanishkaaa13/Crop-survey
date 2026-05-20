import { Loader2 } from "lucide-react";

interface LoadingOverlayProps {
  progress?: number;
  message?: string;
}

export function LoadingOverlay({ progress = 0, message = "Loading 3D assets..." }: LoadingOverlayProps) {
  return (
    <div className="absolute inset-0 z-20 flex flex-col items-center justify-center gap-3 bg-slate-950/90 text-white">
      <Loader2 className="h-12 w-12 animate-spin" />
      <div className="text-center text-sm font-medium text-slate-100">{message}</div>
      <div className="w-72 overflow-hidden rounded-full border border-white/10 bg-slate-900">
        <div className="h-2 bg-emerald-400 transition-all duration-300" style={{ width: `${Math.round(progress)}%` }} />
      </div>
      <div className="text-xs text-slate-400">{Math.round(progress)}% complete</div>
    </div>
  );
}
