import type { InterviewFeedback } from "@/lib/types";

interface FeedbackCardProps {
  feedback: InterviewFeedback;
}

export function FeedbackCard({ feedback }: FeedbackCardProps) {
  return (
    <div className="glass-liquid edge-top-highlight card-meantor border-l-4 border-[color:var(--signal-info)] p-4">
      <p className="type-caption text-[color:var(--signal-info)]">Coach feedback</p>
      <p className="type-body-md mt-2">{feedback.tip}</p>
      <p className="type-body-sm mt-3 text-[color:var(--text-secondary)]">
        <span className="font-medium text-[color:var(--text-primary)]">Approach: </span>
        {feedback.approach_hint}
      </p>
    </div>
  );
}
