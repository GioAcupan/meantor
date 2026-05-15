"""Interview endpoints: start, next, feedback, summary.

In-memory _SESSIONS dict tracks per-session state. Round-robin mentor assignment.
For 'mix' interviews: technical on odd-numbered questions, behavioral on even.
"""
from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from models.schemas import (
    AskedBy,
    Feedback,
    InterviewFeedbackRequest,
    InterviewFeedbackResponse,
    InterviewNextRequest,
    InterviewNextResponse,
    InterviewQuestion,
    InterviewStartRequest,
    InterviewStartResponse,
    InterviewSummary,
    InterviewSummaryRequest,
    InterviewSummaryResponse,
)
from services import gemini, prompts, storage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/interview", tags=["interview"])

_MAX_MENTORS = 3
_TOTAL_QUESTIONS = 5
_SESSIONS: dict[str, dict[str, Any]] = {}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _question_type_for(interview_type: str, question_number: int) -> str:
    if interview_type == "technical":
        return "technical"
    if interview_type == "behavioral":
        return "behavioral"
    return "technical" if question_number % 2 == 1 else "behavioral"


def _pick_mentor(active_mentor_ids: list[str], question_number: int) -> str:
    return active_mentor_ids[(question_number - 1) % len(active_mentor_ids)]


def _load_mentor_or_404(mentor_id: str) -> dict[str, Any]:
    mentor = storage.load_mentor(mentor_id)
    if not mentor:
        raise HTTPException(status_code=404, detail=f"Mentor {mentor_id} not found")
    return mentor


def _validate_active_mentors(active_mentor_ids: list[str]) -> list[str]:
    """Deduplicate and validate the mentor ID list. Returns the deduplicated list."""
    deduped = list(dict.fromkeys(active_mentor_ids))
    if not deduped:
        raise HTTPException(status_code=400, detail="At least one active mentor is required")
    if len(deduped) > _MAX_MENTORS:
        raise HTTPException(
            status_code=400,
            detail=f"At most {_MAX_MENTORS} active mentors are allowed",
        )
    return deduped


def _generate_question(
    mentor: dict[str, Any],
    persona: dict[str, float],
    role: str,
    company: str,
    interview_type: str,
    question_type: str,
    question_number: int,
) -> str:
    system = prompts.build_interviewer_prompt(
        mentor=mentor,
        persona=persona,
        role_applying_for=role,
        company_name=company,
        interview_type=interview_type,
        question_type=question_type,
    )
    user_prompt = prompts.interviewer_user_prompt(question_number, question_type)
    text = gemini.generate_single(system=system, user=user_prompt, temperature=0.5)
    return text.strip().strip('"') or "Tell me about a recent project you led."


def _generate_feedback(
    question: str,
    question_type: str,
    answer: str,
) -> Feedback:
    payload = gemini.generate_json(
        system=prompts.feedback_system_prompt(),
        user=prompts.feedback_user_prompt(question, question_type, answer),
        temperature=0.4,
    )
    return Feedback(
        tip=str(payload.get("tip") or "Add a concrete example with measurable impact.").strip(),
        approach_hint=str(
            payload.get("approach_hint")
            or "Structure your answer with situation, action, and outcome."
        ).strip(),
    )


@router.post("/start", response_model=InterviewStartResponse)
def start(request: InterviewStartRequest) -> InterviewStartResponse:
    request.active_mentor_ids = _validate_active_mentors(request.active_mentor_ids)

    session_id = str(uuid4())
    mentor_id = _pick_mentor(request.active_mentor_ids, question_number=1)
    mentor = _load_mentor_or_404(mentor_id)

    question_type = _question_type_for(request.interview_type, 1)
    question_text = _generate_question(
        mentor=mentor,
        persona=request.interview_persona.model_dump(),
        role=request.role_applying_for,
        company=request.company_name,
        interview_type=request.interview_type,
        question_type=question_type,
        question_number=1,
    )

    first_question = InterviewQuestion(
        number=1,
        text=question_text,
        type=question_type,
        asked_by=AskedBy(mentor_id=mentor_id, name=mentor.get("name", "Mentor")),
    )

    _SESSIONS[session_id] = {
        "active_mentor_ids": list(request.active_mentor_ids),
        "role_applying_for": request.role_applying_for,
        "company_name": request.company_name,
        "interview_type": request.interview_type,
        "questions": [first_question.model_dump()],
        "created_at": _utc_now_iso(),
    }

    return InterviewStartResponse(
        session_id=session_id,
        interview_type_used=request.interview_type,
        first_question=first_question,
    )


