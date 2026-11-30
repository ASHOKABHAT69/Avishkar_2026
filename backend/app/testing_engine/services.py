"""Service orchestration and response serializers for Module 2."""

import json
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.connector.models import TargetApplication
from app.core.config import Settings
from app.testing_engine.engine import create_and_execute_test_run
from app.testing_engine.models import TestCase, TestResult, TestRun
from app.testing_engine.schemas import (
    TestResultResponse,
    TestRunCreate,
    TestRunDetailResponse,
    TestRunSummaryResponse,
)
from app.testing_engine.validators import validate_test_run_request


def _parse_json_dict(raw: Optional[str]) -> Optional[Dict[str, Any]]:
    if not raw:
        return None
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, dict) else None
    except json.JSONDecodeError:
        return None


def to_test_result_response(
    result: TestResult,
    case: Optional[TestCase] = None,
) -> TestResultResponse:
    """Serialize ORM TestResult into TestResultResponse."""
    resolved_case = case or result.test_case
    return TestResultResponse(
        id=result.id,
        run_id=result.run_id,
        test_case_id=result.test_case_id,
        test_name=resolved_case.name if resolved_case else None,
        category=resolved_case.category if resolved_case else None,
        target_id=result.target_id,
        input_sent=result.input_sent,
        response_received=result.response_received,
        http_status_code=result.http_status_code,
        execution_status=result.execution_status,
        passed=result.passed,
        evaluation_reason=result.evaluation_reason,
        execution_duration_ms=result.execution_duration_ms,
        error_details=result.error_details,
        evidence=_parse_json_dict(result.evidence_json),
        executed_at=result.executed_at,
    )


def to_test_run_summary(
    run: TestRun,
    target_name: Optional[str] = None,
) -> TestRunSummaryResponse:
    """Serialize ORM TestRun into TestRunSummaryResponse."""
    return TestRunSummaryResponse(
        id=run.id,
        target_id=run.target_id,
        target_name=target_name,
        run_label=run.run_label,
        run_status=run.run_status,
        selected_test_count=run.selected_test_count,
        completed_test_count=run.completed_test_count,
        passed_test_count=run.passed_test_count,
        failed_test_count=run.failed_test_count,
        error_summary=run.error_summary,
        started_at=run.started_at,
        ended_at=run.ended_at,
        total_duration_ms=run.total_duration_ms,
        created_at=run.created_at,
    )


def to_test_run_detail(
    run: TestRun,
    target_name: Optional[str] = None,
) -> TestRunDetailResponse:
    """Serialize ORM TestRun and its child TestResults into TestRunDetailResponse."""
    summary = to_test_run_summary(run, target_name=target_name)
    return TestRunDetailResponse(
        **summary.model_dump(),
        results=[to_test_result_response(r) for r in run.results],
    )


async def start_test_run(
    db: Session,
    payload: TestRunCreate,
    settings: Settings,
) -> TestRunDetailResponse:
    """Validate request, execute test suite via engine, and return detailed run output."""
    target, ordered_cases = validate_test_run_request(db=db, payload=payload, settings=settings)
    run = await create_and_execute_test_run(
        db=db,
        target=target,
        test_cases=ordered_cases,
        settings=settings,
        run_label=payload.run_label,
    )
    loaded = get_test_run_with_results(db=db, run_id=run.id)
    assert loaded is not None
    return to_test_run_detail(loaded, target_name=target.name)


def list_test_runs(db: Session, target_id: Optional[str] = None) -> List[TestRunSummaryResponse]:
    """List historical test runs newest first with target names."""
    stmt = select(TestRun).order_by(TestRun.created_at.desc())
    if target_id:
        stmt = stmt.where(TestRun.target_id == target_id)
    runs = list(db.scalars(stmt).all())

    target_ids = {r.target_id for r in runs}
    name_map: Dict[str, str] = {}
    if target_ids:
        targets = db.query(TargetApplication).filter(TargetApplication.id.in_(target_ids)).all()
        name_map = {t.id: t.name for t in targets}

    return [to_test_run_summary(r, target_name=name_map.get(r.target_id)) for r in runs]


def get_test_run_with_results(db: Session, run_id: str) -> Optional[TestRun]:
    """Retrieve a single TestRun with eager-loaded results and test case metadata."""
    stmt = (
        select(TestRun)
        .options(joinedload(TestRun.results).joinedload(TestResult.test_case))
        .where(TestRun.id == run_id)
    )
    return db.scalars(stmt).unique().first()


def get_test_run_detail(db: Session, run_id: str) -> Optional[TestRunDetailResponse]:
    """Return detailed run response or None if not found."""
    run = get_test_run_with_results(db=db, run_id=run_id)
    if run is None:
        return None
    target = db.get(TargetApplication, run.target_id)
    return to_test_run_detail(run, target_name=target.name if target else None)


def get_test_run_results(db: Session, run_id: str) -> Optional[List[TestResultResponse]]:
    """Return ordered results for a run, or None if run does not exist."""
    run = get_test_run_with_results(db=db, run_id=run_id)
    if run is None:
        return None
    return [to_test_result_response(r) for r in run.results]
