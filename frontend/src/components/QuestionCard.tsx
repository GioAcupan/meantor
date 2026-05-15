import type { InterviewQuestion } from "@/lib/types";

interface QuestionCardProps {
  question: InterviewQuestion;
  progress: string;
}

export function QuestionCard({ question, progress }: QuestionCardProps) {
  return (
    <div className="glass-default edge-top-highlight card-meantor p-5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="badge-meantor badge-meantor-gradient">{progress}</span>
        <span className="badge-meantor badge-meantor-outline capitalize">{question.type}</span>
      </div>
      <p className="type-body-sm mt-3 text-[color:var(--text-muted)]">
        Asked by {question.asked_by.name}
      </p>
      <p className="type-heading-sm mt-3">{question.text}</p>
    </div>
  );
}
