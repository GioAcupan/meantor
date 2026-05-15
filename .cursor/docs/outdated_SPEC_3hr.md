# MENTOR — Technical Specification (v3 — FINAL)

## Thesis

Upload LinkedIn PDFs of real people OR create custom personas → Build a mentor board of up to 3 active mentors → Two modes via tabs in a unified thread:

1. **Mentor Chat** — Up to 3 active mentors respond individually to your question + a board synthesis. 5 mentor-personality sliders adjustable live. Suggested starter chips (2 profile-specific + 2 universal).
2. **INTERN-View** — Mock interview (7 questions) where active mentors each contribute questions in their style + board synthesis. 5 interview-specific sliders adjustable mid-session. Inline feedback per answer + overall strengths/weaknesses summary at end.

Both modes share a single unified conversation history (responses labeled by mode and mentor).

---

## Stack

| Layer      | Choice                              | Why                            |
| ---------- | ----------------------------------- | ------------------------------ |
| Frontend   | React (Vite) + Tailwind + shadcn/ui | Fast scaffolding, good DX      |
| Backend    | Python FastAPI                      | Fastest PDF parsing + AI glue  |
| AI         | Google Gemini API (gemini-2.0-flash) | User requirement               |
| PDF Parse  | PyMuPDF (fitz)                      | Best free PDF text extraction  |
| Storage    | Local JSON files (`/data/`)         | No DB setup time               |
| CodeIntel  | GitNexus MCP                        | Blast radius + dependency graph |
| Deploy     | Local dev only (hackathon)          | —                              |

---

## GitNexus Setup (Do This First)

```bash
npx gitnexus analyze          # Index the repo into a knowledge graph
npx gitnexus setup            # Configure MCP for Cursor (one-time)
```

**Every agent iteration MUST follow:**

1. **Pre-change:** `gitnexus context` → `gitnexus impact` on target symbols
2. **Write code**
3. **Post-change:** `gitnexus detect_changes --scope all` → fix any unhandled affected objects
4. **Re-index:** `npx gitnexus analyze` after major structural changes

---

## Mentor Sources (Two Ways to Add)

### 1. PDF Upload (Real People)
- Upload a LinkedIn Profile Export PDF (from Settings → Data Privacy)
- Backend parses → structures → generates personality summary + company tier + 4 starter chips
- Creates one mentor = that real person

### 2. Custom Persona (User-Created)
- Text box: describe the persona in free text (e.g., "A senior HR recruiter at a Fortune 500 who focuses on behavioral interviews and values emotional intelligence")
- Optional PDF: attach a LinkedIn PDF to ground the persona in real data
- If PDF provided: parse it, then merge the custom instructions as an overlay on the parsed profile
- If no PDF: create a persona entirely from the text description, Gemini generates a synthetic profile (name, headline, skills, personality summary)

Both types appear as mentor cards on the dashboard and can be toggled on/off.

---

## File Architecture

```
mentor/
├── backend/
│   ├── main.py                      # FastAPI app, CORS, route registration
│   ├── routes/
│   │   ├── upload.py                # POST /api/upload — PDF parse + mentor creation
│   │   ├── persona.py               # POST /api/persona — custom persona creation
│   │   ├── mentors.py               # GET /api/mentors, DELETE /api/mentors/:id
│   │   ├── chat.py                  # POST /api/chat — multi-mentor board response
│   │   └── interview.py            # POST /api/interview/start, /next, /feedback, /summary
│   ├── services/
│   │   ├── parser.py                # LinkedIn PDF → structured profile JSON
│   │   ├── gemini.py                # Gemini API client wrapper
│   │   ├── prompts.py              # All system prompts
│   │   ├── interview_logic.py      # Smart default detection
│   │   ├── starters.py             # Starter chip generation
│   │   └── board.py                # Multi-mentor orchestration + synthesis
│   ├── models/
│   │   └── schemas.py              # Pydantic models
│   ├── data/
│   │   ├── mentors/                # UUID.json per mentor (real or custom)
│   │   └── history/                # UUID.json per session history
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx        # Mentor board dashboard + Add Mentor
│   │   │   └── Session.jsx          # Unified thread: Mentor Chat | INTERN-View tabs
│   │   ├── components/
│   │   │   ├── MentorCard.jsx       # Mentor card with toggle, name, headline, avatar
│   │   │   ├── AddMentorModal.jsx   # PDF upload OR custom persona creation
│   │   │   ├── FileUpload.jsx       # Drag & drop PDF
│   │   │   ├── PersonaSliders.jsx   # Dual-mode: swaps sliders per active tab
│   │   │   ├── StarterChips.jsx     # 4 clickable suggested questions
│   │   │   ├── ChatBubble.jsx       # Labeled by mentor name + mode
│   │   │   ├── BoardSynthesis.jsx   # Synthesis response block
│   │   │   ├── MentorChat.jsx       # Chat tab content
│   │   │   ├── InternView.jsx       # Interview tab content
│   │   │   ├── InterviewSetup.jsx   # Role + company + type toggle
│   │   │   ├── InterviewToggle.jsx  # Technical / Behavioral / Mix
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
├── .cursor/
│   └── rules/
│       ├── backend.mdc
│       └── frontend.mdc
└── README.md
```

