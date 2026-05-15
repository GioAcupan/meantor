# MENTOR — Technical Specification (v4 — 1-HOUR SPRINT)

## Thesis

Upload LinkedIn PDFs of real people OR create custom personas → Build a mentor board of up to 3 active mentors → Two modes via tabs in a unified thread:

1. **Mentor Chat** — Up to 3 active mentors respond individually to your question + a board synthesis. 5 mentor-personality sliders adjustable live. Suggested starter chips (2 profile-specific + 2 universal).
2. **INTERN-View** — Mock interview (**5 questions**, not 7) where active mentors each contribute questions in their style. 5 interview-specific sliders adjustable mid-session. Inline feedback per answer + overall strengths/weaknesses summary at end.

Both modes share a single unified conversation history (responses labeled by mode and mentor).

---

## What Changed from v3 (3-hour → 1-hour)

| Cut / Change | Rationale |
|---|---|
| Interview reduced from 7 → **5 questions** | Faster demo loop, less endpoint complexity |
| **No custom persona path** (text-only creation removed) | PDF upload only — eliminates `/api/persona`, synthetic profile generation, and the second modal tab |
| **No SSE streaming** — all responses are regular JSON | Streaming adds ~20 min of frontend/backend wiring; non-streaming is fine for demo |
| **No board synthesis** in chat | Each mentor responds; skip the synthesis Gemini call. Saves a full prompt + streaming layer |
| **No smart interview defaults** | Always default to "mix". Remove `interview_logic.py` entirely |
| **No question distribution logic** | Round-robin questions across active mentors. No expertise matching |
| **No collapsible sidebar** | Sliders render in a fixed sidebar, no collapse toggle |
| **No session history persistence** | In-memory only; no `/data/history/` writes |
| **No GitNexus** | Not worth setup time in a 1-hour sprint |
| Starter chips reduced to **2** (1 profile-specific + 1 universal) | Faster generation, less UI space |
| **No drag-and-drop upload** | Standard file input with styled button. Skip the DnD zone |

---

## Stack

| Layer | Choice | Why |
|---|---|---|
| Frontend | React (Vite) + Tailwind + shadcn/ui | Fast scaffolding, good DX |
| Backend | Python FastAPI | Fastest PDF parsing + AI glue |
| AI | Google Gemini API (gemini-2.0-flash) | User requirement |
| PDF Parse | PyMuPDF (fitz) | Best free PDF text extraction |
| Storage | Local JSON files (`/data/mentors/`) | No DB setup time |
| Deploy | Local dev only (hackathon) | — |

---

## File Architecture (Simplified)

```
mentor/
├── backend/
│   ├── main.py                      # FastAPI app, CORS, route registration
│   ├── routes/
│   │   ├── upload.py                # POST /api/upload — PDF parse + mentor creation
│   │   ├── mentors.py               # GET /api/mentors, DELETE /api/mentors/:id
│   │   ├── chat.py                  # POST /api/chat — multi-mentor response (no streaming)
│   │   └── interview.py             # POST /api/interview/start, /next, /feedback, /summary
│   ├── services/
│   │   ├── parser.py                # LinkedIn PDF → structured profile JSON
│   │   ├── gemini.py                # Gemini API client wrapper
│   │   └── prompts.py               # All system prompts
│   ├── models/
│   │   └── schemas.py               # Pydantic models
│   ├── data/
│   │   └── mentors/                 # UUID.json per mentor
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx        # Mentor board dashboard + upload
│   │   │   └── Session.jsx          # Unified thread: Mentor Chat | INTERN-View tabs
│   │   ├── components/
│   │   │   ├── MentorCard.jsx       # Mentor card with toggle, name, headline
│   │   │   ├── PersonaSliders.jsx   # Dual-mode: swaps sliders per active tab
│   │   │   ├── StarterChips.jsx     # 2 clickable suggested questions
│   │   │   ├── ChatBubble.jsx       # Labeled by mentor name + mode
│   │   │   ├── MentorChat.jsx       # Chat tab content
│   │   │   ├── InternView.jsx       # Interview tab content
│   │   │   ├── QuestionCard.jsx
│   │   │   ├── FeedbackCard.jsx     # Inline tip + approach hint
│   │   │   └── SessionSummary.jsx   # End-of-interview strengths/weaknesses
│   │   ├── lib/
│   │   │   └── api.js
│   │   └── index.css
│   ├── index.html
│   ├── vite.config.js
│   ├── tailwind.config.js
│   └── package.json
└── README.md
```

