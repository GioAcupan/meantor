"""POST /api/chat — sequential multi-mentor non-streaming response."""
from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException

from models.schemas import ChatRequest, ChatResponse, ChatResponseItem
from services import gemini, prompts, storage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])

_MAX_MENTORS = 3


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    # Deduplicate while preserving order
    request.active_mentor_ids = list(dict.fromkeys(request.active_mentor_ids))

    if not request.active_mentor_ids:
        raise HTTPException(status_code=400, detail="At least one active mentor is required")
    if len(request.active_mentor_ids) > _MAX_MENTORS:
        raise HTTPException(
            status_code=400,
            detail=f"At most {_MAX_MENTORS} active mentors are allowed per chat request",
        )
    if not request.messages:
        raise HTTPException(status_code=400, detail="messages cannot be empty")

    persona_dict = request.persona.model_dump()
    history = [m.model_dump() for m in request.messages]
    user_prompt = prompts.build_chat_user_prompt(history)

    responses: list[ChatResponseItem] = []
    for mentor_id in request.active_mentor_ids:
        mentor = storage.load_mentor(mentor_id)
        if not mentor:
            raise HTTPException(status_code=404, detail=f"Mentor {mentor_id} not found")

        system_prompt = prompts.build_mentor_chat_prompt(mentor, persona_dict)
        try:
            content = gemini.generate_single(
                system=system_prompt,
                user=user_prompt,
                temperature=0.7,
            )
        except HTTPException:
            raise
        except Exception as exc:
            logger.exception("Mentor chat call failed for %s: %s", mentor_id, exc)
            content = "I'm unable to respond right now. Please try again in a moment."

        responses.append(
            ChatResponseItem(
                mentor_id=mentor_id,
                mentor_name=mentor.get("name", "Mentor"),
                content=content.strip() or "(no response)",
            )
        )

    return ChatResponse(responses=responses)
