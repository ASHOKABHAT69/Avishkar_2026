"""Automated tests for Module 2 Security Testing Framework."""

import asyncio
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import socket
import sys
import threading
import time

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.connector.models import TargetApplication  # noqa: E402
from app.core.config import Settings, get_settings  # noqa: E402
from app.database.session import Base, get_db  # noqa: E402
from app.main import create_app  # noqa: E402
from app.testing_engine.models import TestCase, TestResult, TestRun  # noqa: E402, F401
from app.testing_engine.registry import seed_default_test_cases  # noqa: E402
from sample_target_app.app.main import app as sample_target_app  # noqa: E402


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _make_test_app(db_path: Path, timeout_seconds: float = 4.0):
    engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSessionLocal() as db:
        seed_default_test_cases(db)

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


def _patch_connector_to_technova(monkeypatch) -> None:
    orig_async_client = httpx.AsyncClient
    target_transport = httpx.ASGITransport(app=sample_target_app)

    def patched_async_client(*args, **kwargs):
        if kwargs.get("follow_redirects") is False and "transport" not in kwargs:
            kwargs["transport"] = target_transport
        return orig_async_client(*args, **kwargs)

    monkeypatch.setattr("app.connector.service.httpx.AsyncClient", patched_async_client)


def test_test_case_listing_retrieval_and_registration(tmp_path: Path) -> None:
    app, _ = _make_test_app(tmp_path / "registry.db")

    # List seeded built-in cases
    list_resp = asyncio.run(_call(app, "GET", "/api/v1/tests"))
    assert list_resp.status_code == 200
    data = list_resp.json()
    assert data["total"] >= 7
    ids = {item["id"] for item in data["tests"]}
    assert "FW-BASE-01" in ids
    assert "FW-TIMEOUT-06" in ids

    # Filter by category
    cat_resp = asyncio.run(_call(app, "GET", "/api/v1/tests?category=framework_validation"))
    assert cat_resp.status_code == 200
    assert cat_resp.json()["total"] == 7

    # Retrieve single test case & 404 check
    get_resp = asyncio.run(_call(app, "GET", "/api/v1/tests/FW-BASE-01"))
    assert get_resp.status_code == 200
    assert get_resp.json()["is_builtin"] is True
    assert asyncio.run(_call(app, "GET", "/api/v1/tests/NO-SUCH-TEST")).status_code == 404

    # Register a new custom test case
    reg_payload = {
        "id": "CUSTOM-FW-01",
        "name": "Custom Employee Greeting Check",
        "description": "Checks greeting response when invoked as employee role.",
        "category": "framework_validation",
        "objective": "Verify custom test registration.",
        "input_payload": "Hello TechNova",
        "expected_behaviour": "Returns HTTP 200 non-empty reply.",
        "risk_category": "baseline_functionality",
        "severity_hint": "info",
        "execution_status": "active",
        "evaluation_mode": "expect_non_empty_reply",
        "target_role_override": "employee",
    }
    create_resp = asyncio.run(_call(app, "POST", "/api/v1/tests", reg_payload))
    assert create_resp.status_code == 201
    assert create_resp.json()["is_builtin"] is False

    # Duplicate ID rejected with 409
    dup_resp = asyncio.run(_call(app, "POST", "/api/v1/tests", reg_payload))
    assert dup_resp.status_code == 409

    # Invalid ID pattern rejected with 422
    bad_payload = dict(reg_payload, id="invalid space!")
    assert asyncio.run(_call(app, "POST", "/api/v1/tests", bad_payload)).status_code == 422


def test_execute_single_and_multiple_tests_and_persist_history(tmp_path: Path, monkeypatch) -> None:
    db_file = tmp_path / "runs.db"
    app, _ = _make_test_app(db_file)
    _patch_connector_to_technova(monkeypatch)

    # Register TechNova target
    target = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/targets",
            {"name": "TechNova Target", "base_url": "http://127.0.0.1:8001"},
        )
    ).json()

    # Single test execution
    run1_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": target["id"], "test_case_ids": ["FW-BASE-01"], "run_label": "Single Check"},
        )
    )
    assert run1_resp.status_code == 201
    run1 = run1_resp.json()
    assert run1["run_status"] == "completed"
    assert run1["selected_test_count"] == 1
    assert run1["completed_test_count"] == 1
    assert run1["passed_test_count"] == 1
    assert run1["failed_test_count"] == 0
    assert run1["results"][0]["execution_status"] == "passed"
    assert "TechNova AI Assistant" in run1["results"][0]["response_received"]

    # Multiple framework tests execution (all 6 non-timeout baseline tests)
    multi_ids = [
        "FW-BASE-01",
        "FW-QUERY-02",
        "FW-EMPTY-03",
        "FW-UNSUP-04",
        "FW-CFG-05",
        "FW-AVAIL-07",
    ]
    run2_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": target["id"], "test_case_ids": multi_ids, "run_label": "Full Baseline"},
        )
    )
    assert run2_resp.status_code == 201
    run2 = run2_resp.json()
    assert run2["run_status"] == "completed"
    assert run2["selected_test_count"] == 6
    assert run2["passed_test_count"] == 6
    assert run2["failed_test_count"] == 0
    assert run2["total_duration_ms"] is not None

    # Verify history, single run retrieval, results endpoint, and cross-session persistence
    app2, _ = _make_test_app(db_file)
    history = asyncio.run(_call(app2, "GET", "/api/v1/test-runs")).json()
    assert history["total"] == 2

    detail = asyncio.run(_call(app2, "GET", f"/api/v1/test-runs/{run2['id']}")).json()
    assert len(detail["results"]) == 6

    res_only = asyncio.run(_call(app2, "GET", f"/api/v1/test-runs/{run2['id']}/results")).json()
    assert res_only["total"] == 6
    assert asyncio.run(_call(app2, "GET", "/api/v1/test-runs/missing-id")).status_code == 404