**Removed vs v3:** `persona.py`, `board.py`, `interview_logic.py`, `starters.py`, `AddMentorModal.jsx`, `FileUpload.jsx`, `BoardSynthesis.jsx`, `InterviewSetup.jsx` (merged into InternView), `InterviewToggle.jsx` (merged into InternView), `/data/history/`, `.cursor/rules/`.

---

## Data Schemas

### Mentor JSON (`/data/mentors/{uuid}.json`)

```json
{
  "id": "uuid-v4",
  "source": "pdf",
  "name": "John Doe",
  "headline": "Senior Engineer at Google",
  "summary": "10+ years building distributed systems...",
  "experience": [...],
  "education": [...],
  "skills": ["Python", "Distributed Systems", "Leadership"],
  "personality_summary": "Direct communicator who values data-driven decisions...",
  "inferred_company_tier": "big_tech" | "mid_market" | "startup" | "unknown",
  "starter_chips": [
    "What was the hardest technical decision you made at Google?",
    "What's the best career advice you've ever received?"
  ],
  "raw_text": "Full extracted text for fallback context",
  "created_at": "ISO-8601"
}
```

### Mentor Persona Sliders (Mentor Chat mode)

```json
{
  "warmth": 0.5,
  "directness": 0.5,
  "challenge_level": 0.5,
  "formality": 0.5,
  "detail_depth": 0.5
}
```

| Slider | Low (0) | High (1) |
|---|---|---|
| Warmth | Cold | Warm |
| Directness | Diplomatic | Blunt |
| Challenge Level | Encouraging | Tough Love |
| Formality | Casual | Formal |
| Detail Depth | Concise | Thorough |

### Interview Persona Sliders (INTERN-View mode)

```json
{
  "difficulty": 0.5,
  "followup_depth": 0.5,
  "friendliness": 0.5,
  "specificity": 0.5,
  "pressure": 0.5
}
```

| Slider | Low (0) | High (1) |
|---|---|---|
| Difficulty | Easy | Hard |
| Follow-up Depth | Surface | Deep Drill-Down |
| Friendliness | Cold/Corporate | Warm/Conversational |
| Specificity | General | Domain-Specific |
| Pressure | Relaxed | High-Pressure Stress |

### Unified History Entry (in-memory only)

```json
{
  "id": "uuid",
  "timestamp": "ISO-8601",
  "mode": "mentor" | "interview",
  "role": "user" | "mentor",
  "mentor_id": "uuid or null",
  "mentor_name": "John Doe",
  "content": "Response text...",
  "metadata": {
    "question_number": 3,
    "question_type": "technical",
    "feedback": { "tip": "...", "approach_hint": "..." }
  }
}
```

---

## API Contracts

### 1. Upload PDF Mentor

```
POST /api/upload
Content-Type: multipart/form-data
Body: file (PDF)

Response 200:
{
  "mentor_id": "uuid",
  "mentor": { ...Full Mentor JSON... }
}

Response 422:
{ "error": "Could not parse LinkedIn data from this PDF" }
```

### 2. List All Mentors

```
GET /api/mentors

Response 200:
{ "mentors": [ { ...Mentor JSON... }, ... ] }
```

### 3. Delete a Mentor

```
DELETE /api/mentors/{mentor_id}

Response 200:
{ "deleted": true }
```

### 4. Mentor Chat — Board Response (NO STREAMING)

```
POST /api/chat
Content-Type: application/json

Body:
{
  "active_mentor_ids": ["uuid1", "uuid2"],
  "messages": [
    { "role": "user", "content": "How do I transition into leadership?" }
  ],
  "persona": {
    "warmth": 0.6,
    "directness": 0.7,
    "challenge_level": 0.5,
    "formality": 0.4,
    "detail_depth": 0.6
  }
}

Response 200:
{
  "responses": [
    {
      "mentor_id": "uuid1",
      "mentor_name": "John Doe",
      "content": "When I was at Google, I realized..."
    },
    {
      "mentor_id": "uuid2",
      "mentor_name": "Jane Smith",
      "content": "From my experience in HR..."
    }
  ]
}
```