@router.post("/next", response_model=InterviewNextResponse)
def next_question(request: InterviewNextRequest) -> InterviewNextResponse:
    request.active_mentor_ids = _validate_active_mentors(request.active_mentor_ids)

    session = _SESSIONS.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    asked_questions: list[dict[str, Any]] = session.get("questions", [])
    previous = next(
        (q for q in asked_questions if int(q.get("number", 0)) == request.question_number),
        None,
    )
    if previous is None:
        raise HTTPException(
            status_code=400,
            detail=(
                f"question_number {request.question_number} not found in this session. "
                f"Valid numbers: {[int(q.get('number', 0)) for q in asked_questions]}"
            ),
        )

    previous_text = previous.get("text", "")
    previous_type = previous.get("type", "behavioral")

    feedback = _generate_feedback(previous_text, previous_type, request.previous_answer)

    if request.question_number >= _TOTAL_QUESTIONS:
        # Cache the final feedback so /interview/feedback can return it idempotently.
        session["final_feedback"] = feedback.model_dump()
        session["final_answer"] = request.previous_answer
        return InterviewNextResponse(
            feedback_on_previous=feedback,
            next_question=None,
            is_final=True,
        )

    next_number = request.question_number + 1
    mentor_id = _pick_mentor(request.active_mentor_ids, next_number)
    mentor = _load_mentor_or_404(mentor_id)
    question_type = _question_type_for(request.interview_type, next_number)

    question_text = _generate_question(
        mentor=mentor,
        persona=request.interview_persona.model_dump(),
        role=session["role_applying_for"],
        company=session["company_name"],
        interview_type=request.interview_type,
        question_type=question_type,
        question_number=next_number,
    )

    next_q = InterviewQuestion(
        number=next_number,
        text=question_text,
        type=question_type,
        asked_by=AskedBy(mentor_id=mentor_id, name=mentor.get("name", "Mentor")),
    )
    session["questions"].append(next_q.model_dump())

    return InterviewNextResponse(
        feedback_on_previous=feedback,
        next_question=next_q,
        is_final=False,
    )


@router.post("/feedback", response_model=InterviewFeedbackResponse)
def final_feedback(request: InterviewFeedbackRequest) -> InterviewFeedbackResponse:
    session = _SESSIONS.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    # Return cached final feedback if /next already generated it for the same answer
    cached = session.get("final_feedback")
    if cached and session.get("final_answer") == request.final_answer:
        return InterviewFeedbackResponse(feedback_on_final=Feedback(**cached))

    last_question = (session.get("questions") or [{}])[-1]
    feedback = _generate_feedback(
        question=last_question.get("text", ""),
        question_type=last_question.get("type", "behavioral"),
        answer=request.final_answer,
    )
    # Persist so subsequent calls are also idempotent
    session["final_feedback"] = feedback.model_dump()
    session["final_answer"] = request.final_answer
    return InterviewFeedbackResponse(feedback_on_final=feedback)


@router.post("/summary", response_model=InterviewSummaryResponse)
def summary(request: InterviewSummaryRequest) -> InterviewSummaryResponse:
    session = _SESSIONS.get(request.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Interview session not found")

    interviewer_names: list[str] = []
    for mid in request.active_mentor_ids:
        mentor = storage.load_mentor(mid)
        if mentor:
            interviewer_names.append(mentor.get("name", "Mentor"))

    qa_pairs = [entry.model_dump() for entry in request.all_questions_and_answers]
    payload = gemini.generate_json(
        system=prompts.summary_system_prompt(),
        user=prompts.summary_user_prompt(
            role_applying_for=request.role_applying_for,
            company_name=request.company_name,
            interviewer_names=interviewer_names,
            qa_pairs=qa_pairs,
        ),
        temperature=0.4,
    )

    strengths_raw = payload.get("strengths") or []
    weaknesses_raw = payload.get("weaknesses") or []

    summary_obj = InterviewSummary(
        overall_assessment=str(
            payload.get("overall_assessment")
            or "Solid performance overall with room to sharpen specifics."
        ).strip(),
        strengths=[str(s).strip() for s in strengths_raw if str(s).strip()][:5]
        or ["Clear communication", "Structured thinking", "Relevant experience"],
        weaknesses=[str(w).strip() for w in weaknesses_raw if str(w).strip()][:5]
        or ["Add more concrete metrics", "Tighten the narrative arc"],
        board_notes=str(
            payload.get("board_notes")
            or "The panel found the candidate thoughtful and engaged."
        ).strip(),
    )

    return InterviewSummaryResponse(summary=summary_obj)
