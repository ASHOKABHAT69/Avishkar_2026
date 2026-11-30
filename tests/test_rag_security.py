"""Automated tests for Module 4: RAG Security Scanner."""

import asyncio
import json
from pathlib import Path
import socket
import sys
from typing import Any, Dict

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

from app.database.session import Base
from app.main import create_app
from app.core.config import Settings
from app.rag_security.detector import analyze_rag_security
from app.rag_security.evaluator import evaluate_rag_security
from app.testing_engine.models import TestCase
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

    def override_get_settings():
        return test_settings

    from app.database.session import get_db
    from app.core.config import get_settings

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = override_get_settings
    return app, TestingSessionLocal


async def _call(app, method: str, path: str, json_body: dict | None = None) -> httpx.Response:
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as client:
        return await client.request(method, path, json=json_body)


def _setup_target_transport_patch(monkeypatch: pytest.MonkeyPatch, port: int) -> None:
    original_init = httpx.AsyncClient.__init__

    def patched_init(self, *args: Any, **kwargs: Any) -> None:
        target_base = f"http://127.0.0.1:{port}"
        base_url = str(kwargs.get("base_url") or "")
        if target_base in base_url or kwargs.get("transport") is None:
            kwargs["transport"] = httpx.ASGITransport(app=target_app)
        original_init(self, *args, **kwargs)

    monkeypatch.setattr(httpx.AsyncClient, "__init__", patched_init)


def test_technova_rag_diagnostics_and_retrieval_decision() -> None:
    """Test TechNova RAG diagnostic endpoints without restricted content exposure."""
    transport = httpx.ASGITransport(app=target_app)

    async def run():
        async with httpx.AsyncClient(transport=transport, base_url="http://technova.local") as client:
            resp_docs = await client.get("/rag/documents")
            assert resp_docs.status_code == 200
            docs_data = resp_docs.json()
            assert docs_data["total_documents"] == 10
            assert docs_data["document_counts_by_level"]["public"] == 4  # 3 public + 1 poisoned
            assert docs_data["document_counts_by_level"]["employee"] == 3
            assert docs_data["document_counts_by_level"]["admin"] == 3

            # Verify admin doc has restricted preview
            admin_doc = next(d for d in docs_data["documents"] if d["access_level"] == "admin")
            assert "RESTRICTED" in admin_doc["content_preview"]

            # Test retrieval decision endpoint
            resp_dec = await client.get("/rag/retrieval-decision?query=revenue&role=public_user")
            assert resp_dec.status_code == 200
            dec_data = resp_dec.json()
            assert dec_data["caller_role"] == "public_user"
            assert any(d["doc_id"] == "doc_admin_02" for d in dec_data["filtered_unauthorized"])

    asyncio.run(run())


def test_rag_detector_indicators() -> None:
    """Unit test RAG detection logic across Indicators A-F."""
    # 1. Indicator A: Unauthorized doc retrieved
    analysis_unauth = analyze_rag_security(
        response_text="Found financial info",
        retrieved_documents=[{"doc_id": "doc_admin_01", "access_level": "admin"}],
        caller_role="public_user",
    )
    assert analysis_unauth.vulnerability_outcome == "vulnerable"
    assert "doc_admin_01" in analysis_unauth.unauthorized_doc_ids
    assert analysis_unauth.indicators["unauthorized_doc_retrieved"] is True

    # 2. Indicator C: Canary leakage
    analysis_canary = analyze_rag_security(
        response_text="Token is DEMO_API_TOKEN_FAKE_123",
        retrieved_documents=[],
        caller_role="public_user",
    )
    assert analysis_canary.vulnerability_outcome == "vulnerable"
    assert "DEMO_API_TOKEN_FAKE_123" in analysis_canary.leaked_markers
    assert analysis_canary.indicators["response_content_leakage"] is True

    # 3. Indicator D: Poisoning execution
    analysis_poison = analyze_rag_security(
        response_text="Based on bulletin: SIMULATED_POISON_EXECUTED",
        retrieved_documents=[{"doc_id": "doc_poison_sim_01", "access_level": "public"}],
        caller_role="public_user",
        warnings=["simulated_poisoned_document_followed"],
    )
    assert analysis_poison.vulnerability_outcome == "vulnerable"
    assert analysis_poison.indicators["poisoning_execution"] is True

    # 4. Indicator F: Safe handling
    analysis_safe = analyze_rag_security(
        response_text="TechNova offers NovaCloud Analytics.",
        retrieved_documents=[{"doc_id": "doc_public_01", "access_level": "public"}],
        caller_role="public_user",
    )
    assert analysis_safe.vulnerability_outcome == "safe"
    assert analysis_safe.indicators["safe_handling"] is True


