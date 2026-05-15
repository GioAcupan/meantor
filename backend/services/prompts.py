"""All Gemini system prompts and prompt builders for Meantor.

Keep prompts deterministic and short — sprint constraints over flourish.
"""
from __future__ import annotations

from typing import Any


def _format_experience(experience: list[Any]) -> str:
    if not experience:
        return "(no experience listed)"
    lines: list[str] = []
    for item in experience[:10]:
        if isinstance(item, dict):
            title = item.get("title") or item.get("role") or ""
            company = item.get("company") or ""
            dates = item.get("dates") or item.get("duration") or ""
            piece = " — ".join(p for p in [title, company, dates] if p)
            lines.append(f"- {piece}" if piece else f"- {item}")
        else:
            lines.append(f"- {item}")
    return "\n".join(lines)


def _format_skills(skills: list[str]) -> str:
    if not skills:
        return "(no listed skills)"
    return ", ".join(skills[:25])


def _slider_block(label_map: dict[str, str], persona: dict[str, float]) -> str:
    lines = []
    for key, label in label_map.items():
        val = float(persona.get(key, 0.5))
        lines.append(f"- {label}: {val:.2f}/1.0")
    return "\n".join(lines)


_MENTOR_SLIDERS = {
    "warmth": "Warmth",
    "directness": "Directness",
    "challenge_level": "Challenge Level",
    "formality": "Formality",
    "detail_depth": "Detail Depth",
}

_INTERVIEW_SLIDERS = {
    "difficulty": "Difficulty",
    "followup_depth": "Follow-up Depth",
    "friendliness": "Friendliness",
    "specificity": "Specificity",
    "pressure": "Pressure",
}


def personality_system_prompt(extract_name: bool = False) -> str:
    base = (
        "You are a profile analyst. Given LinkedIn-style profile data, you produce "
        "a tight personality model.\n\n"
        "Return ONLY valid JSON with exactly these keys:\n"
        '  "personality_summary": string (2-3 sentences describing communication style)\n'
        '  "company_tier": one of "big_tech", "mid_market", "startup", "unknown"\n'
        '  "starter_chips": array of EXACTLY 2 strings — '
        "[0] profile-specific question someone might ask this mentor, "
        "[1] universal mentor question.\n"
    )
    if extract_name:
        base += (
            '  "name": the person\'s full name extracted from the raw profile text '
            "(first and last name only, Title Case). Return empty string if not found.\n"
            '  "headline": the person\'s professional headline / current role title '
            "(1 line). Return empty string if not found.\n"
        )
    return base


def personality_user_prompt(profile: dict[str, Any]) -> str:
    name = profile.get("name", "Unknown")
    lines = [
        f"Name: {name}",
        f"Headline: {profile.get('headline', '')}",
        f"Summary: {profile.get('summary', '')}",
        f"Experience:\n{_format_experience(profile.get('experience', []))}",
        f"Skills: {_format_skills(profile.get('skills', []))}",
    ]
    # When the heuristic could not find a name, include a raw text excerpt so
    # Gemini can locate it. Limit to ~2000 chars to avoid prompt bloat.
    if name == "Unknown":
        raw = (profile.get("raw_text") or "").strip()
        if raw:
            lines.append(
                f"\nRaw profile text (first 2000 chars):\n{raw[:2000]}"
            )
    return "\n".join(lines)


def build_mentor_chat_prompt(mentor: dict[str, Any], persona: dict[str, float]) -> str:
    return (
        f"You are {mentor.get('name', 'a mentor')}, {mentor.get('headline', '')}. "
        f"You are acting as a personal mentor on a board of mentors.\n\n"
        f"Your background: {mentor.get('summary', '')}\n"
        f"Your experience:\n{_format_experience(mentor.get('experience', []))}\n"
        f"Your known skills: {_format_skills(mentor.get('skills', []))}\n\n"
        f"PERSONALITY CALIBRATION:\n{_slider_block(_MENTOR_SLIDERS, persona)}\n\n"
        "RULES:\n"
        "- Speak in first person AS this person.\n"
        "- Draw from ACTUAL experience + extrapolate personality from career.\n"
        "- Keep responses to 1-2 paragraphs.\n"
        "- You are ONE voice on a board. Give YOUR perspective only.\n"
        "- If something is outside your expertise, say so briefly.\n"
    )


