"""GET /api/mentors and DELETE /api/mentors/{mentor_id}."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException

from models.schemas import Mentor, MentorDeleteResponse, MentorListResponse
from services import storage

router = APIRouter(prefix="/api/mentors", tags=["mentors"])


@router.get("", response_model=MentorListResponse)
def list_all() -> MentorListResponse:
    raw = storage.list_mentors()
    mentors: list[Mentor] = []
    for item in raw:
        try:
            mentors.append(Mentor.model_validate(item))
        except Exception:
            continue
    return MentorListResponse(mentors=mentors)


@router.delete("/{mentor_id}", response_model=MentorDeleteResponse)
def delete(mentor_id: str) -> MentorDeleteResponse:
    deleted = storage.delete_mentor(mentor_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Mentor not found")
    return MentorDeleteResponse(deleted=True)
