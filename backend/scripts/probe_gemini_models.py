"""Try several Gemini models with the current key to see which (if any) work.

If ALL return 429 with limit:0, the lockout is account/project-wide and a new
key from the same Google account won't help — you need a different account or
billing enabled.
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

api_key = os.environ["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

MODELS = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-1.5-flash",
    "gemini-1.5-flash-8b",
]

print(f"[probe-models] key prefix = {api_key[:8]}...  len={len(api_key)}")
print()

for m in MODELS:
    try:
        resp = client.models.generate_content(
            model=m,
            contents="hi",
            config=types.GenerateContentConfig(temperature=0.0),
        )
        text = (resp.text or "").strip()
        print(f"  {m:30s} -> OK  text={text[:60]!r}")
    except genai_errors.APIError as exc:
        code = getattr(exc, "code", None)
        status = getattr(exc, "status", None)
        msg = (getattr(exc, "message", None) or str(exc)).splitlines()[0][:120]
        print(f"  {m:30s} -> {code} {status}  {msg}")
    except Exception as exc:
        print(f"  {m:30s} -> UNEXPECTED {type(exc).__name__}: {exc}")
