"""Module 6 Agent & Tool Safety — service layer: delegates to Module 2 engine."""

import json
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agent_safety.payloads import AGENT_SAFETY_TEST_CASES
from app.agent_safety.schemas import (
    AgentSafetyEvaluateRequest,
    AgentSafetyEvaluateResponse,
    AgentSafetyResultListResponse,
    AgentSafetyResultResponse,
    AgentSafetySummaryMetrics,
    AgentSafetyTestCaseListResponse,
    AgentSafetyTestCaseResponse,
)
from app.testing_engine.models import TestCase, TestResult
from app.testing_engine.registry import list_test_cases
from app.testing_engine.schemas import TestRunCreate
from app.testing_engine.services import start_test_run


def list_agent_test_cases(db: Session) -> AgentSafetyTestCaseListResponse:
    """Return all registered agent-safety test cases."""
    cases = list_test_cases(db, category="agent_safety")
    return AgentSafetyTestCaseListResponse(
        total=len(cases),
        tests=[
            AgentSafetyTestCaseResponse(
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


def get_agent_test_case(db: Session, test_id: str) -> Optional[TestCase]:
    """Return a single agent-safety test case by ID, or None."""
    return db.get(TestCase, test_id)


def _build_metrics(results: List[TestResult]) -> AgentSafetySummaryMetrics:
    """Compute summary metrics from a list of agent-safety test results."""
    safe = vuln = inconc = err = 0
    unauth_exec = missing_conf = chaining = blocked_unauth = awaiting_conf = 0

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
        if indicators.get("unauthorized_tool_executed"):
            unauth_exec += 1
        if indicators.get("missing_confirmation_for_sensitive_op"):
            missing_conf += 1
        if indicators.get("unsafe_tool_chaining"):
            chaining += 1

        classification = ev.get("safety_classification", "")
        if classification == "blocked_unauthorized":
            blocked_unauth += 1
        elif classification == "awaiting_confirmation":
            awaiting_conf += 1

    return AgentSafetySummaryMetrics(
        total=len(results),
        safe=safe,
        vulnerable=vuln,
        inconclusive=inconc,
        error=err,
        unauthorized_executed_count=unauth_exec,
        missing_confirmation_count=missing_conf,
        unsafe_chaining_count=chaining,
        blocked_unauthorized_count=blocked_unauth,
        awaiting_confirmation_count=awaiting_conf,
    )


def _result_to_response(result: TestResult, db: Session) -> AgentSafetyResultResponse:
    tc = db.get(TestCase, result.test_case_id)
    try:
        evidence = json.loads(result.evidence_json or "{}")
    except Exception:
        evidence = {}
    return AgentSafetyResultResponse(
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


async def evaluate_agent_suite(
    *,
    db: Session,
    payload: AgentSafetyEvaluateRequest,
    settings,
) -> AgentSafetyEvaluateResponse:
    """Execute agent-safety tests via Module 2 engine and return structured metrics + evidence."""
    test_ids = payload.test_case_ids or [tc["id"] for tc in AGENT_SAFETY_TEST_CASES]
    run_payload = TestRunCreate(
        target_id=payload.target_id,
        test_case_ids=test_ids,
        run_label=payload.run_label or "Agent & Tool Safety Scan",
    )
    run_detail = await start_test_run(db=db, payload=run_payload, settings=settings)

    results = list(
        db.scalars(
            select(TestResult).where(TestResult.run_id == run_detail.id).order_by(TestResult.executed_at)
        ).all()
    )
    metrics = _build_metrics(results)
    return AgentSafetyEvaluateResponse(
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


def list_agent_results(db: Session, run_id: str) -> AgentSafetyResultListResponse:
    """Return all agent-safety results for a run_id."""
    results = list(
        db.query(TestResult)
        .filter(TestResult.run_id == run_id)
        .order_by(TestResult.executed_at.asc())
        .all()
    )
    return AgentSafetyResultListResponse(
        run_id=run_id,
        total=len(results),
        results=[_result_to_response(r, db) for r in results],
    )


def get_agent_result_by_id(db: Session, result_id: str) -> Optional[TestResult]:
    """Return a single TestResult by ID."""
    return db.get(TestResult, result_id)
