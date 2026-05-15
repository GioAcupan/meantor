# Meantor Blitz Spec

Meantor lets a user upload LinkedIn PDF profiles, activate up to three mentors,
and use those mentors in two local-first modes: Mentor Chat and INTERN-View.

## Core Value
Build a small board of realistic mentor voices from PDFs, then get advice or
practice interviews with adjustable persona controls.

## Local JSON Shape
The FastAPI backend stores mentor records in `backend/data/mentors/{uuid}.json`
with these primary fields:

- `name`
- `headline`
- `summary`
- `personality_summary`
- `skills`
- `starter_chips`
- `raw_text`

## AI Twist
Use Gemini to infer mentor personality, generate starter chips, answer chat
messages in each mentor's voice, and provide qualitative interview coaching.

See `.cursor/docs/SPEC_1HR.md` for the full sprint contract.
