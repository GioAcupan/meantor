# ⚡️ 60-Minute "Blitz" Hackathon Blueprint (Local-First)

**Constraint:** 1 Hour. No Cloud. Local SQLite. Git Sync.

**Agent Instructions:** Execute all terminal commands immediately. Use Bun. Ensure Drizzle is set up for schema synchronization between collaborators.

## Phase 1: The 3-Minute "Blitz-Grill"

**Agent Task:** You have 3 minutes to define the app. Ask the user:

1. **The "One-Sentence" App:** What is the core value?

2. **The Schema:** What 3-5 fields are we saving in SQLite?

3. **The AI Twist:** What local/API-based AI feature are we adding?

**Output:** Generate `SPEC.md` and `src/lib/schema.ts` (Drizzle) immediately.  
**NOTE: If the user already has SPEC.md, just infer from there.**

## Phase 2: Local DB & Collaboration Guardrails

**Agent Task:** Generate rule files that enforce local SQLite patterns and schema safety.

1. **`.cursor/rules/database.mdc`:**
   
   ```
   ---
   description: Local SQLite (Drizzle) Rules
   globs: src/lib/db.ts, src/lib/schema.ts
   ---
   # Database Rules
   - Use **better-sqlite3** with **Drizzle ORM**.
   - NEVER commit the `.sqlite` or `.db` files to Git.
   - When the schema changes, instruct the user to run `bun drizzle-kit push:sqlite`.
   - All data logic must reside in `src/lib/db.ts`.
   ```

2. **`.cursor/rules/frontend.mdc`:**
   
   ```
   ---
   description: Rapid UI Development
   globs: src/components/**/*, src/app/page.tsx
   ---
   # Frontend Rules
   - Use **Tailwind** + **shadcn/ui** for speed.
   - Priority: Working local CRUD beats complex state management.
   ```

## Phase 3: Instant Local Stack Setup

**Agent Task:** Run these commands to initialize the synchronized stack.

1. **Initialize App:**
   
   ```
   bun create next-app@latest . --typescript --tailwind --eslint --app --src-dir --import-alias "@/*" --skip-install
   ```

2. **Install Local-First Dependencies:**
   
   ```
   bun add drizzle-orm better-sqlite3 lucide-react clsx tailwind-merge
   bun add -D drizzle-kit @types/better-sqlite3
   ```

3. **Create Database Boilerplate:**
   
   Generate `src/lib/db.ts` to initialize the `better-sqlite3` connection.

## Phase 4: The Collaboration Sync Protocol

**Agent Task:** Set up the "Source of Truth" for your teammate.

1. **Initial Commit:**
   
   ```
   echo "*.sqlite" >> .gitignore
   echo "*.db" >> .gitignore
   git init && git add . && git commit -m "blitz start: local-first stack"
   ```

2. **Worktree Spawning:**
   
   ```
   git worktree add ../dev-ui -b feat/ui
   git worktree add ../dev-logic -b feat/logic
   ```

## Phase 5: The 45-Minute Build Protocol

1. **Window A (Logic/DB):** Implement the `schema.ts` and API routes. Once done, commit.

2. **Window B (UI):** Build components. Use `src/lib/schema.ts` types to ensure UI matches the DB.

3. **The Sync:**
   
   - **Teammate:** `git pull` -> `bun install` -> `bun drizzle-kit push:sqlite`.
   
   - Their local DB will instantly transform to match yours without needing your `.db` file.

**STATUS:** 60 MINUTES REMAINING. Agent, start Phase 1 NOW.