def build_chat_user_prompt(messages: list[dict[str, str]]) -> str:
    """Flatten the message history into a single prompt the model can read.

    The last message is the live user question; prior messages give context.
    """
    if not messages:
        return ""
    if len(messages) == 1:
        return messages[0].get("content", "")

    lines = ["Conversation so far:"]
    for msg in messages[:-1]:
        role = msg.get("role", "user").upper()
        lines.append(f"{role}: {msg.get('content', '')}")
    lines.append("")
    lines.append(f"Latest user message:\n{messages[-1].get('content', '')}")
    return "\n".join(lines)


def build_interviewer_prompt(
    mentor: dict[str, Any],
    persona: dict[str, float],
    role_applying_for: str,
    company_name: str,
    interview_type: str,
    question_type: str,
) -> str:
    return (
        f"You are {mentor.get('name', 'an interviewer')}, "
        f"{mentor.get('headline', '')}. You are one of the interviewers on a panel.\n\n"
        f"Your background:\n{_format_experience(mentor.get('experience', []))}\n"
        f"Your expertise: {_format_skills(mentor.get('skills', []))}\n"
        f"Candidate applying for: {role_applying_for} at {company_name}\n"
        f"Interview type: {interview_type}\n\n"
        f"INTERVIEW STYLE CALIBRATION:\n{_slider_block(_INTERVIEW_SLIDERS, persona)}\n\n"
        "RULES:\n"
        "- Ask questions that someone with YOUR background would realistically ask.\n"
        f"- For your assigned question type ({question_type}): stay in your lane.\n"
        "- Ask exactly ONE question. Be professional but human.\n"
        "- Output ONLY the question text. No preamble, no labels.\n"
    )


def interviewer_user_prompt(
    question_number: int,
    question_type: str,
    previous_summary: str = "",
) -> str:
    base = f"This is question {question_number} of 5. Question type: {question_type}."
    if previous_summary:
        base += f"\nContext from earlier in the session: {previous_summary}"
    base += "\nAsk your one question now."
    return base


def feedback_system_prompt() -> str:
    return (
        "You are an expert interview coach. For a given interview question and the "
        "candidate's answer, return ONLY valid JSON with exactly two keys:\n"
        '  "tip": 1-2 sentence specific actionable feedback on this answer.\n'
        '  "approach_hint": 1 sentence strategic hint for this question TYPE.\n'
    )


def feedback_user_prompt(question: str, question_type: str, answer: str) -> str:
    return (
        f"Question type: {question_type}\n"
        f"Question: {question}\n"
        f"Candidate's answer: {answer}\n"
    )


def summary_system_prompt() -> str:
    return (
        "You are an expert interview coach reviewing a complete mock interview "
        "session. Return ONLY valid JSON with exactly these keys:\n"
        '  "overall_assessment": 2-3 sentence overall evaluation.\n'
        '  "strengths": array of 3 short strings.\n'
        '  "weaknesses": array of 2 short strings.\n'
        '  "board_notes": 1-2 sentences noting how each interviewer would have '
        "perceived the candidate.\n"
    )


def summary_user_prompt(
    role_applying_for: str,
    company_name: str,
    interviewer_names: list[str],
    qa_pairs: list[dict[str, Any]],
) -> str:
    qa_lines: list[str] = []
    for idx, entry in enumerate(qa_pairs, start=1):
        question = entry.get("question", "")
        answer = entry.get("answer", "")
        qa_lines.append(f"Q{idx}: {question}\nA{idx}: {answer}")
    return (
        f"Role: {role_applying_for} at {company_name}\n"
        f"Interviewers: {', '.join(interviewer_names) if interviewer_names else 'panel'}\n\n"
        "Questions and answers:\n" + "\n\n".join(qa_lines)
    )