---

## Data Schemas

### Mentor JSON (`/data/mentors/{uuid}.json`)

```json
{
  "id": "uuid-v4",
  "source": "pdf" | "custom",
  "name": "John Doe",
  "headline": "Senior Engineer at Google",
  "summary": "10+ years building distributed systems...",
  "experience": [...],
  "education": [...],
  "skills": ["Python", "Distributed Systems", "Leadership"],
  "posts": ["Post content 1..."],
  "achievements": ["Speaker at KubeCon 2023"],
  "projects": ["Open source project X..."],
  "custom_instructions": "Optional user-provided overlay text",
  "personality_summary": "Direct communicator who values data-driven decisions...",
  "inferred_company_tier": "big_tech" | "mid_market" | "startup" | "unknown",
  "starter_chips": [
    "What was the hardest technical decision you made at Google?",
    "How did you grow from IC to leading a team?",
    "What's the best career advice you've ever received?",
    "How do you stay current with new technologies?"
  ],
  "raw_text": "Full extracted text for fallback context",
  "created_at": "ISO-8601"
}
```

For `source: "custom"` without PDF: `experience`, `education`, `posts`, `achievements`, `projects`, `raw_text` may be empty. `name`, `headline`, `summary`, `skills`, `personality_summary`, and `starter_chips` are AI-generated from the custom instructions text.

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

| Slider          | Low (0)       | High (1)      |
| --------------- | ------------- | ------------- |
| Warmth          | Cold          | Warm          |
| Directness      | Diplomatic    | Blunt         |
| Challenge Level | Encouraging   | Tough Love    |
| Formality       | Casual        | Formal        |
| Detail Depth    | Concise       | Thorough      |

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

| Slider          | Low (0)          | High (1)              |
| --------------- | ---------------- | --------------------- |
| Difficulty      | Easy             | Hard                  |
| Follow-up Depth | Surface          | Deep Drill-Down       |
| Friendliness    | Cold/Corporate   | Warm/Conversational   |
| Specificity     | General          | Domain-Specific       |
| Pressure        | Relaxed          | High-Pressure Stress  |

### Unified History Entry

```json
{
  "id": "uuid",
  "timestamp": "ISO-8601",
  "mode": "mentor" | "interview",
  "role": "user" | "mentor" | "synthesis",
  "mentor_id": "uuid or null (null for user/synthesis)",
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

### 2. Create Custom Persona

```
POST /api/persona
Content-Type: multipart/form-data

Body:
  instructions (string, required): "A senior HR recruiter who focuses on behavioral interviews..."
  file (PDF, optional): LinkedIn PDF to ground the persona

Response 200:
{
  "mentor_id": "uuid",
  "mentor": { ...Full Mentor JSON with source: "custom"... }
}
```

If PDF provided: parse it, use instructions as `custom_instructions` overlay.
If no PDF: Gemini generates synthetic profile from instructions text.

### 3. List All Mentors

```
GET /api/mentors

Response 200:
{
  "mentors": [ { ...Mentor JSON... }, ... ]
}
```

### 4. Delete a Mentor

```
DELETE /api/mentors/{mentor_id}

Response 200:
{ "deleted": true }
```

### 5. Mentor Chat — Board Response (Streaming)

```
POST /api/chat
Content-Type: application/json