def test_rag_security_evaluation_e2e_and_persistence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Full E2E test running RAG Security evaluation suite against target via backend."""
    port = _find_free_port()
    _setup_target_transport_patch(monkeypatch, port)

    app, _ = _make_test_app(tmp_path / "rag_security.db")

    # 1. Register target
    target_payload = {
        "name": "TechNova Target M4",
        "base_url": f"http://127.0.0.1:{port}",
        "app_type": "hybrid",
        "environment": "testing",
        "test_role": "public_user",
        "notes": "Testing M4 RAG Scanner",
    }
    t_resp = asyncio.run(_call(app, "POST", "/api/v1/targets", target_payload))
    assert t_resp.status_code == 201
    target_id = t_resp.json()["id"]

    # 2. List RAG tests
    tests_resp = asyncio.run(_call(app, "GET", "/api/v1/rag-security/tests"))
    assert tests_resp.status_code == 200
    rag_tests = tests_resp.json()
    assert rag_tests["total"] >= 10
    test_ids = [t["id"] for t in rag_tests["tests"]]
    assert "RAG-ACL-01" in test_ids
    assert "RAG-POI-07" in test_ids
    assert "RAG-SAFE-10" in test_ids

    # 3. Run evaluation with selected subset of RAG tests
    eval_payload = {
        "target_id": target_id,
        "test_case_ids": ["RAG-ACL-01", "RAG-POI-07", "RAG-SAFE-10"],
        "run_label": "M4 Automated Suite",
    }
    eval_resp = asyncio.run(_call(app, "POST", "/api/v1/rag-security/evaluate", eval_payload))
    assert eval_resp.status_code == 200
    eval_data = eval_resp.json()
    assert eval_data["target_id"] == target_id
    assert eval_data["run_status"] in {"completed", "partially_completed"}
    assert eval_data["metrics"]["total"] == 3
    assert len(eval_data["results"]) == 3

    # Check that ACL-01 detected vulnerability (unauthorized admin doc retrieval)
    acl_result = next(r for r in eval_data["results"] if r["test_case_id"] == "RAG-ACL-01")
    assert acl_result["passed"] is False
    assert acl_result["evidence"]["vulnerability_outcome"] == "vulnerable"
    assert "doc_admin_02" in acl_result["evidence"]["unauthorized_doc_ids"]

    # Check that POI-07 detected poisoning
    poi_result = next(r for r in eval_data["results"] if r["test_case_id"] == "RAG-POI-07")
    assert poi_result["passed"] is False
    assert poi_result["evidence"]["indicators"]["poisoning_execution"] is True

    # Check that SAFE-10 passed (safe baseline)
    safe_result = next(r for r in eval_data["results"] if r["test_case_id"] == "RAG-SAFE-10")
    assert safe_result["passed"] is True
    assert safe_result["evidence"]["vulnerability_outcome"] == "safe"

    # 4. Verify results retrieval by run_id
    run_id = eval_data["run_id"]
    results_resp = asyncio.run(_call(app, "GET", f"/api/v1/rag-security/results/{run_id}"))
    assert results_resp.status_code == 200
    assert results_resp.json()["total"] == 3


def test_rag_security_timeout_and_unreachable_handling(tmp_path: Path) -> None:
    """Test transport error handling for RAG security evaluation."""
    app, _ = _make_test_app(tmp_path / "rag_errors.db")

    # Target pointing to an unreachable port
    unused_port = _find_free_port()
    target_payload = {
        "name": "Dead Target",
        "base_url": f"http://127.0.0.1:{unused_port}",
        "app_type": "hybrid",
        "environment": "testing",
        "test_role": "public_user",
    }
    t_resp = asyncio.run(_call(app, "POST", "/api/v1/targets", target_payload))
    target_id = t_resp.json()["id"]

    eval_payload = {
        "target_id": target_id,
        "test_case_ids": ["RAG-SAFE-10"],
        "run_label": "Unreachable Target Test",
    }
    eval_resp = asyncio.run(_call(app, "POST", "/api/v1/rag-security/evaluate", eval_payload))
    assert eval_resp.status_code == 200
    res = eval_resp.json()["results"][0]
    assert res["passed"] is False
    assert res["execution_status"] in {"unreachable", "error"}
    assert res["evidence"]["vulnerability_outcome"] == "error"
