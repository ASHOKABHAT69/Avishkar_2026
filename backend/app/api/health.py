"""Health and platform status endpoints."""

from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter(tags=["System"])


@router.get("/health")
def health_check() -> dict:
    """Return backend liveness and configuration summary (no secrets)."""
    settings = get_settings()
    return {
        "status": "ok",
        "service": settings.app_name,
        "version": settings.app_version,
        "environment": settings.app_env,
        "llm_provider": settings.llm_provider,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
