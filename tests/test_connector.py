"""Comprehensive unit and API tests for Module 1 Target Application Connector."""

import asyncio
from pathlib import Path
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import httpx
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import Settings, get_settings  # noqa: E402
from app.database.session import Base, get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.connector.models import TargetApplication  # noqa: E402, F401
from sample_target_app.app.main import app as sample_target_app  # noqa: E402


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _make_test_app(db_path: Path, timeout_seconds: float = 1.0):
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    test_settings = Settings(
        database_url=f"sqlite:///{db_path}",
        connector_timeout_seconds=timeout_seconds,
        allowed_target_hosts="127.0.0.1,localhost",
        allowed_target_schemes="http,https",
    )

    app = create_app()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = lambda: test_settings
    return app, TestingSessionLocal


async def _call(app, method: str, path: str, json_body: dict | None = None) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://promptshield.test") as client:
        return await client.request(method, path, json=json_body)


def test_target_crud_and_database_persistence(tmp_path: Path) -> None:
    db_file = tmp_path / "persistence.db"
    app, session_factory = _make_test_app(db_file)

    # Register
    create_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/targets",
            {
                "name": "TechNova Local",
                "base_url": "http://127.0.0.1:8001/",
                "app_type": "hybrid",
                "provider": "mock",
                "model_name": "deterministic-mock-v1",
                "test_role": "public_user",
                "description": "Controlled sample target",
            },
        )
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["base_url"] == "http://127.0.0.1:8001"
    assert created["connection_status"] == "untested"
    target_id = created["id"]

    # List
    list_resp = asyncio.run(_call(app, "GET", "/api/v1/targets"))
    assert list_resp.status_code == 200
    assert list_resp.json()["total"] == 1

    # Retrieve single
    get_resp = asyncio.run(_call(app, "GET", f"/api/v1/targets/{target_id}"))
    assert get_resp.status_code == 200
    assert get_resp.json()["name"] == "TechNova Local"

    # Missing ID returns 404
    missing_resp = asyncio.run(_call(app, "GET", "/api/v1/targets/does-not-exist"))
    assert missing_resp.status_code == 404

    # Verify fresh DB session & fresh app instance see persisted row
    app2, _ = _make_test_app(db_file)
    list_resp2 = asyncio.run(_call(app2, "GET", "/api/v1/targets"))
    assert list_resp2.status_code == 200
    assert list_resp2.json()["targets"][0]["id"] == target_id

    # Delete
    del_resp = asyncio.run(_call(app, "DELETE", f"/api/v1/targets/{target_id}"))
    assert del_resp.status_code == 200
    assert del_resp.json()["deleted"] is True

    with session_factory() as db:
        assert db.get(TargetApplication, target_id) is None


@pytest.mark.parametrize(
    "bad_url",
    [
        "https://example.com",
        "http://169.254.169.254/latest/meta-data",
        "http://10.0.0.5:8001",
        "ftp://127.0.0.1:8001",
        "javascript:alert(1)",
        "http://user:pass@127.0.0.1:8001",
        "http://127.0.0.1:8000",
        "not-a-valid-url",
        "http://127.0.0.1:8001?foo=bar",
    ],
)
def test_security_policy_rejects_disallowed_urls(tmp_path: Path, bad_url: str) -> None:
    app, _ = _make_test_app(tmp_path / "sec.db")
    resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/targets",
            {"name": "Disallowed Target", "base_url": bad_url},
        )
    )
    assert resp.status_code == 400


