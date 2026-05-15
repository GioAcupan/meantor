import { FeedbackCard } from "@/components/FeedbackCard";
import type { HistoryEntry } from "@/lib/types";
import { cn, mentorAccentHue } from "@/lib/utils";

interface ChatBubbleProps {
  entry: HistoryEntry;
}

function modeLabel(mode: HistoryEntry["mode"]): string {
  return mode === "mentor" ? "Mentor Chat" : "INTERN-View";
}

export function ChatBubble({ entry }: ChatBubbleProps) {
  const isUser = entry.role === "user";
  const meta = entry.metadata;
  const hue = mentorAccentHue(entry.mentor_id);
  const accentStyle = entry.mentor_id
    ? ({ borderLeftWidth: 3, borderLeftColor: `hsl(${hue} 70% 45%)` } as const)
    : undefined;

  return (
    <div className={cn("flex w-full flex-col gap-2", isUser ? "items-end" : "items-start")}>
      <div className={cn("flex w-full", isUser ? "justify-end" : "justify-start")}>
        <div
          className={cn(
            "max-w-[85%] rounded-[var(--radius-lg)] px-4 py-3",
            "glass-default edge-top-highlight",
          )}
          style={!isUser ? accentStyle : undefined}
        >
          {!isUser && (
            <div className="mb-2 flex flex-wrap items-center gap-2">
              <span
                className="badge-meantor badge-meantor-subtle"
                style={entry.mentor_id ? { borderColor: `hsl(${hue} 50% 40% / 0.5)` } : undefined}
              >
                {entry.mentor_name} · {modeLabel(entry.mode)}
              </span>
              {meta?.question_number != null && (
                <span className="badge-meantor badge-meantor-outline">
                  Q{meta.question_number} · {meta.question_type}
                </span>
              )}
            </div>
          )}
          {isUser && (
            <span className="type-caption mb-1 block text-[color:var(--text-muted)]">You</span>
          )}
          <p className="type-body-md whitespace-pre-wrap">{entry.content}</p>
        </div>
      </div>
      {isUser && meta?.feedback && (
        <div className="w-full max-w-[85%]">
          <FeedbackCard feedback={meta.feedback} />
        </div>
      )}
    </div>
  );
}
