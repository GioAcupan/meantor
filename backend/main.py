from __future__ import annotations

import logging
import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

DATA_DIR = Path(__file__).parent / "data" / "mentors"
ENV_PATH = Path(__file__).parent / ".env"


def load_local_env() -> None:
    if not ENV_PATH.exists():
        return

    for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue

        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


load_local_env()

if not os.getenv("GEMINI_API_KEY"):
    raise RuntimeError("GEMINI_API_KEY is required for the Meantor backend")

DATA_DIR.mkdir(parents=True, exist_ok=True)


def create_app() -> FastAPI:
    logging.basicConfig(level=logging.INFO)

    from models.schemas import HealthResponse
    from routes.chat import router as chat_router
    from routes.interview import router as interview_router
    from routes.mentors import router as mentors_router
    from routes.upload import router as upload_router

    app = FastAPI(
        title="Meantor API",
        description="FastAPI backend for PDF mentors, mentor chat, and INTERN-View.",
        version="0.1.0",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health", response_model=HealthResponse, tags=["health"])
    def health() -> HealthResponse:
        return HealthResponse(status="ok")

    app.include_router(upload_router)
    app.include_router(mentors_router)
    app.include_router(chat_router)
    app.include_router(interview_router)

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
