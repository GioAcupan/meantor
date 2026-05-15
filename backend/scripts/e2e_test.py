"""Quick E2E smoke test against a running server on :8000."""
from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8000"
PDF = Path(__file__).resolve().parent.parent / "fixtures" / "Profile.pdf"


def post_json(path: str, payload: dict, timeout: int = 120) -> tuple[int, dict]:
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=body,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode())


def upload_pdf() -> tuple[int, dict]:
    if not PDF.exists():
        raise FileNotFoundError(f"Fixture not found: {PDF}")

    boundary = "----MeantorE2E"
    file_bytes = PDF.read_bytes()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="Profile.pdf"\r\n'
        f"Content-Type: application/pdf\r\n\r\n"
    ).encode() + file_bytes + f"\r\n--{boundary}--\r\n".encode()

    req = urllib.request.Request(
        f"{BASE}/api/upload",
        data=body,
        method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    with urllib.request.urlopen(req, timeout=180) as resp:
        return resp.status, json.loads(resp.read().decode())


def main() -> int:
    print("1. health")
    with urllib.request.urlopen(f"{BASE}/api/health", timeout=5) as r:
        assert json.loads(r.read().decode())["status"] == "ok"

    print("2. upload", PDF.name)
    status, data = upload_pdf()
    mentor_name = data.get("mentor", {}).get("name")
    print(f"   status={status} fallback={data.get('fallback')} name={mentor_name}")
    if status not in (200, 201):
        print(f"FAIL: upload returned {status} (expected 200)")
        return 1
    mentor_id = data["mentor_id"]
    if not mentor_id:
        print("FAIL: no mentor_id")
        return 1
    if mentor_name == "Unknown":
        print("FAIL: name=Unknown — BUG-001 regression")
        return 1

    print("3. list mentors")
    with urllib.request.urlopen(f"{BASE}/api/mentors", timeout=10) as r:
        mentors = json.loads(r.read().decode())["mentors"]
    if not any(m["id"] == mentor_id for m in mentors):
        print("FAIL: mentor not in list")
        return 1

    print("4. chat")
    _, chat = post_json(
        "/api/chat",
        {
            "active_mentor_ids": [mentor_id],
            "messages": [
                {"role": "user", "content": "What is one piece of career advice you would give?"}
            ],
            "persona": {
                "warmth": 0.6,
                "directness": 0.5,
                "challenge_level": 0.5,
                "formality": 0.4,
                "detail_depth": 0.6,
            },
        },
    )
    content = chat["responses"][0]["content"]
    print(f"   response_len={len(content)}")
    if len(content) < 20:
        print("FAIL: chat response too short")
        return 1

    print("5. interview start")
    _, iv = post_json(
        "/api/interview/start",
        {
            "active_mentor_ids": [mentor_id],
            "role_applying_for": "Software Engineer",
            "company_name": "TestCo",
            "interview_type": "mix",
            "interview_persona": {
                "difficulty": 0.5,
                "followup_depth": 0.5,
                "friendliness": 0.5,
                "specificity": 0.5,
                "pressure": 0.5,
            },
        },
    )
    q1 = iv.get("first_question", {}).get("text", "")
    print(f"   session={iv.get('session_id')} q1_len={len(q1)}")
    if len(q1) < 10:
        print("FAIL: interview question too short")
        return 1

    print("E2E_OK")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.HTTPError as exc:
        print(f"HTTP {exc.code}: {exc.read().decode()[:500]}")
        raise SystemExit(1) from exc
    except Exception as exc:
        print(f"FAIL: {exc}")
        raise SystemExit(1) from exc
