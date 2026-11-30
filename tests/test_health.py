"""Basic smoke tests for the initialized PromptShield AI backend."""

import asyncio
import sys
from pathlib import Path

import httpx

# Ensure backend package is importable when pytest runs from repository root
BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.main import app  # noqa: E402


async def _get(path: str) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.get(path)


def test_root_endpoint() -> None:
    response = asyncio.run(_get("/"))
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "PromptShield AI"
    assert data["health_url"] == "/api/v1/health"


def test_health_endpoint() -> None:
    response = asyncio.run(_get("/api/v1/health"))
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["llm_provider"] == "mock"
    assert "timestamp" in data
