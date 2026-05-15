export type InterviewType = "technical" | "behavioral" | "mix";

export interface Mentor {
  id: string;
  source: string;
  name: string;
  headline: string;
  summary: string;
  experience: unknown[];
  education: unknown[];
  skills: string[];
  personality_summary: string;
  inferred_company_tier: string;
  starter_chips: string[];
  raw_text?: string;
  created_at: string;
}

export interface MentorPersona {
  warmth: number;
  directness: number;
  challenge_level: number;
  formality: number;
  detail_depth: number;
}

export interface InterviewPersona {
  difficulty: number;
  followup_depth: number;
  friendliness: number;
  specificity: number;
  pressure: number;
}

export type HistoryMode = "mentor" | "interview";
export type HistoryRole = "user" | "mentor";

export interface HistoryEntry {
  id: string;
  timestamp: string;
  mode: HistoryMode;
  role: HistoryRole;
  mentor_id: string | null;
  mentor_name: string;
  content: string;
  metadata?: {
    question_number?: number;
    question_type?: string;
    feedback?: { tip: string; approach_hint: string };
  };
}

export interface ChatMessage {
  role: "user" | "assistant";
  content: string;
}

export interface ChatResponse {
  responses: Array<{
    mentor_id: string;
    mentor_name: string;
    content: string;
  }>;
}

export interface InterviewQuestion {
  number: number;
  text: string;
  type: string;
  asked_by: { mentor_id: string; name: string };
}

export interface InterviewFeedback {
  tip: string;
  approach_hint: string;
}

export interface InterviewSummary {
  overall_assessment: string;
  strengths: string[];
  weaknesses: string[];
  board_notes: string;
}

export interface QAPair {
  question: string;
  answer: string;
  question_type: string;
  asked_by: string;
}

export const DEFAULT_MENTOR_PERSONA: MentorPersona = {
  warmth: 0.5,
  directness: 0.5,
  challenge_level: 0.5,
  formality: 0.5,
  detail_depth: 0.5,
};

export const DEFAULT_INTERVIEW_PERSONA: InterviewPersona = {
  difficulty: 0.5,
  followup_depth: 0.5,
  friendliness: 0.5,
  specificity: 0.5,
  pressure: 0.5,
};

export type SessionTab = "mentor" | "interview";
export type InterviewPhase = "setup" | "active" | "complete";

export interface InterviewSessionState {
  phase: InterviewPhase;
  role: string;
  company: string;
  interviewType: InterviewType;
  sessionId: string | null;
  currentQuestion: InterviewQuestion | null;
  answer: string;
  qaPairs: QAPair[];
  summary: InterviewSummary | null;
}

export const DEFAULT_INTERVIEW_SESSION: InterviewSessionState = {
  phase: "setup",
  role: "",
  company: "",
  interviewType: "mix",
  sessionId: null,
  currentQuestion: null,
  answer: "",
  qaPairs: [],
  summary: null,
};

export function createHistoryId(): string {
  return crypto.randomUUID();
}
