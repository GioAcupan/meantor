"""Thin wrapper around the new google-genai SDK.

The old google-generativeai package is deprecated (EOL Nov 30, 2025); this module
uses the unified google-genai client and gemini-2.5-flash by default.
"""
from __future__ import annotations

import json
import logging
import os
import re
from typing import Any

from fastapi import HTTPException
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

logger = logging.getLogger(__name__)

_API_KEY = os.environ.get("GEMINI_API_KEY")
if not _API_KEY:
    raise RuntimeError("GEMINI_API_KEY env var is required")

_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
_client = genai.Client(api_key=_API_KEY)

_JSON_FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def _call(system: str, user: str, temperature: float, json_mode: bool) -> str:
    config_kwargs: dict[str, Any] = {
        "system_instruction": system,
        "temperature": temperature,
    }
    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    try:
        response = _client.models.generate_content(
            model=_MODEL,
            contents=user,
            config=types.GenerateContentConfig(**config_kwargs),
        )
    except genai_errors.APIError as exc:
        logger.exception("Gemini APIError: %s", exc)
        raise HTTPException(status_code=503, detail="Gemini API unavailable") from exc
    except Exception as exc:
        logger.exception("Gemini unexpected error: %s", exc)
        raise HTTPException(status_code=503, detail="Gemini request failed") from exc

    return (response.text or "").strip()


def generate_single(system: str, user: str, temperature: float = 0.7) -> str:
    """Generate a single text response. Non-streaming."""
    return _call(system, user, temperature, json_mode=False)


def generate_json(system: str, user: str, temperature: float = 0.4) -> dict[str, Any]:
    """Generate a JSON response using Gemini's native JSON mode.

    Falls back to an empty dict on parse failure so callers can apply defaults
    rather than crashing the request.
    """
    text = _call(system, user, temperature, json_mode=True)
    if not text:
        return {}

    parsed = _try_parse_json(text)
    if parsed is not None:
        return parsed

    fence = _JSON_FENCE.search(text)
    if fence:
        parsed = _try_parse_json(fence.group(1))
        if parsed is not None:
            return parsed

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end > start:
        parsed = _try_parse_json(text[start : end + 1])
        if parsed is not None:
            return parsed

    logger.warning("Gemini returned non-JSON content despite JSON mode")
    return {}


def _try_parse_json(text: str) -> dict[str, Any] | None:
    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        return None
    return result if isinstance(result, dict) else None
