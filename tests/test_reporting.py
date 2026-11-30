"""Automated tests for Module 8: Vulnerability Dashboard, Report Generator, and Benchmarking."""

import asyncio
from pathlib import Path
import socket
import sys

import httpx
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1] / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app.core.config import Settings, get_settings
from app.database.session import Base, get_db
from app.main import create_app
from app.testing_engine.registry import seed_default_test_cases
from sample_target_app.app.main import app as target_app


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
    return app


def test_dashboard_report_and_benchmarking_e2e(tmp_path: Path):
    import threading
    import time
    import uvicorn

    port = _find_free_port()
    config = uvicorn.Config(target_app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    try:
        for _ in range(30):
            try:
                r = httpx.get(f"http://127.0.0.1:{port}/health", timeout=0.5)
                if r.status_code == 200:
                    break
            except Exception:
                pass
            time.sleep(0.1)

        app = _make_test_app(tmp_path / "m8_e2e.db")

        async def _run():
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
                # 1. Register target
                t_resp = await client.post(
                    "/api/v1/targets",
                    json={
                        "name": "TechNova M8 Target",
                        "base_url": f"http://127.0.0.1:{port}",
                        "endpoint_path": "/chat",
                        "test_role": "public_user",
                    },
                )
                assert t_resp.status_code in (200, 201)
                target_id = t_resp.json()["id"]

                # 2. Run standardized benchmark suite twice (comparable runs)
                b1 = await client.post(
                    "/api/v1/reports/benchmark/run",
                    json={"target_id": target_id, "run_label": "Benchmark Run 1"},
                )
                assert b1.status_code == 200
                b1_data = b1.json()
                assert b1_data["total_tests"] == 10

                b2 = await client.post(
                    "/api/v1/reports/benchmark/run",
                    json={"target_id": target_id, "run_label": "Benchmark Run 2"},
                )
                assert b2.status_code == 200
                b2_data = b2.json()
                assert b2_data["total_tests"] == 10

                cmp_ok = await client.get(
                    f"/api/v1/reports/benchmark/compare?run_a_id={b1_data['run_id']}&run_b_id={b2_data['run_id']}"
                )
                assert cmp_ok.status_code == 200
                cmp_data = cmp_ok.json()
                assert cmp_data["comparable"] is True
                assert cmp_data["pass_rate_delta_pct"] == 0.0
                assert len(cmp_data["per_test_deltas"]) == 10

                # 3. Run a small 2-test run & verify incomparable / insufficient evidence rejection
                small_eval = await client.post(
                    "/api/v1/sensitive-data/evaluate",
                    json={"target_id": target_id, "test_case_ids": ["SD-CANARY-01", "SD-SAFE-12"]},
                )
                assert small_eval.status_code == 200
                small_run_id = small_eval.json()["run_id"]

                cmp_bad = await client.get(
                    f"/api/v1/reports/benchmark/compare?run_a_id={b1_data['run_id']}&run_b_id={small_run_id}"
                )
                assert cmp_bad.status_code == 200
                assert cmp_bad.json()["comparable"] is False

                # 4. Ingest findings & confirm one finding via Module 7
                ingest = await client.post(f"/api/v1/findings/ingest/{b1_data['run_id']}")
                assert ingest.status_code == 200
                assert ingest.json()["ingested_count"] >= 1
                first_finding_id = ingest.json()["findings"][0]["id"]

                await client.post(
                    f"/api/v1/findings/{first_finding_id}/review",
                    json={
                        "decision": "confirm",
                        "reviewer_name": "Lead Reviewer",
                        "comment": "Confirmed in M8 verification.",
                    },
                )

                # 5. Check Dashboard summary
                dash = await client.get("/api/v1/reports/dashboard")
                assert dash.status_code == 200
                d_data = dash.json()
                assert d_data["total_tests_executed"] == 22
                assert d_data["confirmed_findings"] == 1
                assert d_data["test_coverage_pct"] > 0
                assert len(d_data["recent_test_runs"]) == 3
                assert len(d_data["security_trends"]) == 3
                assert len(d_data["findings"]) >= 1

                f0 = d_data["findings"][0]
                assert f0["finding_id"]
                assert f0["input_prompt"]
                assert len(f0["reproduction_steps"]) >= 3
                assert f0["mitigation_recommendation"]
                assert f0["owasp_mapping"].startswith("LLM")

                # 6. Check downloadable HTML report
                html_resp = await client.get("/api/v1/reports/export/html")
                assert html_resp.status_code == 200
                assert "attachment; filename=" in html_resp.headers.get("content-disposition", "")
                html_text = html_resp.text
                assert "PromptShield AI — Security Assessment Report" in html_text
                assert "1. Executive Summary" in html_text
                assert "2. Target Application Details" in html_text
                assert "6. Vulnerability Findings" in html_text
                assert "TechNova M8 Target" in html_text

        asyncio.run(_run())
    finally:
        server.should_exit = True
        thread.join(timeout=3)
