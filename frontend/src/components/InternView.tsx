import { useState } from "react";
import { Loader2 } from "lucide-react";
import { ChatBubble } from "@/components/ChatBubble";
import { ErrorBanner } from "@/components/ErrorBanner";
import { QuestionCard } from "@/components/QuestionCard";
import { SessionSummary } from "@/components/SessionSummary";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import {
  finalFeedback,
  interviewSummary,
  nextQuestion,
  startInterview,
} from "@/lib/api";
import {
  createHistoryId,
  DEFAULT_INTERVIEW_SESSION,
  type HistoryEntry,
  type InterviewFeedback,
  type InterviewPersona,
  type InterviewQuestion,
  type InterviewSessionState,
  type InterviewType,
  type Mentor,
  type QAPair,
} from "@/lib/types";

interface InternViewProps {
  activeMentorIds: string[];
  activeMentors: Mentor[];
  interviewPersona: InterviewPersona;
  interviewState: InterviewSessionState;
  setInterviewState: React.Dispatch<React.SetStateAction<InterviewSessionState>>;
  history: HistoryEntry[];
  setHistory: React.Dispatch<React.SetStateAction<HistoryEntry[]>>;
}

export function InternView({
  activeMentorIds,
  activeMentors,
  interviewPersona,
  interviewState,
  setInterviewState,
  history,
  setHistory,
}: InternViewProps) {
  const {
    phase,
    role,
    company,
    interviewType,
    sessionId,
    currentQuestion,
    answer,
    qaPairs,
    summary,
  } = interviewState;

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const interviewHistory = history.filter((h) => h.mode === "interview");

  const patch = (partial: Partial<InterviewSessionState>) => {
    setInterviewState((prev) => ({ ...prev, ...partial }));
  };

  const appendHistory = (entry: HistoryEntry) => {
    setHistory((prev) => [...prev, entry]);
  };

  const attachFeedbackToEntry = (entryId: string, feedback: InterviewFeedback) => {
    setHistory((prev) =>
      prev.map((e) =>
        e.id === entryId
          ? {
              ...e,
              metadata: {
                ...e.metadata,
                feedback,
              },
            }
          : e,
      ),
    );
  };

  const questionToEntry = (q: InterviewQuestion): HistoryEntry => ({
    id: createHistoryId(),
    timestamp: new Date().toISOString(),
    mode: "interview",
    role: "mentor",
    mentor_id: q.asked_by.mentor_id,
    mentor_name: q.asked_by.name,
    content: q.text,
    metadata: {
      question_number: q.number,
      question_type: q.type,
    },
  });

  const resetInterview = () => {
    setInterviewState({
      ...DEFAULT_INTERVIEW_SESSION,
      role: interviewState.role,
      company: interviewState.company,
      interviewType: interviewState.interviewType,
    });
    setError(null);
  };

  const completeInterview = async (pairs: QAPair[]) => {
    if (!sessionId) return;
    const { summary: s } = await interviewSummary(
      sessionId,
      activeMentorIds,
      pairs,
      role.trim(),
      company.trim(),
    );
    patch({ summary: s, currentQuestion: null, phase: "complete" });
  };

  const handleStart = async () => {
    if (!role.trim() || !company.trim()) {
      setError("Role and company are required.");
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const res = await startInterview(
        activeMentorIds,
        role.trim(),
        company.trim(),
        interviewType,
        interviewPersona,
      );
      patch({
        sessionId: res.session_id,
        currentQuestion: res.first_question,
        phase: "active",
        qaPairs: [],
        summary: null,
        answer: "",
      });
      appendHistory(questionToEntry(res.first_question));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start interview");
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitAnswer = async () => {
    if (!sessionId || !currentQuestion || !answer.trim() || loading) return;

    const trimmed = answer.trim();
    const qNum = currentQuestion.number;
    const answerEntryId = createHistoryId();
    const pair: QAPair = {
      question: currentQuestion.text,
      answer: trimmed,
      question_type: currentQuestion.type,
      asked_by: currentQuestion.asked_by.name,
    };

    appendHistory({
      id: answerEntryId,
      timestamp: new Date().toISOString(),
      mode: "interview",
      role: "user",
      mentor_id: null,
      mentor_name: "You",
      content: trimmed,
      metadata: { question_number: qNum },
    });

    const updatedPairs = [...qaPairs, pair];
    patch({ qaPairs: updatedPairs, answer: "" });
    setLoading(true);
    setError(null);

    try {
      if (qNum < 5) {
        const res = await nextQuestion(
          sessionId,
          activeMentorIds,
          trimmed,
          qNum + 1,
          interviewType,
          interviewPersona,
        );
        attachFeedbackToEntry(answerEntryId, res.feedback_on_previous);

        if (res.is_final) {
          await completeInterview(updatedPairs);
        } else if (res.next_question) {
          patch({ currentQuestion: res.next_question });
          appendHistory(questionToEntry(res.next_question));
        } else {
          setError("Interview ended unexpectedly. Please try again.");
        }
      } else {
        const fb = await finalFeedback(sessionId, activeMentorIds, trimmed);
        attachFeedbackToEntry(answerEntryId, fb.feedback_on_final);
        await completeInterview(updatedPairs);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit answer");
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && (e.metaKey || e.ctrlKey)) {
      e.preventDefault();
      void handleSubmitAnswer();
    }
  };

  if (phase === "setup") {
    return (
      <div className="glass-default edge-top-highlight card-meantor max-w-lg space-y-5 p-6">
        <div>
          <h2 className="type-heading-sm">Interview setup</h2>
          <p className="type-body-sm mt-1 text-[color:var(--text-secondary)]">
            Panel: {activeMentors.map((m) => m.name).join(", ")}
          </p>
        </div>
        <div className="space-y-2">
          <Label htmlFor="role">Role applying for</Label>
          <Input
            id="role"
            value={role}
            onChange={(e) => {
              patch({ role: e.target.value });
              if (error) setError(null);
            }}
            placeholder="Backend Engineer"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="company">Company</Label>
          <Input
            id="company"
            value={company}
            onChange={(e) => {
              patch({ company: e.target.value });
              if (error) setError(null);
            }}
            placeholder="Stripe"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="type">Interview type</Label>
          <select
            id="type"
            className="input-meantor w-full"
            value={interviewType}
            onChange={(e) => patch({ interviewType: e.target.value as InterviewType })}
          >
            <option value="mix">Mix</option>
            <option value="technical">Technical</option>
            <option value="behavioral">Behavioral</option>
          </select>
        </div>
        {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
        <button
          type="button"
          className="btn-meantor btn-meantor-gradient w-full"
          disabled={loading}
          onClick={() => void handleStart()}
        >
          {loading ? (
            <span className="inline-flex items-center gap-2">
              <Loader2 className="h-4 w-4 animate-spin" />
              Starting…
            </span>
          ) : (
            "Start Interview"
          )}
        </button>
      </div>
    );
  }

  if (phase === "complete" && summary) {
    return <SessionSummary summary={summary} onRestart={resetInterview} />;
  }

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-4">
      <div className="flex-1 space-y-4 overflow-y-auto pr-2">
        {interviewHistory.map((entry) => (
          <ChatBubble key={entry.id} entry={entry} />
        ))}
      </div>

      {currentQuestion && (
        <div className="shrink-0 space-y-4 border-t border-[color:var(--border-subtle)] pt-4">
          <QuestionCard
            question={currentQuestion}
            progress={`Question ${currentQuestion.number} of 5`}
          />
          <Textarea
            value={answer}
            onChange={(e) => {
              patch({ answer: e.target.value });
              if (error) setError(null);
            }}
            onKeyDown={handleAnswerKeyDown}
            placeholder="Type your answer… (Ctrl+Enter to submit)"
            disabled={loading}
            rows={4}
          />
          {error && <ErrorBanner message={error} onDismiss={() => setError(null)} />}
          <button
            type="button"
            className="btn-meantor btn-meantor-primary"
            disabled={loading || !answer.trim()}
            onClick={() => void handleSubmitAnswer()}
          >
            {loading ? (
              <span className="inline-flex items-center gap-2">
                <Loader2 className="h-4 w-4 animate-spin" />
                Submitting…
              </span>
            ) : currentQuestion.number < 5 ? (
              "Next Question →"
            ) : (
              "Finish Interview"
            )}
          </button>
        </div>
      )}
    </div>
  );
}
