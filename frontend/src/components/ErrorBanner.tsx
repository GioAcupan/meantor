import { X } from "lucide-react";

interface ErrorBannerProps {
  message: string;
  onDismiss: () => void;
}

export function ErrorBanner({ message, onDismiss }: ErrorBannerProps) {
  return (
    <div
      role="alert"
      className="flex items-start justify-between gap-3 rounded-[var(--radius-lg)] border border-[color:var(--signal-error)] bg-[color:rgba(var(--brand-rgb),0.08)] px-3 py-2"
    >
      <p className="type-body-sm text-[color:var(--signal-error)]">{message}</p>
      <button
        type="button"
        className="btn-meantor btn-meantor-ghost shrink-0 p-1"
        onClick={onDismiss}
        aria-label="Dismiss error"
      >
        <X className="h-4 w-4" />
      </button>
    </div>
  );
}
