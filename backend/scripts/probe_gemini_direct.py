"""Direct Gemini probe — no FastAPI, no uvicorn.

Prints the actual model name in use, then attempts a single tiny call and
prints the FULL APIError (status, code, message) on failure.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
if ENV_PATH.exists():
    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, v = s.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"\''))

from google import genai
from google.genai import errors as genai_errors
from google.genai import types

api_key = os.environ.get("GEMINI_API_KEY")
model = os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
print(f"[probe-direct] GEMINI_MODEL = {model}")
print(f"[probe-direct] GEMINI_API_KEY = {api_key[:8] if api_key else None}... (len={len(api_key or '')})")

if not api_key:
    sys.exit("[probe-direct] no API key")

client = genai.Client(api_key=api_key)

try:
    resp = client.models.generate_content(
        model=model,
        contents="say hi in one word",
        config=types.GenerateContentConfig(temperature=0.5),
    )
    print(f"[probe-direct] OK: {(resp.text or '').strip()[:120]!r}")
except genai_errors.APIError as exc:
    print(f"[probe-direct] APIError type    = {type(exc).__name__}")
    print(f"[probe-direct] APIError code    = {getattr(exc, 'code', None)}")
    print(f"[probe-direct] APIError status  = {getattr(exc, 'status', None)}")
    print(f"[probe-direct] APIError message = {getattr(exc, 'message', None)}")
    print(f"[probe-direct] APIError str     = {exc}")
    sys.exit(1)
except Exception as exc:
    print(f"[probe-direct] UNEXPECTED {type(exc).__name__}: {exc}")
    sys.exit(2)
