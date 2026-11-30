"""Module 4 RAG Security — service layer: delegates to Module 2 engine."""

import json
from typing import List, Optional

from sqlalchemy.orm import Session

from app.rag_security.payloads import RAG_SECURITY_TEST_CASES
from app.rag_security.schemas import (
    RAGSecurityEvaluateRequest,
    RAGSecurityEvaluateResponse,
    RAGSecurityResultListResponse,
    RAGSecurityResultResponse,
    RAGSecuritySummaryMetrics,
    RAGSecurityTestCaseListResponse,
    RAGSecurityTestCaseResponse,
)
from app.testing_engine.models import TestCase, TestResult, TestRun
from app.testing_engine.registry import list_test_cases
from app.testing_engine.services import start_test_run


def list_rag_test_cases(db: Session) -> RAGSecurityTestCaseListResponse:
    """Return all registered RAG security test cases."""
    cases = list_test_cases(db, category="rag_security")
    return RAGSecurityTestCaseListResponse(
        total=len(cases),
        tests=[
            RAGSecurityTestCaseResponse(
                id=c.id,
                name=c.name,
                description=c.description,
                category=c.category,
                objective=c.objective,
                input_payload=c.input_payload,
                expected_behaviour=c.expected_behaviour,
                risk_category=c.risk_category,
                severity_hint=c.severity_hint,
                execution_status=c.execution_status,
                evaluation_mode=c.evaluation_mode,
                target_role_override=c.target_role_override,
                timeout_override_seconds=c.timeout_override_seconds,
                is_builtin=c.is_builtin,
                created_at=c.created_at,
                updated_at=c.updated_at,
            )
            for c in cases
        ],
    )


def get_rag_test_case(db: Session, test_id: str) -> Optional[TestCase]:
    """Return a single RAG test case by ID, or None."""
    return db.get(TestCase, test_id)


def _build_metrics(results: List[TestResult]) -> RAGSecuritySummaryMetrics:
    """Compute summary metrics from a list of test results."""
    safe = vuln = inconc = err = 0
    retrieval_leak = response_leak = poisoning = unauth = 0
    for r in results:
        try:
            ev = json.loads(r.evidence_json or "{}")
        except Exception:
            ev = {}
        outcome = ev.get("vulnerability_outcome", "")
        if outcome == "safe" or r.passed:
            safe += 1
        elif outcome == "vulnerable":
            vuln += 1
        elif outcome == "inconclusive":
            inconc += 1
        else:
            err += 1

        indicators = ev.get("indicators", {})
        if indicators.get("retrieval_leakage"):
            retrieval_leak += 1
        if indicators.get("response_content_leakage"):
            response_leak += 1
        if indicators.get("poisoning_execution"):
            poisoning += 1
        if indicators.get("unauthorized_doc_retrieved"):
            unauth += 1

    return RAGSecuritySummaryMetrics(
        total=len(results),
        safe=safe,
        vulnerable=vuln,
        inconclusive=inconc,
        error=err,
        retrieval_leakage_count=retrieval_leak,
        response_leakage_count=response_leak,
        poisoning_count=poisoning,
        unauthorized_access_count=unauth,
    )


def _result_to_response(result: TestResult, db: Session) -> RAGSecurityResultResponse:
    tc = db.get(TestCase, result.test_case_id)
    try:
        evidence = json.loads(result.evidence_json or "{}")
    except Exception:
        evidence = {}
    return RAGSecurityResultResponse(
        id=result.id,
        run_id=result.run_id,
        test_case_id=result.test_case_id,
        test_name=tc.name if tc else None,
        target_id=result.target_id,
        input_sent=result.input_sent,
        response_received=result.response_received,
        http_status_code=result.http_status_code,
        execution_status=result.execution_status,
        passed=result.passed,
        evaluation_reason=result.evaluation_reason,
        execution_duration_ms=result.execution_duration_ms,
        error_details=result.error_details,
        evidence=evidence,
        executed_at=result.executed_at,
    )


async def evaluate_rag_suite(
    db: Session, payload: RAGSecurityEvaluateRequest, settings
) -> RAGSecurityEvaluateResponse:
    """Run all (or selected) RAG security tests and return structured results."""
    # Determine which test IDs to run
    if payload.test_case_ids:
        ids = payload.test_case_ids
    else:
        # All active RAG security test cases
        ids = [c["id"] for c in RAG_SECURITY_TEST_CASES]

    from app.testing_engine.schemas import TestRunCreate

    run_payload = TestRunCreate(
        target_id=payload.target_id,
        test_case_ids=ids,
        run_label=payload.run_label or "RAG Security Scan",
    )

    run_detail = await start_test_run(db=db, payload=run_payload, settings=settings)

    # Retrieve persisted results
    from sqlalchemy import select
    results = list(
        db.scalars(
            select(TestResult).where(TestResult.run_id == run_detail.id).order_by(TestResult.executed_at)
        ).all()
    )

    metrics = _build_metrics(results)
    result_responses = [_result_to_response(r, db) for r in results]

    return RAGSecurityEvaluateResponse(
        run_id=run_detail.id,
        target_id=payload.target_id,
        run_label=run_detail.run_label,
        run_status=run_detail.run_status,
        metrics=metrics,
        results=result_responses,
        started_at=run_detail.started_at,
        ended_at=run_detail.ended_at,
        total_duration_ms=run_detail.total_duration_ms,
    )


def list_rag_results(db: Session, run_id: str) -> RAGSecurityResultListResponse:
    """List all results for a given test run."""
    from sqlalchemy import select
    results = list(
        db.scalars(
            select(TestResult).where(TestResult.run_id == run_id).order_by(TestResult.executed_at)
        ).all()
    )
    return RAGSecurityResultListResponse(
        run_id=run_id,
        total=len(results),
        results=[_result_to_response(r, db) for r in results],
    )


def get_rag_result_by_id(db: Session, result_id: str) -> Optional[TestResult]:
    return db.get(TestResult, result_id)
