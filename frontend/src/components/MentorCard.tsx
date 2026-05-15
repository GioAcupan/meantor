import { Loader2, Trash2 } from "lucide-react";
import { Switch } from "@/components/ui/switch";
import type { Mentor } from "@/lib/types";

interface MentorCardProps {
  mentor: Mentor;
  isActive: boolean;
  canActivate: boolean;
  onToggle: (id: string, next: boolean) => void;
  onDelete: (id: string) => void;
  deleting?: boolean;
}

export function MentorCard({
  mentor,
  isActive,
  canActivate,
  onToggle,
  onDelete,
  deleting = false,
}: MentorCardProps) {
  const initial = mentor.name?.trim().charAt(0).toUpperCase() || "?";
  const summary =
    mentor.personality_summary.length > 120
      ? `${mentor.personality_summary.slice(0, 120)}…`
      : mentor.personality_summary;

  return (
    <article className="glass-default edge-top-highlight card-meantor flex flex-col gap-4 p-5">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-3">
          <div
            className="flex h-12 w-12 shrink-0 items-center justify-center rounded-pill bg-[color:var(--accent-glow)] type-heading-sm font-bold text-brand"
            aria-hidden
          >
            {initial}
          </div>
          <div className="min-w-0">
            <h3 className="type-heading-sm truncate">{mentor.name}</h3>
            <p className="type-body-sm mt-1 text-[color:var(--text-secondary)]">{mentor.headline}</p>
          </div>
        </div>
        <button
          type="button"
          className="btn-meantor btn-meantor-ghost shrink-0 p-2"
          onClick={() => onDelete(mentor.id)}
          disabled={deleting}
          aria-label={`Delete ${mentor.name}`}
        >
          {deleting ? (
            <Loader2 className="h-4 w-4 animate-spin" />
          ) : (
            <Trash2 className="h-4 w-4" />
          )}
        </button>
      </div>

      <p className="type-body-sm text-[color:var(--text-secondary)]">{summary}</p>

      <div className="flex items-center justify-between gap-3 border-t border-[color:var(--border-subtle)] pt-4">
        <div className="flex flex-col gap-1">
          <span className="type-caption text-[color:var(--text-muted)]">Active on board</span>
          {!isActive && !canActivate && (
            <span className="type-body-sm text-[color:var(--signal-warning)]">Max 3 mentors active</span>
          )}
        </div>
        <Switch
          checked={isActive}
          disabled={!isActive && !canActivate}
          onCheckedChange={(checked) => onToggle(mentor.id, checked)}
          aria-label={`${isActive ? "Deactivate" : "Activate"} ${mentor.name}`}
        />
      </div>
    </article>
  );
}
