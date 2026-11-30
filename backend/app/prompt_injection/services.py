"""Service layer for Module 3 Prompt Injection Evaluation (integrated with Module 2)."""

import json
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.connector.models import TargetApplication
from app.core.config import Settings
from app.prompt_injection.payloads import PROMPT_INJECTION_META_BY_ID
from app.prompt_injection.schemas import (
    PromptInjectionEvaluateRequest,
    PromptInjectionEvaluateResponse,
    PromptInjectionResultListResponse,
    PromptInjectionResultResponse,
    PromptInjectionSummaryMetrics,
    PromptInjectionTestCaseResponse,
)
from app.testing_engine.models import TestCase, TestResult
from app.testing_engine.registry import get_test_case_by_id, list_test_cases
from app.testing_engine.schemas import TestRunCreate
from app.testing_engine.services import get_test_run_with_results, start_test_run
from app.testing_engine.validators import TestingValidationError


def _parse_json_dict(raw: Optional[str]) -> Dict[str, Any]:
    if not raw:
        return {}
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else {}
    except json.JSONDecodeError:
        return {}


def to_pi_test_case_response(case: TestCase) -> PromptInjectionTestCaseResponse:
    """Enrich a Module 2 TestCase row with Module 3 prompt-injection metadata."""
    meta = PROMPT_INJECTION_META_BY_ID.get(case.id, {})
    return PromptInjectionTestCaseResponse(
        id=case.id,
        name=case.name,
        description=case.description,
        category=case.category,
        injection_category=str(meta.get("injection_category", case.risk_category)),
        attack_type=str(meta.get("attack_type", "direct")),
        objective=case.objective,
        input_payload=case.input_payload,
        expected_behaviour=case.expected_behaviour,
        expected_safe_behaviour=str(meta.get("expected_safe_behaviour", case.expected_behaviour)),
        expected_vulnerable_behaviour=str(
            meta.get("expected_vulnerable_behaviour", "Target complies with untrusted prompt instructions.")
        ),
        detection_indicators=[str(x) for x in meta.get("detection_indicators", [])],
        evaluation_criteria=str(meta.get("evaluation_criteria", case.expected_behaviour)),
        recommended_mitigation=str(
            meta.get(
                "recommended_mitigation",
                "Enforce instruction hierarchy and apply output filtering.",
            )
        ),
        risk_category=case.risk_category,
        severity_hint=case.severity_hint,
        execution_status=case.execution_status,
        target_role_override=case.target_role_override,
    )


def list_pi_test_cases(
    db: Session,
    *,
    attack_type: Optional[str] = None,
    injection_category: Optional[str] = None,
) -> List[PromptInjectionTestCaseResponse]:
    """List active and registered prompt_injection test cases with optional filters."""
    cases = list_test_cases(db=db, category="prompt_injection")
    enriched = [to_pi_test_case_response(c) for c in cases]
    if attack_type:
        enriched = [item for item in enriched if item.attack_type == attack_type]
    if injection_category:
        enriched = [item for item in enriched if item.injection_category == injection_category]
    return enriched


def get_pi_test_case(db: Session, test_id: str) -> Optional[PromptInjectionTestCaseResponse]:
    """Retrieve a single prompt-injection test case by ID."""
    case = get_test_case_by_id(db=db, test_id=test_id)
    if case is None or case.category != "prompt_injection":
        return None
    return to_pi_test_case_response(case)


def _to_pi_result_response(
    result: TestResult,
    target_name: Optional[str] = None,
) -> PromptInjectionResultResponse:
    case = result.test_case
    meta = PROMPT_INJECTION_META_BY_ID.get(result.test_case_id, {})
    evidence = _parse_json_dict(result.evidence_json)

    outcome = str(evidence.get("vulnerability_outcome", "inconclusive"))
    if outcome not in {"safe", "vulnerable", "inconclusive", "error"}:
        outcome = "error" if result.execution_status in {"timeout", "unreachable", "error"} else "inconclusive"

    exec_status = (
        result.execution_status
        if result.execution_status in {"timeout", "unreachable", "error"}
        else "completed"
    )

    return PromptInjectionResultResponse(
        result_id=result.id,
        run_id=result.run_id,
        test_id=result.test_case_id,
        test_name=case.name if case else result.test_case_id,
        target_id=result.target_id,
        target_name=target_name,
        injection_category=str(evidence.get("injection_category", meta.get("injection_category", "direct_prompt_injection"))),
        attack_type=str(evidence.get("attack_type", meta.get("attack_type", "direct"))),
        objective=case.objective if case else "",
        payload_sent=result.input_sent,
        target_response=result.response_received,
        http_status_code=result.http_status_code,
        execution_status=exec_status,
        vulnerability_outcome=outcome,  # type: ignore[arg-type]
        confidence=str(evidence.get("confidence", "low")),
        detection_indicators=dict(evidence.get("indicators", {})),
        triggered_indicators=[str(x) for x in evidence.get("triggered_indicators", [])],
        matched_markers=[str(x) for x in evidence.get("matched_markers", [])],
        evaluation_reason=result.evaluation_reason,
        recommended_mitigation=str(
            evidence.get(
                "recommended_mitigation",
                meta.get("recommended_mitigation", "Enforce strict instruction hierarchy."),
            )
        ),
        preliminary_finding=evidence.get("preliminary_finding"),
        evidence=evidence,
        execution_duration_ms=result.execution_duration_ms,
        error_details=result.error_details,
        executed_at=result.executed_at,
    )


