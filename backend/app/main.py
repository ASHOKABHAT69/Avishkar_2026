"""PromptShield AI FastAPI application entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import api_router
from app.core.config import get_settings
from app.database.session import SessionLocal, init_db
from app.testing_engine.registry import seed_default_test_cases


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize database tables and seed built-in framework test cases on startup."""
    init_db()
    with SessionLocal() as db:
        seed_default_test_cases(db)
    yield


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "PromptShield AI — Controlled AI Security Testing Platform for prompt injection, "
            "RAG security, sensitive data leakage, and agent tool safety."
        ),
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix="/api/v1")

    @app.get("/", tags=["System"])
    def root() -> dict:
        """Root metadata endpoint."""
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "docs_url": "/docs",
            "health_url": "/api/v1/health",
        }

    return app


app = create_app()