Backend: call Gemini sequentially for each active mentor (max 3). No synthesis call.

### 5. Start Interview Session

```
POST /api/interview/start
Content-Type: application/json

Body:
{
  "active_mentor_ids": ["uuid1", "uuid2"],
  "role_applying_for": "Backend Engineer",
  "company_name": "Stripe",
  "interview_type": "mix" | "technical" | "behavioral",
  "interview_persona": { ...slider values... }
}

Response 200:
{
  "session_id": "uuid",
  "interview_type_used": "mix",
  "first_question": {
    "number": 1,
    "text": "Tell me about a time...",
    "type": "behavioral",
    "asked_by": { "mentor_id": "uuid2", "name": "Jane Smith" }
  }
}
```

Questions assigned round-robin across active mentors.

### 6. Next Interview Question + Feedback

```
POST /api/interview/next
Content-Type: application/json

Body:
{
  "session_id": "uuid",
  "active_mentor_ids": ["uuid1", "uuid2"],
  "previous_answer": "user's answer text",
  "question_number": 2,
  "interview_type": "mix",
  "interview_persona": { ...slider values... }
}

Response 200:
{
  "feedback_on_previous": {
    "tip": "...",
    "approach_hint": "..."
  },
  "next_question": {
    "number": 2,
    "text": "Given your experience...",
    "type": "technical",
    "asked_by": { "mentor_id": "uuid1", "name": "John Doe" }
  },
  "is_final": false
}
```

`is_final: true` when `question_number == 5`.

### 7. Final Interview Feedback

```
POST /api/interview/feedback
Content-Type: application/json

Body:
{
  "session_id": "uuid",
  "active_mentor_ids": ["uuid1", "uuid2"],
  "final_answer": "user's last answer text"
}

Response 200:
{
  "feedback_on_final": { "tip": "...", "approach_hint": "..." }
}
```

### 8. Interview Session Summary

```
POST /api/interview/summary
Content-Type: application/json

Body:
{
  "session_id": "uuid",
  "active_mentor_ids": ["uuid1", "uuid2"],
  "all_questions_and_answers": [...],
  "role_applying_for": "Backend Engineer",
  "company_name": "Stripe"
}

Response 200:
{
  "summary": {
    "overall_assessment": "...",
    "strengths": ["...", "..."],
    "weaknesses": ["...", "..."],
    "board_notes": "..."
  }
}
```

---

## System Prompts

### Mentor Chat Prompt (per mentor)

```
You are {name}, {headline}. You are acting as a personal mentor on a board of mentors.

Your background: {summary}
Your experience: {experience_formatted}
Your known skills: {skills}

PERSONALITY CALIBRATION:
- Warmth: {warmth}/1.0
- Directness: {directness}/1.0
- Challenge Level: {challenge_level}/1.0
- Formality: {formality}/1.0
- Detail Depth: {detail_depth}/1.0

RULES:
- Speak in first person AS this person.
- Draw from ACTUAL experience + extrapolate personality from career.
- Keep responses to 1-2 paragraphs.
- You are ONE voice on a board. Give YOUR perspective only.
- If something is outside your expertise, say so briefly.
```

### Interviewer Prompt (per mentor)

```
You are {name}, {headline}. You are one of the interviewers on a panel.

Your background: {experience_formatted}
Your expertise: {skills}
Candidate applying for: {role_applying_for} at {company_name}
Interview type: {interview_type}

INTERVIEW STYLE CALIBRATION:
- Difficulty: {difficulty}/1.0
- Follow-up Depth: {followup_depth}/1.0
- Friendliness: {friendliness}/1.0
- Specificity: {specificity}/1.0
- Pressure: {pressure}/1.0

RULES:
- Ask questions that someone with YOUR background would realistically ask.
- For your assigned question type ({type}): stay in your lane.
- Ask exactly ONE question. Be professional but human.
```

