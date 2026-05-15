"""Quick rate-limit probe.

Fires a small burst of /api/chat requests against the local backend and
classifies each response as OK (200), RATE_LIMITED (429), GEMINI_503 (503,
which is how services/gemini.py currently masks Gemini APIError), or OTHER.

Usage:
    python backend/scripts/rate_limit_probe.py
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import urllib.request
import urllib.error

BASE_URL = "http://127.0.0.1:8000"
MENTORS_DIR = Path(__file__).resolve().parent.parent / "data" / "mentors"
BURST_CALLS = int(os.environ.get("PROBE_BURST_CALLS", "12"))
REQUEST_TIMEOUT_S = 60


def _pick_mentor_id() -> str:
    files = sorted(MENTORS_DIR.glob("*.json"))
    if not files:
        print("[FAIL] No mentor JSON in", MENTORS_DIR, file=sys.stderr)
        sys.exit(2)
    return files[0].stem


def _post(url: str, payload: dict[str, Any]) -> tuple[int, str]:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        return exc.code, body
    except urllib.error.URLError as exc:
        return 0, f"URLError: {exc}"


def main() -> int:
    mentor_id = _pick_mentor_id()
    print(f"[probe] Using mentor_id={mentor_id}")
    print(f"[probe] Firing {BURST_CALLS} sequential /api/chat calls...")

    counts = {"ok": 0, "rate_limited_429": 0, "gemini_503": 0, "other": 0}
    timings: list[float] = []
    first_error_body: str | None = None
    first_error_code: int | None = None

    payload = {
        "active_mentor_ids": [mentor_id],
        "messages": [
            {"role": "user", "content": "One short sentence: say hi."},
        ],
    }

    t_start = time.perf_counter()
    for i in range(1, BURST_CALLS + 1):
        t0 = time.perf_counter()
        status, body = _post(f"{BASE_URL}/api/chat", payload)
        dt = time.perf_counter() - t0
        timings.append(dt)
        if status == 200:
            counts["ok"] += 1
            label = "OK"
        elif status == 429:
            counts["rate_limited_429"] += 1
            label = "429 RATE_LIMITED"
            if first_error_body is None:
                first_error_body, first_error_code = body, status
        elif status == 503:
            counts["gemini_503"] += 1
            label = "503 (masked Gemini APIError)"
            if first_error_body is None:
                first_error_body, first_error_code = body, status
        else:
            counts["other"] += 1
            label = f"OTHER status={status}"
            if first_error_body is None:
                first_error_body, first_error_code = body, status
        print(f"  call {i:2d}: {label}  ({dt*1000:.0f} ms)")

    elapsed = time.perf_counter() - t_start
    print()
    print(f"[probe] Elapsed: {elapsed:.1f}s")
    print(f"[probe] Counts: {counts}")
    if timings:
        print(
            f"[probe] Per-call ms  min={min(timings)*1000:.0f}"
            f"  max={max(timings)*1000:.0f}"
            f"  avg={(sum(timings)/len(timings))*1000:.0f}"
        )
    if first_error_body is not None:
        print(f"[probe] First non-200 body (status={first_error_code}):")
        print(first_error_body[:1000])

    if counts["ok"] == BURST_CALLS:
        print("[probe] RESULT: PASS — no rate limit hit in this burst.")
        return 0
    if counts["rate_limited_429"] or counts["gemini_503"]:
        print(
            "[probe] RESULT: HIT — still seeing Gemini errors (429 surfaced or 503 masked)."
        )
        return 1
    print("[probe] RESULT: UNEXPECTED — see counts above.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
