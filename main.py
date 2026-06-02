"""
main.py
────────
FastAPI application entry point.
Registers all routers, configures CORS, sets up logging,
and initialises the database on startup.
"""

import logging
import sys
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.config import settings
from backend.database.connection import engine, Base
from backend.database.connection import SessionLocal
from backend.seed_data import seed_if_empty

# Import all route modules
from backend.auth.routes import router as auth_router
from backend.document_routes import router as doc_router
from backend.chat_routes import router as chat_router
from backend.onboarding_routes import router as onboarding_router
from backend.skill_routes import router as skill_router
from backend.mentor_routes import router as mentor_router
from backend.admin_routes import router as admin_router

# ── Logging ───────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


# ── Lifespan ──────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AI Employee Onboarding Copilot API...")
    # Create all tables
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialised.")
    # Seed demo data if empty
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    ai_mode = "MOCK (no API keys configured)" if settings.is_mock_ai_mode else "LIVE (Azure/OpenAI)"
    logger.info(f"AI Mode: {ai_mode}")
    yield
    logger.info("Shutting down Onboarding Copilot API.")


# ── App Factory ───────────────────────────────────────────────────────────────
def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        description=(
            "Enterprise-grade AI Employee Onboarding Copilot powered by RAG, "
            "Azure OpenAI, LangChain, and FAISS. Helps new employees onboard "
            "faster with policy Q&A, skill gap analysis, learning recommendations, "
            "and mentor matching."
        ),
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],   # tighten for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Routers ───────────────────────────────────────────────────────────────
    prefix = settings.API_PREFIX
    app.include_router(auth_router, prefix=prefix)
    app.include_router(doc_router, prefix=prefix)
    app.include_router(chat_router, prefix=prefix)
    app.include_router(onboarding_router, prefix=prefix)
    app.include_router(skill_router, prefix=prefix)
    app.include_router(mentor_router, prefix=prefix)
    app.include_router(admin_router, prefix=prefix)

    # ── Health check ──────────────────────────────────────────────────────────
    @app.get("/health", tags=["Health"])
    def health():
        return {
            "status": "healthy",
            "app": settings.APP_NAME,
            "ai_mode": "mock" if settings.is_mock_ai_mode else "live",
        }

    @app.get("/", tags=["Root"])
    def root():
        return JSONResponse(
            content={
                "message": "Welcome to the AI Employee Onboarding Copilot API!",
                "docs": "/docs",
                "redoc": "/redoc",
                "health": "/health",
            }
        )

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
