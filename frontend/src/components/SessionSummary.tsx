import type { InterviewSummary } from "@/lib/types";

interface SessionSummaryProps {
  summary: InterviewSummary;
  onRestart: () => void;
}

export function SessionSummary({ summary, onRestart }: SessionSummaryProps) {
  return (
    <div className="glass-default edge-top-highlight card-meantor space-y-6 p-6">
      <div>
        <p className="type-overline text-brand">Interview complete</p>
        <h2 className="type-heading-md mt-2">Session summary</h2>
      </div>

      <section>
        <h3 className="type-heading-sm">Overall assessment</h3>
        <p className="type-body-md mt-2 text-[color:var(--text-secondary)]">{summary.overall_assessment}</p>
      </section>

      <section className="grid gap-6 md:grid-cols-2">
        <div>
          <h3 className="type-heading-sm text-[color:var(--signal-success)]">Strengths</h3>
          <ul className="mt-3 list-disc space-y-2 pl-5 type-body-md text-[color:var(--text-secondary)]">
            {summary.strengths.map((s) => (
              <li key={s}>{s}</li>
            ))}
          </ul>
        </div>
        <div>
          <h3 className="type-heading-sm text-[color:var(--signal-warning)]">Areas to improve</h3>
          <ul className="mt-3 list-disc space-y-2 pl-5 type-body-md text-[color:var(--text-secondary)]">
            {summary.weaknesses.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        </div>
      </section>

      <section>
        <h3 className="type-heading-sm">Board notes</h3>
        <p className="type-body-md mt-2 text-[color:var(--text-secondary)]">{summary.board_notes}</p>
      </section>

      <button type="button" className="btn-meantor btn-meantor-secondary" onClick={onRestart}>
        Start New Interview
      </button>
    </div>
  );
}
