# 🚀 1-Hour FastAPI + React Hackathon Blueprint

**Agent Instructions:** Execute all terminal commands and file creations defined in Phases 1 through 3 immediately. Use **Bun** for Node and **Python 3.10+** for the backend.

## Phase 1: Environment Preparation

**Agent Task:** Create the folder structure and initialize core dependencies.

1. **Scaffold Folder Structure:**
   
   ```
   mkdir -p backend/data/mentors
   mkdir -p .cursor/rules
   ```

2. **Generate Backend Guardrails (`.cursor/rules/backend.mdc`):**
   
   ```
   ---
   description: Rules for FastAPI Backend Development
   globs: backend/**/*
   ---
   # Backend Agent Rules
   - **Scope:** FastAPI, Pydantic models, PDF parsing (PyMuPDF), Gemini API.
   - **Restriction:** NEVER touch the `frontend/` directory.
   - **Data:** Use local JSON files in `backend/data/mentors/`. No SQL.
   - **Validation:** Ensure all endpoints appear in `/docs` and follow the `SPEC_1HR.md` contracts.
   ```

3. **Generate Frontend Guardrails (`.cursor/rules/frontend.mdc`):**
   
   ```
   ---
   description: Rules for React Frontend Development
   globs: frontend/**/*
   ---
   # Frontend Agent Rules
   - **Scope:** React (Vite), Tailwind, shadcn/ui.
   - **Restriction:** NEVER touch the `backend/` directory.
   - **API:** Use the Vite proxy (`/api`) to talk to the FastAPI backend on port 8000.
   ```

## Phase 2: Backend Initialization (Your Core Task)

**Agent Task:** Set up the Python environment and base FastAPI server.

1. **Initialize Virtual Environment & Install Deps:**
   
   ```
   cd backend
   python3 -m venv venv
   source venv/bin/activate  # Or venv\Scripts\activate on Windows
   pip install fastapi uvicorn google-generativeai pymupdf pydantic python-multipart
   pip freeze > requirements.txt
   ```

2. **Create the Entry Point (`backend/main.py`):**
   
   - Initialize FastAPI.
   
   - Configure **CORSMiddleware** to allow the frontend dev server.
   
   - Add a `/api/health` check.

## Phase 3: Worktree Orchestration

**Agent Task:** Create the isolated workspace for your backend agent.

1. **Spawn Backend Worktree:**
   
   ```
   git add .
   git commit -m "chore: initial scaffold"
   git worktree add ../hack-backend -b feat/backend
   ```

2. **Hydrate Worktree:**
   
   ```
   cd ../hack-backend/backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   cp ../../mentor-core/.env . 2>/dev/null || true
   ```

## Phase 4: Execution Workflow

1. **Open Backend Brain:** Open `../hack-backend` in a new Cursor window.

2. **The Backend Sprint:** In the new window, open Composer (Agent) and say:
   
   > "Read SPEC_1HR.md. Implement the PDF parsing service in `backend/services/parser.py` and the upload endpoint in `backend/routes/upload.py`. Use Gemini to extract the personality summary and starter chips."

3. **Verify:** Use `uvicorn main:app --reload` and visit `http://localhost:8000/docs`.

4. **Push:** Commit your work in the worktree. Your partner will pull it into their frontend workspace.

**Status:** Blueprint Ready. Agent, start Phase 1.
