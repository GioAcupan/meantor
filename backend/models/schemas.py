from __future__ import annotations

from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str


class MentorPersona(BaseModel):
    warmth: float = 0.5
    directness: float = 0.5
    challenge_level: float = 0.5
    formality: float = 0.5
    detail_depth: float = 0.5


class InterviewPersona(BaseModel):
    difficulty: float = 0.5
    followup_depth: float = 0.5
    friendliness: float = 0.5
    specificity: float = 0.5
    pressure: float = 0.5


class Mentor(BaseModel):
    id: str
    source: Literal["pdf"] = "pdf"
    name: str
    headline: str = ""
    summary: str = ""
    experience: list[Any] = Field(default_factory=list)
    education: list[Any] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    personality_summary: str = ""
    inferred_company_tier: Literal["big_tech", "mid_market", "startup", "unknown"] = "unknown"
    starter_chips: list[str] = Field(default_factory=list)
    raw_text: str = ""
    created_at: str


class UploadResponse(BaseModel):
    mentor_id: str
    mentor: Mentor
    fallback: bool = False
    warning: Optional[str] = None


class MentorListResponse(BaseModel):
    mentors: list[Mentor]


class MentorDeleteResponse(BaseModel):
    deleted: bool


class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "mentor"] = "user"
    content: str


class ChatRequest(BaseModel):
    active_mentor_ids: list[str]
    messages: list[ChatMessage]
    persona: MentorPersona = Field(default_factory=MentorPersona)


class ChatResponseItem(BaseModel):
    mentor_id: str
    mentor_name: str
    content: str


class ChatResponse(BaseModel):
    responses: list[ChatResponseItem]


class AskedBy(BaseModel):
    mentor_id: str
    name: str


class InterviewQuestion(BaseModel):
    number: int
    text: str
    type: Literal["technical", "behavioral"]
    asked_by: AskedBy


class InterviewStartRequest(BaseModel):
    active_mentor_ids: list[str]
    role_applying_for: str
    company_name: str
    interview_type: Literal["mix", "technical", "behavioral"] = "mix"
    interview_persona: InterviewPersona = Field(default_factory=InterviewPersona)


class InterviewStartResponse(BaseModel):
    session_id: str
    interview_type_used: Literal["mix", "technical", "behavioral"]
    first_question: InterviewQuestion


class InterviewNextRequest(BaseModel):
    session_id: str
    active_mentor_ids: list[str]
    previous_answer: str
    question_number: int
    interview_type: Literal["mix", "technical", "behavioral"] = "mix"
    interview_persona: InterviewPersona = Field(default_factory=InterviewPersona)


class Feedback(BaseModel):
    tip: str
    approach_hint: str


class InterviewNextResponse(BaseModel):
    feedback_on_previous: Feedback
    next_question: Optional[InterviewQuestion] = None
    is_final: bool


class InterviewFeedbackRequest(BaseModel):
    session_id: str
    active_mentor_ids: list[str]
    final_answer: str


class InterviewFeedbackResponse(BaseModel):
    feedback_on_final: Feedback


class QAEntry(BaseModel):
    question: str
    answer: str
    question_type: Optional[str] = None
    asked_by: Optional[AskedBy] = None


class InterviewSummaryRequest(BaseModel):
    session_id: str
    active_mentor_ids: list[str]
    all_questions_and_answers: list[QAEntry]
    role_applying_for: str
    company_name: str


class InterviewSummary(BaseModel):
    overall_assessment: str
    strengths: list[str]
    weaknesses: list[str]
    board_notes: str


class InterviewSummaryResponse(BaseModel):
    summary: InterviewSummary
