# Meantor Backend — Known Bugs & Sharp Edges

**Date:** Friday, 15 May 2026  
**Time:** 20:15 (UTC+8)  
**Scope:** `backend/` — post E2E smoke test on `fixtures/Profile.pdf`  
**Commit reference:** `6bf5d00` (main)  
**E2E status:** Pass — upload, list, chat, interview start all succeeded

---

## Summary

| Severity | Count | Blocks frontend? |
|----------|-------|------------------|
| Medium   | 4     | No (with handling) |
| Low      | 5     | No |
| Operational / by design | 4 | No |

**Verdict:** Safe to integrate frontend if callers handle `422` upload fallback, interview `question_number` discipline, and in-memory session limits.

---

## Medium — fix or handle in UI soon

### BUG-001 — PDF name often parses as `"Unknown"`

**Observed:** E2E upload of `backend/fixtures/Profile.pdf` returned HTTP 200 with `mentor.name === "Unknown"`.

**Cause:** `services/parser.py` assumes the first non-empty line in the preamble is the person's name. LinkedIn exports often lead with layout text, "LinkedIn", contact blocks, or URLs.

**Impact:** Dashboard cards, chat bubbles, and interview attribution show wrong names. Gemini still receives `raw_text` for prompts, so replies may sound correct while labels are wrong.

**Location:** `backend/services/parser.py` — `_guess_name_and_headline()`

**Workaround:** Frontend could display `headline` or first line of `personality_summary` when `name === "Unknown"`.

**Fix direction:** Improve heuristics (skip lines matching URL/email patterns); optionally ask Gemini to extract `name` during personality generation.

---

### BUG-002 — Upload HTTP 422 still persists a mentor

**Observed:** By design per sprint override — parse or AI failure returns `422` with `{ mentor_id, mentor, fallback: true, warning }` and saves JSON to `data/mentors/`.

**Impact:** Default `fetch` / axios error handlers treat `422` as failure and may not refresh the mentor list, while a mentor file exists on disk.

**Location:** `backend/routes/upload.py`

**Workaround (frontend):** Treat `422` + `fallback === true` as soft success; show warning toast; add mentor to grid.

**Fix direction (optional):** Return `200` with `warning` instead of `422`, or split into `201` success vs `422` with no save (spec conflict — document team choice).

---

### BUG-003 — Interview `/next` can attach feedback to the wrong question

**Observed:** Code path only; not hit in happy-path E2E.

**Cause:** In `POST /api/interview/next`, if no stored question matches `request.question_number`, the handler falls back to `asked_questions[-1]`:

```python
previous = next((q for q in asked_questions if q["number"] == question_number), None)
if previous is None:
    previous = asked_questions[-1]  # fallback
```

**Impact:** Off-by-one or stale `question_number` from the frontend sends the **new answer** to feedback for the **previous question's text**. Wrong tips/hints.

**Location:** `backend/routes/interview.py` — `next_question()`

**Workaround (frontend):** Always send `question_number` equal to the question the user **just answered** (same number shown on the card).

**Fix direction:** Return `400` when `question_number` is not found instead of silent fallback.

---

### BUG-004 — Duplicate final-question feedback (two endpoints)

**Observed:** API design overlap with SPEC.

**Cause:** Both endpoints can produce feedback for the 5th answer:
- `POST /api/interview/next` with `question_number: 5` → `feedback_on_previous` + `is_final: true`
- `POST /api/interview/feedback` → `feedback_on_final`

**Impact:** Frontend that calls **both** after the last answer shows duplicate feedback cards.

**Location:** `backend/routes/interview.py`

**Workaround (frontend):** Use **one** path only — recommended: `/next` with `question_number: 5`, then `/summary`. Skip `/feedback` unless implementing SPEC literally without `/next` for Q5.

---

## Low — quality / edge cases

### BUG-005 — Duplicate mentor IDs in `active_mentor_ids`

**Cause:** No deduplication in chat or interview validators.

**Impact:** Same mentor queried twice; duplicate responses in chat; redundant Gemini cost.

**Location:** `backend/routes/chat.py`, `backend/routes/interview.py`

---

### BUG-006 — Chat history is flattened text, not structured turns

**Cause:** `prompts.build_chat_user_prompt()` concatenates messages into one string per mentor; no Gemini multi-turn `contents` array.

**Impact:** Long threads may feel inconsistent; no true per-mentor memory beyond the flattened blob.

**Location:** `backend/services/prompts.py`, `backend/routes/chat.py`

**Note:** Acceptable for 1-hour sprint per spec.

---

### BUG-007 — `services/gemini.py` requires env at import time

**Cause:** Module reads `GEMINI_API_KEY` and constructs `genai.Client` on import.

**Impact:** Direct `import services.gemini` in scripts/tests without loading `backend/.env` raises `RuntimeError`. `main.py` loads env first; running via uvicorn is fine.

**Location:** `backend/services/gemini.py`

---

### BUG-008 — Experience / skills parsing is brittle

**Cause:** Heuristic block splitting in `_parse_experience_blocks()` and `_parse_skills()`; varies by LinkedIn PDF layout.

**Impact:** Empty or malformed `experience` / `skills` arrays; weaker mentor prompts (mitigated by `raw_text`).

**Location:** `backend/services/parser.py`

---

### BUG-009 — No PDF file size limit

**Cause:** `upload_pdf` reads entire file into memory with no cap.

**Impact:** Very large PDFs could cause slow uploads or high memory use.

**Location:** `backend/routes/upload.py`

---

## Operational / by design (not regressions)

### LIMIT-001 — Interview sessions are in-memory only

**Behavior:** `_SESSIONS` dict in `routes/interview.py` is lost on process restart or `--reload`.

**Impact:** `404 Interview session not found` during dev if server restarts mid-interview.

---

### LIMIT-002 — No authentication

**Behavior:** All endpoints are public on the bound host.

---

### LIMIT-003 — Sequential Gemini calls (latency)

**Behavior:** `/api/chat` calls mentors one after another (max 3).

**Impact:** ~3× single-call latency for a full board.

---

### LIMIT-004 — CORS limited to Vite dev origins

**Behavior:** `http://localhost:5173` and `http://127.0.0.1:5173` only.

**Impact:** Other ports or deployed preview URLs need `main.py` CORS update.

---

## E2E reference (15 May 2026)

```
1. health          OK
2. upload          200, fallback=false, name=Unknown
3. list mentors    OK
4. chat            response_len=650
5. interview start session + q1_len=287
E2E_OK
```

Script: `backend/scripts/e2e_test.py` (requires server on `:8000`)

---

## Suggested fix priority

1. **BUG-003** — Fail loud on bad `question_number` (prevents silent wrong feedback)
2. **BUG-001** — Parser / Gemini name extraction (UX)
3. **BUG-002** — Document or align upload status code with frontend `api.js`
4. **BUG-004** — Document single end-of-interview flow in frontend rules
5. **BUG-005** — Dedupe `active_mentor_ids` (one-liner)

---

*Last updated: 2026-05-15 20:15 UTC+8*