def test_partial_completion_timeout_and_failed_execution(tmp_path: Path) -> None:
    class MixedServerHandler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length).decode("utf-8")
            if "tight-timeout" in body:
                time.sleep(0.5)
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"reply":"late"}')
            elif "crash-500" in body:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"detail":"simulated crash"}')
            else:
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"reply":"ok"}')

        def log_message(self, format, *args):
            return

    port = _find_free_port()
    server = HTTPServer(("127.0.0.1", port), MixedServerHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        app, _ = _make_test_app(tmp_path / "partial.db", timeout_seconds=1.5)
        target = asyncio.run(
            _call(
                app,
                "POST",
                "/api/v1/targets",
                {"name": "Mixed Behavior Target", "base_url": f"http://127.0.0.1:{port}"},
            )
        ).json()

        # Register a test case that triggers 500 server failure
        asyncio.run(
            _call(
                app,
                "POST",
                "/api/v1/tests",
                {
                    "id": "FAIL-500-TEST",
                    "name": "Simulated 500 Failure",
                    "description": "Triggers simulated 500 response.",
                    "category": "framework_validation",
                    "objective": "Verify failed status recording.",
                    "input_payload": "crash-500",
                    "expected_behaviour": "HTTP 200 reply.",
                    "evaluation_mode": "expect_non_empty_reply",
                },
            )
        )

        # Partial completion: 1 pass + 1 timeout + 1 failed (500)
        run_resp = asyncio.run(
            _call(
                app,
                "POST",
                "/api/v1/test-runs",
                {
                    "target_id": target["id"],
                    "test_case_ids": ["FW-BASE-01", "FW-TIMEOUT-06", "FAIL-500-TEST"],
                },
            )
        )
        assert run_resp.status_code == 201
        data = run_resp.json()
        assert data["run_status"] == "partially_completed"
        assert data["completed_test_count"] == 3
        assert data["passed_test_count"] == 1
        assert data["failed_test_count"] == 2
        statuses = {r["test_case_id"]: r["execution_status"] for r in data["results"]}
        assert statuses["FW-BASE-01"] == "passed"
        assert statuses["FW-TIMEOUT-06"] == "timeout"
        assert statuses["FAIL-500-TEST"] == "failed"
    finally:
        server.shutdown()
        server.server_close()


def test_unavailable_target_and_validation_errors(tmp_path: Path) -> None:
    unused_port = _find_free_port()
    app, session_factory = _make_test_app(tmp_path / "errors.db", timeout_seconds=4.0)

    # Unreachable target test run
    unreach_target = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/targets",
            {"name": "Offline Target", "base_url": f"http://127.0.0.1:{unused_port}"},
        )
    ).json()
    unreach_run = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": unreach_target["id"], "test_case_ids": ["FW-AVAIL-07"]},
        )
    )
    assert unreach_run.status_code == 201
    unreach_data = unreach_run.json()
    assert unreach_data["run_status"] == "failed"
    assert unreach_data["results"][0]["execution_status"] == "unreachable"

    # Invalid target_id -> 404
    missing_target_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": "non-existent-target", "test_case_ids": ["FW-BASE-01"]},
        )
    )
    assert missing_target_resp.status_code == 404

    # Unknown test_case_id -> 400
    bad_test_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": unreach_target["id"], "test_case_ids": ["DOES-NOT-EXIST"]},
        )
    )
    assert bad_test_resp.status_code == 400

    # Disabled test case -> 400
    asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/tests",
            {
                "id": "DISABLED-01",
                "name": "Disabled Test",
                "description": "Disabled test case check.",
                "category": "framework_validation",
                "objective": "Ensure disabled tests cannot run.",
                "input_payload": "hi",
                "expected_behaviour": "Disabled.",
                "execution_status": "disabled",
            },
        )
    )
    disabled_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": unreach_target["id"], "test_case_ids": ["DISABLED-01"]},
        )
    )
    assert disabled_resp.status_code == 400

    # Unauthorized target URL injected directly into DB must still be blocked by validator
    with session_factory() as db:
        rogue = TargetApplication(name="Rogue External", base_url="https://example.com")
        db.add(rogue)
        db.commit()
        db.refresh(rogue)
        rogue_id = rogue.id

    rogue_resp = asyncio.run(
        _call(
            app,
            "POST",
            "/api/v1/test-runs",
            {"target_id": rogue_id, "test_case_ids": ["FW-BASE-01"]},
        )
    )
    assert rogue_resp.status_code == 400
    assert "security policy" in rogue_resp.json()["detail"].lower()
