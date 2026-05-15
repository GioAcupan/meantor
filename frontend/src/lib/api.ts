import type {
  ChatMessage,
  ChatResponse,
  InterviewFeedback,
  InterviewPersona,
  InterviewQuestion,
  InterviewSummary,
  InterviewType,
  Mentor,
  MentorPersona,
  QAPair,
} from "@/lib/types";

const API_BASE = "/api";

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = (await res.json()) as { error?: string; detail?: string | { msg: string }[] };
      if (body.error) message = body.error;
      else if (typeof body.detail === "string") message = body.detail;
      else if (Array.isArray(body.detail)) message = body.detail.map((d) => d.msg).join(", ");
    } catch {
      /* ignore parse errors */
    }
    throw new Error(message);
  }
  return res.json() as Promise<T>;
}

export async function uploadPDF(file: File): Promise<{ mentor_id: string; mentor: Mentor }> {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API_BASE}/upload`, { method: "POST", body: form });
  return handleResponse(res);
}

export async function getMentors(): Promise<{ mentors: Mentor[] }> {
  const res = await fetch(`${API_BASE}/mentors`);
  return handleResponse(res);
}

export async function deleteMentor(id: string): Promise<{ deleted: boolean }> {
  const res = await fetch(`${API_BASE}/mentors/${id}`, { method: "DELETE" });
  return handleResponse(res);
}

export async function chat(
  activeMentorIds: string[],
  messages: ChatMessage[],
  persona: MentorPersona,
): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      active_mentor_ids: activeMentorIds,
      messages,
      persona,
    }),
  });
  return handleResponse(res);
}

export async function startInterview(
  activeMentorIds: string[],
  role: string,
  company: string,
  type: InterviewType,
  interviewPersona: InterviewPersona,
): Promise<{
  session_id: string;
  interview_type_used: InterviewType;
  first_question: InterviewQuestion;
}> {
  const res = await fetch(`${API_BASE}/interview/start`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      active_mentor_ids: activeMentorIds,
      role_applying_for: role,
      company_name: company,
      interview_type: type,
      interview_persona: interviewPersona,
    }),
  });
  return handleResponse(res);
}

export async function nextQuestion(
  sessionId: string,
  activeMentorIds: string[],
  previousAnswer: string,
  questionNumber: number,
  type: InterviewType,
  interviewPersona: InterviewPersona,
): Promise<{
  feedback_on_previous: InterviewFeedback;
  next_question: InterviewQuestion | null;
  is_final: boolean;
}> {
  const res = await fetch(`${API_BASE}/interview/next`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: sessionId,
      active_mentor_ids: activeMentorIds,
      previous_answer: previousAnswer,
      question_number: questionNumber,
      interview_type: type,
      interview_persona: interviewPersona,
    }),
  });
  return handleResponse(res);
}

export async function finalFeedback(
  sessionId: string,
  activeMentorIds: string[],
  finalAnswer: string,
): Promise<{ feedback_on_final: InterviewFeedback }> {
  const res = await fetch(`${API_BASE}/interview/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: sessionId,
      active_mentor_ids: activeMentorIds,
      final_answer: finalAnswer,
    }),
  });
  return handleResponse(res);
}

export async function interviewSummary(
  sessionId: string,
  activeMentorIds: string[],
  qaPairs: QAPair[],
  role: string,
  company: string,
): Promise<{ summary: InterviewSummary }> {
  const res = await fetch(`${API_BASE}/interview/summary`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      session_id: sessionId,
      active_mentor_ids: activeMentorIds,
      all_questions_and_answers: qaPairs,
      role_applying_for: role,
      company_name: company,
    }),
  });
  return handleResponse(res);
}