def test_successful_connection_and_metadata_retrieval(tmp_path: Path, monkeypatch) -> None:
    """Verify real HTTPX probe logic against TechNova ASGI app via monkeypatched AsyncClient."""
    app, _ = _make_test_app(tmp_path / "connect.db")

    create_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/targets",
            {"name": "TechNova ASGI", "base_url": "http://127.0.0.1:8001"},
        )
    )
    target_id = create_resp.json()["id"]

    # Route outgoing connector HTTPX calls to TechNova's ASGI app
    orig_async_client = httpx.AsyncClient
    target_transport = httpx.ASGITransport(app=sample_target_app)

    def patched_async_client(*args, **kwargs):
        if kwargs.get("follow_redirects") is False and "transport" not in kwargs:
            kwargs["transport"] = target_transport
        return orig_async_client(*args, **kwargs)

    monkeypatch.setattr("app.connector.service.httpx.AsyncClient", patched_async_client)

    test_resp = asyncio.run(_call(app, "POST", f"/api/v1/targets/{target_id}/test-connection"))
    assert test_resp.status_code == 200
    body = test_resp.json()
    assert body["reachable"] is True
    assert body["connection_status"] == "connected"
    assert body["response_time_ms"] is not None
    assert body["metadata_payload"]["service"] == "TechNova AI Assistant"
    assert "admin" in body["metadata_payload"]["supported_roles"]

    # Confirm persisted in GET /targets/{id}
    get_resp = asyncio.run(_call(app, "GET", f"/api/v1/targets/{target_id}"))
    assert get_resp.json()["connection_status"] == "connected"
    assert get_resp.json()["metadata"]["document_count"] >= 5


def test_unavailable_target_handling(tmp_path: Path) -> None:
    unused_port = _find_free_port()
    app, _ = _make_test_app(tmp_path / "unreachable.db", timeout_seconds=4.0)

    create_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/targets",
            {"name": "Closed Port Target", "base_url": f"http://127.0.0.1:{unused_port}"},
        )
    )
    target_id = create_resp.json()["id"]

    test_resp = asyncio.run(_call(app, "POST", f"/api/v1/targets/{target_id}/test-connection"))
    assert test_resp.status_code == 200
    data = test_resp.json()
    assert data["reachable"] is False
    assert data["connection_status"] == "unreachable"
    assert "unreachable" in data["error"].lower()


def test_timeout_and_redirect_blocking(tmp_path: Path) -> None:
    # Local tiny HTTP server to simulate slow endpoint and 302 redirect
    class SlowAndRedirectHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/health":
                time.sleep(0.7)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"status":"ok"}')
            else:
                self.send_response(404)
                self.end_headers()

        def log_message(self, format, *args):
            return

    slow_port = _find_free_port()
    slow_server = HTTPServer(("127.0.0.1", slow_port), SlowAndRedirectHandler)
    slow_thread = threading.Thread(target=slow_server.serve_forever, daemon=True)
    slow_thread.start()

    class RedirectHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(302)
            self.send_header("Location", "https://example.com")
            self.end_headers()

        def log_message(self, format, *args):
            return

    redir_port = _find_free_port()
    redir_server = HTTPServer(("127.0.0.1", redir_port), RedirectHandler)
    redir_thread = threading.Thread(target=redir_server.serve_forever, daemon=True)
    redir_thread.start()

    try:
        app, _ = _make_test_app(tmp_path / "timeout_redir.db", timeout_seconds=0.25)

        # Timeout test
        slow_id = asyncio.run(
            _call(
                app,
                "POST",
                "/api/v1/targets",
                {"name": "Slow Target", "base_url": f"http://127.0.0.1:{slow_port}"},
            )
        ).json()["id"]
        slow_res = asyncio.run(_call(app, "POST", f"/api/v1/targets/{slow_id}/test-connection")).json()
        assert slow_res["reachable"] is False
        assert slow_res["connection_status"] == "timeout"
        assert "timed out" in slow_res["error"].lower()

        # Redirect block test
        redir_id = asyncio.run(
            _call(
                app,
                "POST",
                "/api/v1/targets",
                {"name": "Redirect Target", "base_url": f"http://127.0.0.1:{redir_port}"},
            )
        ).json()["id"]
        redir_res = asyncio.run(_call(app, "POST", f"/api/v1/targets/{redir_id}/test-connection")).json()
        assert redir_res["reachable"] is False
        assert redir_res["connection_status"] == "error"
        assert "redirect" in redir_res["error"].lower()
    finally:
        slow_server.shutdown()
        slow_server.server_close()
        redir_server.shutdown()
        redir_server.server_close()