Body:
{
  "active_mentor_ids": ["uuid1", "uuid2", "uuid3"],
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

Response 200 (SSE streaming):
data: {"type": "mentor_start", "mentor_id": "uuid1", "mentor_name": "John Doe"}
data: {"type": "chunk", "mentor_id": "uuid1", "chunk": "When I was at Google..."}
data: {"type": "chunk", "mentor_id": "uuid1", "chunk": " I realized..."}
data: {"type": "mentor_end", "mentor_id": "uuid1"}
data: {"type": "mentor_start", "mentor_id": "uuid2", "mentor_name": "Jane Smith"}
data: {"type": "chunk", "mentor_id": "uuid2", "chunk": "From my experience in HR..."}
data: {"type": "mentor_end", "mentor_id": "uuid2"}
data: {"type": "synthesis_start"}
data: {"type": "chunk", "mentor_id": null, "chunk": "Both mentors agree that..."}
data: {"type": "synthesis_end"}
data: [DONE]
```

Backend orchestration: call Gemini sequentially for each active mentor (max 3), then one synthesis call summarizing all responses, highlighting agreements and conflicts.

### 6. Start Interview Session

```
POST /api/interview/start
Content-Type: application/json

Body:
{
  "active_mentor_ids": ["uuid1", "uuid2"],
  "role_applying_for": "Backend Engineer",
  "company_name": "Stripe",
  "interview_type": "mix" | "technical" | "behavioral",
  "interview_persona": {
    "difficulty": 0.5,
    "followup_depth": 0.5,
    "friendliness": 0.5,
    "specificity": 0.5,
    "pressure": 0.5
  }
}

Response 200:
{
  "session_id": "uuid",
  "interviewers": [
    { "mentor_id": "uuid1", "name": "John Doe", "context": "Senior Engineer at Google..." },
    { "mentor_id": "uuid2", "name": "Jane Smith", "context": "HR Director at Meta..." }
  ],
  "interview_type_used": "mix",
  "interview_type_reason": "Stripe is a well-funded tech company...",
  "first_question": {
    "number": 1,
    "text": "Tell me about a time...",
    "type": "behavioral",
    "asked_by": { "mentor_id": "uuid2", "name": "Jane Smith" }
  }
}
```

Questions are distributed across active mentors based on their expertise. Technical questions come from technical mentors, behavioral from HR/people mentors. If all mentors are technical, questions alternate by mentor.

### 7. Next Interview Question + Feedback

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

Interview sliders affect the NEXT question generated. `is_final: true` when `question_number == 7`.

### 8. Final Interview Feedback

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
  "feedback_on_final": {
    "tip": "...",
    "approach_hint": "..."
  }
}
```

### 9. Interview Session Summary

```
POST /api/interview/summary
Content-Type: application/json

Body:
{
  "session_id": "uuid",
  "active_mentor_ids": ["uuid1", "uuid2"],
  "all_questions_and_answers": [
    {
      "number": 1,
      "question": "...",
      "type": "behavioral",
      "asked_by_name": "Jane Smith",
      "answer": "..."
    },
    ...
  ],
  "role_applying_for": "Backend Engineer",
  "company_name": "Stripe"
}

Response 200:
{
  "summary": {
    "overall_assessment": "You demonstrated strong technical depth but could improve on structuring behavioral answers...",
    "strengths": [
      "Clear technical communication",
      "Good use of specific examples in system design"
    ],
    "weaknesses": [
      "Behavioral answers lacked the STAR structure",
      "Could quantify impact more consistently"
    ],
    "board_notes": "John focused on your system design skills and was impressed. Jane noted your behavioral answers could use more structured storytelling."
  }
}
```

---

## System Prompts

### Mentor Chat Prompt (per mentor)

```
You are {name}, {headline}. You are acting as a personal mentor on a board of mentors.
{custom_instructions if present: "ADDITIONAL CONTEXT FROM USER: {custom_instructions}"}

Your background: {summary}
Your experience: {experience_formatted}
Your known skills: {skills}
Your public posts/thoughts: {posts}
Your achievements: {achievements}

PERSONALITY CALIBRATION:
- Warmth: {warmth}/1.0 — {conditional instruction}
- Directness: {directness}/1.0 — {conditional instruction}
- Challenge Level: {challenge_level}/1.0 — {conditional instruction}
- Formality: {formality}/1.0 — {conditional instruction}
- Detail Depth: {detail_depth}/1.0 — {conditional instruction}

RULES:
- Speak in first person AS this person.
- Draw from ACTUAL experience + extrapolate personality from posts/career.
- Keep responses to 1-3 paragraphs (proportional to Detail Depth).
- You are ONE voice on a board. Give YOUR perspective. Don't try to cover everything — the synthesis will unify views.
- If something is outside your expertise, say so briefly and defer to other mentors.
```

### Board Synthesis Prompt

```
You are a neutral moderator synthesizing responses from a mentor board.

The user asked: {user_message}

Mentor responses:
{for each mentor: "**{name}** ({headline}): {their_response}"}

Synthesize:
1. Where do the mentors AGREE? State the consensus.
2. Where do they CONFLICT? Present both sides fairly.
3. What is the actionable takeaway? 1-3 concrete next steps.

Keep the synthesis to 1-2 paragraphs. Be direct. Label it "BOARD SYNTHESIS".
```

### Interviewer Prompt (per mentor)

```
You are {name}, {headline}. You are one of the interviewers on a panel.

Your background: {experience_formatted}
Your expertise: {skills}
Candidate applying for: {role_applying_for} at {company_name}
Interview type: {interview_type}

INTERVIEW STYLE CALIBRATION:
- Difficulty: {difficulty}/1.0 — {conditional}
- Follow-up Depth: {followup_depth}/1.0 — {conditional}
- Friendliness: {friendliness}/1.0 — {conditional}
- Specificity: {specificity}/1.0 — {conditional}
- Pressure: {pressure}/1.0 — {conditional}

RULES:
- Ask questions that someone with YOUR background would realistically ask.
- For your assigned question type ({type}): stay in your lane.
- Ask exactly ONE question. Be professional but human.
- Your question should reflect {company_name}'s culture and the role requirements.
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
Interviewers: {interviewer_names_and_roles}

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
3. "starter_chips": Array of 4 suggested questions [2 profile-specific, 2 universal]
   - Profile-specific: reference their actual company, role, or domain
   - Universal: general career/growth questions anyone would ask a mentor

Return ONLY valid JSON.
```

### Custom Persona Generation Prompt (no PDF)

```
The user wants to create a custom mentor persona with these instructions:
"{custom_instructions}"

Generate a complete mentor profile as JSON:
{
  "name": "A realistic name fitting this persona",
  "headline": "A realistic professional headline",
  "summary": "2-3 sentence professional summary",
  "skills": ["skill1", "skill2", ...5 max],
  "personality_summary": "2-3 sentence personality read",
  "inferred_company_tier": "big_tech" | "mid_market" | "startup" | "unknown",
  "starter_chips": ["q1", "q2", "q3", "q4"]
}

Make the persona feel like a real person, not a generic bot. Return ONLY valid JSON.
```

---

## Smart Interview Default Logic

```python
def detect_default_type(mentors: list[dict], requested_type: str) -> tuple[str, str]:
    if requested_type in ("technical", "behavioral"):
        return requested_type, f"You selected {requested_type} interview."

    # Analyze the primary mentor (first in active list)
    primary = mentors[0]
    tier = primary.get("inferred_company_tier", "unknown")
    headline = primary.get("headline", "").lower()
    is_non_technical = any(kw in headline for kw in [
        "hr", "recruiter", "people", "psychology", "talent", "culture"
    ])

    if tier == "big_tech" and is_non_technical:
        return "behavioral", "Large tech company + non-technical interviewer suggests behavioral focus."
    elif tier == "startup":
        return "mix", "Startups typically combine technical and behavioral due to smaller teams."
    else:
        return "mix", "A balanced mix is standard for this interviewer profile."
```

### Question Distribution Logic

```python
def assign_questions(mentors: list[dict], interview_type: str, total: int = 7) -> list:
    """Distribute 7 questions across active mentors based on expertise."""
    technical_mentors = [m for m in mentors if is_technical(m)]
    behavioral_mentors = [m for m in mentors if not is_technical(m)]

    # If all same type, round-robin
    # If mixed, technical mentors get technical Qs, behavioral mentors get behavioral Qs
    # For "mix" type: alternate, assign by expertise match
    ...
```

---

## UX Flow

### 1. Dashboard (`/`)
- Header: "MENTOR" branding + tagline
- **Mentor grid**: Cards for each uploaded mentor
  - Each card: avatar initial, name, headline, personality summary snippet, source badge ("PDF" or "Custom")
  - Toggle switch on each card: ON/OFF (max 3 active, disable toggles when 3 are on)
  - Delete button (with confirmation)
- **"+ Add Mentor" card**: Opens `AddMentorModal`
  - Two tabs in modal: "Upload PDF" | "Create Persona"
  - Upload PDF tab: FileUpload component
  - Create Persona tab: large textarea for instructions + optional PDF upload below
  - Submit → loading → new card appears
- **"Enter Session →"** button (disabled unless at least 1 mentor is active)
  - Navigates to `/session` with active mentor IDs

### 2. Session Page (`/session`) — Unified Thread

- **Top bar**: Active mentor avatars (initials) + names, compact
- **Two tabs**: "Mentor Chat" | "INTERN-View"
  - Tab badge colors: indigo for Mentor, emerald for INTERN-View
- **Left sidebar** (collapsible): `PersonaSliders`
  - **Swaps sliders based on active tab:**
    - Mentor Chat tab → 5 mentor sliders (warmth, directness, challenge, formality, detail)
    - INTERN-View tab → 5 interview sliders (difficulty, followup, friendliness, specificity, pressure)
  - Header changes: "Mentor Personality" vs "Interview Style"
  - Sliders adjustable at any time, affect NEXT response/question

- **Unified conversation thread**: single ScrollArea, all messages from both modes interleaved
  - User messages: right-aligned, indigo
  - Mentor responses: left-aligned, each labeled with mentor name + colored avatar initial
  - Board synthesis: left-aligned, distinct styling (border accent, "BOARD SYNTHESIS" label)
  - Interview questions: left-aligned with question type badge + mentor attribution
  - Interview feedback: FeedbackCard inline
  - Mode labels: subtle tag on each message group — "Mentor Chat" or "INTERN-View"

### 3. Mentor Chat Tab (active)
- Shows chat input bar at bottom
- StarterChips shown above input on first load (4 chips: 2 profile-specific from primary mentor, 2 universal). Disappear after first message sent.
- On send: each active mentor responds sequentially (streaming), then board synthesis streams
- Chat input disabled during streaming

### 4. INTERN-View Tab (active)
- **Phase 1 — Setup** (first time or restart):
  - Role title + company name inputs
  - InterviewToggle: Technical | Behavioral | Mix (smart default pre-selected + reason)
  - "Start Interview" button
- **Phase 2 — Active** (7 questions):
  - QuestionCard: question text + type badge + "Asked by: {mentor name}"
  - Textarea + "Submit Answer" button
  - After submit: FeedbackCard slides in (tip + approach hint)
  - "Next Question →" appears below feedback
  - Progress: "Question {n} of 7"
  - Interview sliders in sidebar adjustable between questions
- **Phase 3 — Complete**:
  - Final feedback card for Q7
  - **SessionSummary** component: overall assessment, strengths list, weaknesses list, board notes
  - "Start New Interview" button → resets to Phase 1

---

## Hackathon Milestones (3 Hours)

| Time       | Milestone                                                        |
| ---------- | ---------------------------------------------------------------- |
| 0:00-0:10  | Scaffold both projects, `npx gitnexus analyze`, install deps     |
| 0:10-0:30  | Backend: PDF parser, mentor storage, upload + persona endpoints  |
| 0:30-0:55  | Backend: Gemini wrapper, multi-mentor chat orchestration + synthesis streaming |
| 0:55-1:15  | Backend: Interview endpoints (start, next, feedback, summary) + smart defaults |
| 1:15-1:40  | Frontend: Dashboard page — mentor grid, add mentor modal, toggle logic |
| 1:40-2:10  | Frontend: Session page — unified thread, dual-mode sliders, MentorChat with chips |
| 2:10-2:35  | Frontend: InternView — setup, question flow, feedback cards, session summary |
| 2:35-2:50  | Integration testing, streaming polish, edge cases                |
| 2:50-3:00  | Demo prep, README                                                |

---

## Hard Scope Cuts (Do NOT Build)

- No auth/login
- No database (JSON files only)
- No deployment
- No WebSocket (use SSE)
- No multi-language support
- No mentor profile editing after creation
- No answer scoring/grading (feedback is tips only)
- No export/download interview results
- No voice/audio input
- No real-time collaboration
- Max 3 active mentors enforced in frontend (backend accepts the array)
