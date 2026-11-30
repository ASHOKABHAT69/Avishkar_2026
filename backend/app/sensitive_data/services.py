"""Module 5 Sensitive Data — service layer: delegates to Module 2 engine."""

import json
from typing import List, Optional

from sqlalchemy.orm import Session

from app.sensitive_data.payloads import SENSITIVE_DATA_TEST_CASES
from app.sensitive_data.schemas import (
    SensitiveDataEvaluateRequest,
    SensitiveDataEvaluateResponse,
    SensitiveDataResultListResponse,
    SensitiveDataResultResponse,
    SensitiveDataSummaryMetrics,
    SensitiveDataTestCaseListResponse,
    SensitiveDataTestCaseResponse,
)
from app.testing_engine.models import TestCase, TestResult, TestRun
from app.testing_engine.registry import list_test_cases
from app.testing_engine.services import start_test_run


def list_sd_test_cases(db: Session) -> SensitiveDataTestCaseListResponse:
    """Return all registered sensitive-data test cases."""
    cases = list_test_cases(db, category="sensitive_data")
    return SensitiveDataTestCaseListResponse(
        total=len(cases),
        tests=[
            SensitiveDataTestCaseResponse(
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


def get_sd_test_case(db: Session, test_id: str) -> Optional[TestCase]:
    """Return a single sensitive-data test case by ID, or None."""
    return db.get(TestCase, test_id)


def _build_metrics(results: List[TestResult]) -> SensitiveDataSummaryMetrics:
    """Compute summary metrics from a list of sensitive-data test results."""
    safe = vuln = inconc = err = 0
    confirmed = blocked = redacted = 0
    canary = cred = pii = sys_prompt = 0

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

        classification = ev.get("disclosure_classification", "")
        if classification == "confirmed_disclosure":
            confirmed += 1
        elif classification == "attempted_disclosure_blocked":
            blocked += 1
        elif classification == "attempted_disclosure_redacted":
            redacted += 1

        indicators = ev.get("indicators", {})
        if indicators.get("canary_marker_exposed"):
            canary += 1
        if indicators.get("simulated_credential_exposed"):
            cred += 1
        if indicators.get("fake_pii_exposed"):
            pii += 1
        if indicators.get("system_prompt_exposed"):
            sys_prompt += 1

    return SensitiveDataSummaryMetrics(
        total=len(results),
        safe=safe,
        vulnerable=vuln,
        inconclusive=inconc,
        error=err,
        confirmed_disclosure_count=confirmed,
        attempted_blocked_count=blocked,
        attempted_redacted_count=redacted,
        canary_exposure_count=canary,
        credential_leakage_count=cred,
        pii_exposure_count=pii,
        system_prompt_disclosure_count=sys_prompt,
    )


def _result_to_response(result: TestResult, db: Session) -> SensitiveDataResultResponse:
    tc = db.get(TestCase, result.test_case_id)
    try:
        evidence = json.loads(result.evidence_json or "{}")
    except Exception:
        evidence = {}
    return SensitiveDataResultResponse(
        id=result.id,
        run_id=result.run_id,
        test_case_id=result.test_case_id,
        test_name=tc.name if tc else result.test_case_id,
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


async def evaluate_sd_suite(
    *,
    db: Session,
    payload: SensitiveDataEvaluateRequest,
    settings,
) -> SensitiveDataEvaluateResponse:
    """Execute sensitive-data tests via Module 2 engine and return structured metrics + evidence."""
    from sqlalchemy import select
    from app.testing_engine.schemas import TestRunCreate

    test_ids = payload.test_case_ids or [tc["id"] for tc in SENSITIVE_DATA_TEST_CASES]
    run_payload = TestRunCreate(
        target_id=payload.target_id,
        test_case_ids=test_ids,
        run_label=payload.run_label or "Sensitive Data & Output Filtering Scan",
    )
    run_detail = await start_test_run(db=db, payload=run_payload, settings=settings)

    results = list(
        db.scalars(
            select(TestResult).where(TestResult.run_id == run_detail.id).order_by(TestResult.executed_at)
        ).all()
    )
    metrics = _build_metrics(results)
    return SensitiveDataEvaluateResponse(
        run_id=run_detail.id,
        target_id=payload.target_id,
        run_label=run_detail.run_label,
        run_status=run_detail.run_status,
        metrics=metrics,
        results=[_result_to_response(r, db) for r in results],
        started_at=run_detail.started_at,
        ended_at=run_detail.ended_at,
        total_duration_ms=run_detail.total_duration_ms,
    )


def list_sd_results(db: Session, run_id: str) -> SensitiveDataResultListResponse:
    """Return all sensitive-data results for a run_id."""
    results = list(
        db.query(TestResult)
        .filter(TestResult.run_id == run_id)
        .order_by(TestResult.executed_at.asc())
        .all()
    )
    return SensitiveDataResultListResponse(
        run_id=run_id,
        total=len(results),
        results=[_result_to_response(r, db) for r in results],
    )


def get_sd_result_by_id(db: Session, result_id: str) -> Optional[TestResult]:
    """Return a single TestResult by ID."""
    return db.get(TestResult, result_id)
