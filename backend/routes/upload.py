"""POST /api/upload — Parse LinkedIn PDF, generate Gemini personality, save mentor."""
from __future__ import annotations

import logging
import re
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile

from models.schemas import Mentor, UploadResponse
from services import gemini, parser, prompts, storage

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["upload"])


_ALLOWED_TIERS = {"big_tech", "mid_market", "startup", "unknown"}


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


_NAME_RE = re.compile(
    r"^[A-Z][a-zA-Z'\-\.]+(?:\s+[A-Z][a-zA-Z'\-\.]+){1,3}$"
)


def _coerce_personality(ai_payload: dict[str, Any]) -> dict[str, Any]:
    summary = str(ai_payload.get("personality_summary", "")).strip()
    tier = str(ai_payload.get("company_tier", "unknown")).lower().strip()
    if tier not in _ALLOWED_TIERS:
        tier = "unknown"

    chips_raw = ai_payload.get("starter_chips") or []
    chips: list[str] = []
    if isinstance(chips_raw, list):
        chips = [str(c).strip() for c in chips_raw if str(c).strip()]
    chips = chips[:2]
    while len(chips) < 2:
        chips.append(
            "What's the best career advice you've ever received?"
            if len(chips) == 0
            else "How do you approach making a tough decision?"
        )

    # Optional name/headline fields (only present when extract_name=True was used)
    ai_name = str(ai_payload.get("name") or "").strip()
    ai_headline = str(ai_payload.get("headline") or "").strip()

    return {
        "personality_summary": summary
        or "Experienced professional with a pragmatic, direct communication style.",
        "inferred_company_tier": tier,
        "starter_chips": chips,
        "ai_name": ai_name,
        "ai_headline": ai_headline,
    }


def _build_mentor_from_profile(profile: dict[str, Any]) -> Mentor:
    name_unknown = not profile.get("name") or profile.get("name") == "Unknown"
    ai_payload = gemini.generate_json(
        system=prompts.personality_system_prompt(extract_name=name_unknown),
        user=prompts.personality_user_prompt(profile),
        temperature=0.4,
    )
    enriched = _coerce_personality(ai_payload)

    # Backfill name/headline from Gemini when the heuristic failed
    resolved_name = profile.get("name") or "Unknown"
    resolved_headline = profile.get("headline", "")
    if resolved_name == "Unknown":
        ai_name = enriched.get("ai_name", "")
        if ai_name and _NAME_RE.match(ai_name):
            resolved_name = ai_name
            logger.info("Name resolved by Gemini: %r", resolved_name)
        if not resolved_headline and enriched.get("ai_headline"):
            resolved_headline = enriched["ai_headline"]

    return Mentor(
        id=str(uuid4()),
        source="pdf",
        name=resolved_name,
        headline=resolved_headline or profile.get("headline", ""),
        summary=profile.get("summary", ""),
        experience=profile.get("experience", []),
        education=profile.get("education", []),
        skills=profile.get("skills", []),
        personality_summary=enriched["personality_summary"],
        inferred_company_tier=enriched["inferred_company_tier"],
        starter_chips=enriched["starter_chips"],
        raw_text=profile.get("raw_text", ""),
        created_at=_utc_now_iso(),
    )


def _mock_mentor(reason: str) -> Mentor:
    return Mentor(
        id=str(uuid4()),
        source="pdf",
        name="Anonymous Mentor",
        headline="Experienced Professional",
        summary=(
            "Fallback mentor created because the uploaded PDF could not be parsed. "
            f"Reason: {reason}"
        ),
        experience=[],
        education=[],
        skills=["Leadership", "Strategy", "Communication"],
        personality_summary=(
            "Warm but pragmatic mentor who values clear thinking, structured "
            "problem-solving, and direct feedback."
        ),
        inferred_company_tier="unknown",
        starter_chips=[
            "How should I think about my next career move?",
            "What's the best career advice you've ever received?",
        ],
        raw_text="",
        created_at=_utc_now_iso(),
    )


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)) -> Any:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload must be a .pdf file")

    pdf_bytes = await file.read()
    if not pdf_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    try:
        profile = parser.parse_linkedin_pdf(pdf_bytes)
    except ValueError as exc:
        logger.warning("PDF parse failed (%s); returning mock mentor fallback", exc)
        mentor = _mock_mentor(str(exc))
        storage.save_mentor(mentor.model_dump())
        return UploadResponse(
            mentor_id=mentor.id,
            mentor=mentor,
            fallback=True,
            warning="Could not parse LinkedIn data from this PDF — using mock personality",
        )

    try:
        mentor = _build_mentor_from_profile(profile)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Personality generation failed: %s", exc)
        mentor = _mock_mentor(f"AI personality generation failed: {exc}")
        storage.save_mentor(mentor.model_dump())
        return UploadResponse(
            mentor_id=mentor.id,
            mentor=mentor,
            fallback=True,
            warning="PDF parsed but personality generation failed — using mock personality",
        )

    storage.save_mentor(mentor.model_dump())
    return UploadResponse(mentor_id=mentor.id, mentor=mentor)
