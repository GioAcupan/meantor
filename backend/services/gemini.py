"""Thin wrapper around the new google-genai SDK.

The old google-generativeai package is deprecated (EOL Nov 30, 2025); this module
uses the unified google-genai client and gemini-2.5-flash by default.
"""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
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

# Minimum seconds between successive Gemini call starts. Free tier for
# gemini-2.5-flash-lite is 10 RPM (strict spacing = 6s). 1.5s combined with
# normal call latency (1–3s) keeps single-user bursts under the limit.
# Override via GEMINI_MIN_INTERVAL_S in .env for harder guarantees.
_MIN_INTERVAL_S = float(os.environ.get("GEMINI_MIN_INTERVAL_S", "1.5"))
_call_lock = threading.Lock()
_last_call_start = 0.0

_JSON_FENCE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL)


def _throttle() -> None:
    """Block until at least _MIN_INTERVAL_S has passed since the last call start."""
    global _last_call_start
    with _call_lock:
        wait = (_last_call_start + _MIN_INTERVAL_S) - time.monotonic()
        if wait > 0:
            logger.debug("Gemini throttle: sleeping %.2fs", wait)
            time.sleep(wait)
        _last_call_start = time.monotonic()


def _call(system: str, user: str, temperature: float, json_mode: bool) -> str:
    config_kwargs: dict[str, Any] = {
        "system_instruction": system,
        "temperature": temperature,
    }
    if json_mode:
        config_kwargs["response_mime_type"] = "application/json"

    _throttle()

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