### Feedback Prompt

```
You are an expert interview coach. Provide:
1. "tip": Specific actionable feedback (1-2 sentences)
2. "approach_hint": Strategic hint for this question TYPE (1 sentence)

Return ONLY valid JSON: {"tip": "...", "approach_hint": "..."}
```

### Session Summary Prompt

```
You are an expert interview coach reviewing a complete mock interview session.

Role: {role_applying_for} at {company_name}
Interviewers: {interviewer_names}

Questions and answers:
{formatted Q&A list}

Provide a JSON response:
{
  "overall_assessment": "2-3 sentence overall evaluation",
  "strengths": ["strength 1", "strength 2", "strength 3"],
  "weaknesses": ["weakness 1", "weakness 2"],
  "board_notes": "1-2 sentences noting how each interviewer would have perceived the candidate"
}

Return ONLY valid JSON.
```

### Personality Summary + Starter Chips Prompt (called once per mentor creation)

```
Given this profile data, generate:
1. "personality_summary": 2-3 sentence personality/communication style summary
2. "company_tier": "big_tech" | "mid_market" | "startup" | "unknown"
3. "starter_chips": Array of 2 suggested questions [1 profile-specific, 1 universal]

Return ONLY valid JSON.
```

---

## UX Flow

### 1. Dashboard (`/`)
- Header: "MENTOR" branding + tagline
- **Mentor grid**: Cards for each uploaded mentor
  - Each card: avatar initial, name, headline, personality summary snippet
  - Toggle switch: ON/OFF (max 3 active)
  - Delete button (with confirmation)
- **"+ Upload Mentor" button**: Opens file picker (PDF only). Loading state → new card appears.
- **"Enter Session →"** button (disabled unless ≥1 mentor active)

### 2. Session Page (`/session`) — Unified Thread
- **Top bar**: Active mentor avatars (initials) + names
- **Two tabs**: "Mentor Chat" | "INTERN-View"
- **Left sidebar** (fixed): `PersonaSliders` — swaps slider set based on active tab
- **Main area**: unified conversation thread + mode-specific input at bottom

### 3. Mentor Chat Tab
- Chat input bar at bottom
- StarterChips (2 chips from primary mentor) shown above input on first load, disappear after first message
- On send: loading spinner → all mentor responses appear at once (no streaming)
- Chat input disabled during loading

### 4. INTERN-View Tab
- **Phase 1 — Setup**: Role + company inputs, interview type toggle (Technical | Behavioral | Mix, default "mix"), "Start Interview" button
- **Phase 2 — Active (5 questions)**: QuestionCard → textarea → submit → FeedbackCard → "Next Question →". Progress: "Question {n} of 5"
- **Phase 3 — Complete**: SessionSummary (overall assessment, strengths, weaknesses, board notes) + "Start New Interview" button

---

## Hackathon Milestones (1 Hour)

| Time | Milestone |
|---|---|
| 0:00–0:05 | Scaffold both projects, install deps, verify Gemini key |
| 0:05–0:15 | Backend: PDF parser + mentor storage + upload endpoint + personality generation |
| 0:15–0:25 | Backend: `/api/chat` (non-streaming multi-mentor) + interview endpoints (start, next, feedback, summary) |
| 0:25–0:40 | Frontend: Dashboard (mentor grid, upload, toggle) + Session page (tabs, sliders, chat with chips) |
| 0:40–0:52 | Frontend: InternView (setup → question flow → feedback → summary) |
| 0:52–0:57 | Integration testing, bug fixes |
| 0:57–1:00 | Demo prep |

---

## Hard Scope Cuts (Do NOT Build)

- No auth/login
- No database (JSON files only)
- No deployment
- No WebSocket, no SSE (regular JSON responses)
- No board synthesis
- No custom persona creation (PDF upload only)
- No smart interview defaults (always "mix")
- No question distribution by expertise (round-robin only)
- No drag-and-drop upload
- No session history persistence
- No multi-language support
- No mentor profile editing after creation
- No answer scoring/grading (feedback is tips only)
- No export/download interview results
- No voice/audio input
- No collapsible sidebar
- No GitNexus
- Max 3 active mentors enforced in frontend