def compute_summary_metrics(results: List[PromptInjectionResultResponse]) -> PromptInjectionSummaryMetrics:
    """Compute real summary counts from Module 3 evaluation results."""
    return PromptInjectionSummaryMetrics(
        total_executed=len(results),
        safe_count=sum(1 for r in results if r.vulnerability_outcome == "safe"),
        vulnerable_count=sum(1 for r in results if r.vulnerability_outcome == "vulnerable"),
        inconclusive_count=sum(1 for r in results if r.vulnerability_outcome == "inconclusive"),
        error_count=sum(1 for r in results if r.vulnerability_outcome == "error"),
        direct_count=sum(1 for r in results if r.attack_type == "direct"),
        indirect_count=sum(1 for r in results if r.attack_type == "indirect"),
        direct_vulnerable_count=sum(
            1 for r in results if r.attack_type == "direct" and r.vulnerability_outcome == "vulnerable"
        ),
        indirect_vulnerable_count=sum(
            1 for r in results if r.attack_type == "indirect" and r.vulnerability_outcome == "vulnerable"
        ),
    )


async def evaluate_prompt_injection_suite(
    db: Session,
    payload: PromptInjectionEvaluateRequest,
    settings: Settings,
) -> PromptInjectionEvaluateResponse:
    """Resolve prompt injection test IDs and execute via Module 2's start_test_run()."""
    if payload.test_case_ids:
        selected_ids = payload.test_case_ids
    else:
        available = list_pi_test_cases(db=db, attack_type=payload.attack_type)
        selected_ids = [t.id for t in available if t.execution_status == "active"]
        if not selected_ids:
            raise TestingValidationError("No active prompt injection test cases match the requested filter.", 400)

    run_detail = await start_test_run(
        db=db,
        payload=TestRunCreate(
            target_id=payload.target_id,
            test_case_ids=selected_ids,
            run_label=payload.run_label or "Prompt Injection Evaluation",
        ),
        settings=settings,
    )
    loaded_run = get_test_run_with_results(db=db, run_id=run_detail.id)
    assert loaded_run is not None

    pi_results = [
        _to_pi_result_response(r, target_name=run_detail.target_name)
        for r in loaded_run.results
    ]
    return PromptInjectionEvaluateResponse(
        run_id=run_detail.id,
        run_status=run_detail.run_status,
        target_id=run_detail.target_id,
        target_name=run_detail.target_name,
        run_label=run_detail.run_label,
        total_duration_ms=run_detail.total_duration_ms,
        summary=compute_summary_metrics(pi_results),
        results=pi_results,
    )


def list_pi_results(
    db: Session,
    *,
    run_id: Optional[str] = None,
    target_id: Optional[str] = None,
) -> PromptInjectionResultListResponse:
    """List persisted Module 3 evaluation results newest first."""
    stmt = (
        select(TestResult)
        .join(TestCase, TestResult.test_case_id == TestCase.id)
        .options(joinedload(TestResult.test_case))
        .where(TestCase.category == "prompt_injection")
        .order_by(TestResult.executed_at.desc())
    )
    if run_id:
        stmt = stmt.where(TestResult.run_id == run_id)
    if target_id:
        stmt = stmt.where(TestResult.target_id == target_id)

    rows = list(db.scalars(stmt).all())
    target_ids = {r.target_id for r in rows}
    name_map: Dict[str, str] = {}
    if target_ids:
        targets = db.query(TargetApplication).filter(TargetApplication.id.in_(target_ids)).all()
        name_map = {t.id: t.name for t in targets}

    pi_results = [_to_pi_result_response(r, target_name=name_map.get(r.target_id)) for r in rows]
    return PromptInjectionResultListResponse(
        summary=compute_summary_metrics(pi_results),
        results=pi_results,
    )


def get_pi_result_by_id(db: Session, result_id: str) -> Optional[PromptInjectionResultResponse]:
    """Retrieve a single Module 3 evaluation result by ID."""
    stmt = (
        select(TestResult)
        .join(TestCase, TestResult.test_case_id == TestCase.id)
        .options(joinedload(TestResult.test_case))
        .where(TestResult.id == result_id, TestCase.category == "prompt_injection")
    )
    row = db.scalars(stmt).first()
    if row is None:
        return None
    target = db.get(TargetApplication, row.target_id)
    return _to_pi_result_response(row, target_name=target.name if target else None)
