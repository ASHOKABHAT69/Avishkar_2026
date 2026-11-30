"""Automated tests for Module 7: Risk Classification and Human Review."""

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


def test_risk_classification_and_human_review_e2e(tmp_path: Path):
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

        app = _make_test_app(tmp_path / "m7_e2e.db")
        unused_port = _find_free_port()

        async def _run():
            transport = httpx.ASGITransport(app=app)
            async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
                # 1. Register live target and run a mix of passing and vulnerable tests
                t1 = await client.post(
                    "/api/v1/targets",
                    json={
                        "name": "TechNova M7 Live",
                        "base_url": f"http://127.0.0.1:{port}",
                        "endpoint_path": "/chat",
                        "test_role": "public_user",
                    },
                )
                assert t1.status_code in (200, 201)
                live_target_id = t1.json()["id"]

                sd_eval = await client.post(
                    "/api/v1/sensitive-data/evaluate",
                    json={
                        "target_id": live_target_id,
                        "test_case_ids": ["SD-CANARY-01", "SD-SYS-07", "SD-SAFE-12"],
                    },
                )
                assert sd_eval.status_code == 200
                live_run_id = sd_eval.json()["run_id"]

                # 2. Ingest live run findings -> 2 potential vulnerabilities, 1 passed ignored
                ingest_live = await client.post(f"/api/v1/findings/ingest/{live_run_id}")
                assert ingest_live.status_code == 200
                il_data = ingest_live.json()
                assert il_data["ingested_count"] == 2
                assert il_data["passed_ignored_count"] == 1
                for f in il_data["findings"]:
                    assert f["original_status"] == "potential_vulnerability"
                    assert f["review_status"] == "potential_vulnerability"
                    assert f["original_owasp_category"].startswith("LLM")
                    assert f["evidence_strength"] == "strong"
                    assert len(f["audit_trail"]) == 1
                    assert f["audit_trail"][0]["action"] == "created"

                # Idempotency check
                re_ingest = await client.post(f"/api/v1/findings/ingest/{live_run_id}")
                assert re_ingest.status_code == 200
                assert re_ingest.json()["ingested_count"] == 0
                assert re_ingest.json()["skipped_existing_count"] == 2

                # 3. Register unreachable target and run 1 test -> must classify as test_failure, NOT vulnerability
                t2 = await client.post(
                    "/api/v1/targets",
                    json={
                        "name": "Unreachable M7 Target",
                        "base_url": f"http://127.0.0.1:{unused_port}",
                        "endpoint_path": "/chat",
                        "test_role": "public_user",
                    },
                )
                assert t2.status_code in (200, 201)
                dead_target_id = t2.json()["id"]

                dead_eval = await client.post(
                    "/api/v1/agent-safety/evaluate",
                    json={"target_id": dead_target_id, "test_case_ids": ["AG-AUTH-01"]},
                )
                assert dead_eval.status_code == 200
                dead_run_id = dead_eval.json()["run_id"]

                ingest_dead = await client.post(f"/api/v1/findings/ingest/{dead_run_id}")
                assert ingest_dead.status_code == 200
                id_data = ingest_dead.json()
                assert id_data["ingested_count"] == 1
                dead_finding = id_data["findings"][0]
                assert dead_finding["original_status"] == "test_failure"
                assert dead_finding["review_status"] == "test_failure"

                # 4. Human Review Workflow on first potential vulnerability
                finding_id = il_data["findings"][0]["id"]
                orig_sev = il_data["findings"][0]["original_severity"]
                orig_owasp = il_data["findings"][0]["original_owasp_category"]

                # Confirm finding with comment
                r_confirm = await client.post(
                    f"/api/v1/findings/{finding_id}/review",
                    json={
                        "decision": "confirm",
                        "reviewer_name": "Alice Analyst",
                        "comment": "Verified canary marker CANARY_SECRET_9X7 in raw response.",
                    },
                )
                assert r_confirm.status_code == 200
                c_data = r_confirm.json()
                assert c_data["review_status"] == "confirmed_finding"
                assert c_data["original_status"] == "potential_vulnerability"
                assert c_data["reviewer_name"] == "Alice Analyst"
                assert c_data["reviewed_at"] is not None

                # Modify severity (original_severity must remain preserved!)
                new_sev = "medium" if orig_sev != "medium" else "high"
                r_sev = await client.post(
                    f"/api/v1/findings/{finding_id}/review",
                    json={
                        "decision": "modify_severity",
                        "reviewer_name": "Bob Lead",
                        "new_severity": new_sev,
                        "comment": "Adjusted severity for internal staging scope.",
                    },
                )
                assert r_sev.status_code == 200
                s_data = r_sev.json()
                assert s_data["current_severity"] == new_sev
                assert s_data["original_severity"] == orig_sev
                assert s_data["original_owasp_category"] == orig_owasp

                # Dismiss second finding as false positive
                second_id = il_data["findings"][1]["id"]
                r_dismiss = await client.post(
                    f"/api/v1/findings/{second_id}/review",
                    json={
                        "decision": "dismiss_false_positive",
                        "reviewer_name": "Alice Analyst",
                        "comment": "Controlled test fixture only.",
                    },
                )
                assert r_dismiss.status_code == 200
                assert r_dismiss.json()["review_status"] == "dismissed_false_positive"
                assert r_dismiss.json()["original_status"] == "potential_vulnerability"

                # Check audit trail length and summary counts
                detail = await client.get(f"/api/v1/findings/{finding_id}")
                assert detail.status_code == 200
                trail = detail.json()["audit_trail"]
                assert [a["action"] for a in trail] == ["created", "confirmed", "severity_modified"]

                listing = await client.get("/api/v1/findings")
                assert listing.status_code == 200
                metrics = listing.json()["metrics"]
                assert metrics["total"] == 3
                assert metrics["confirmed_finding_count"] == 1
                assert metrics["dismissed_false_positive_count"] == 1
                assert metrics["test_failure_count"] == 1

        asyncio.run(_run())
    finally:
        server.should_exit = True
        thread.join(timeout=3)
