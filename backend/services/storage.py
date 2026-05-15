"""Local JSON mentor store under backend/data/mentors/."""
from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_MENTORS_DIR = Path(__file__).resolve().parent.parent / "data" / "mentors"


def _ensure_dir() -> None:
    _MENTORS_DIR.mkdir(parents=True, exist_ok=True)


def save_mentor(mentor: dict[str, Any]) -> None:
    _ensure_dir()
    mentor_id = mentor.get("id")
    if not mentor_id:
        raise ValueError("mentor dict requires an 'id' field")
    path = _MENTORS_DIR / f"{mentor_id}.json"
    path.write_text(json.dumps(mentor, indent=2, ensure_ascii=False), encoding="utf-8")


def load_mentor(mentor_id: str) -> dict[str, Any] | None:
    path = _MENTORS_DIR / f"{mentor_id}.json"
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        logger.warning("Mentor file %s is malformed; ignoring", path.name)
        return None


def list_mentors() -> list[dict[str, Any]]:
    _ensure_dir()
    out: list[dict[str, Any]] = []
    for path in sorted(_MENTORS_DIR.glob("*.json")):
        try:
            out.append(json.loads(path.read_text(encoding="utf-8")))
        except json.JSONDecodeError:
            logger.warning("Skipping malformed mentor file %s", path.name)
    return out


def delete_mentor(mentor_id: str) -> bool:
    path = _MENTORS_DIR / f"{mentor_id}.json"
    if not path.exists():
        return False
    path.unlink()
    return True
