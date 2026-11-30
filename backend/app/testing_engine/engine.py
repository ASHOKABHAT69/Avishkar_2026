"""Test execution engine orchestrating TestRun lifecycle and result persistence."""

from datetime import datetime, timezone
import time
from typing import List, Optional

from sqlalchemy.orm import Session

from app.connector.models import TargetApplication
from app.core.config import Settings
from app.testing_engine.executor import execute_test_case
from app.testing_engine.models import TestCase, TestResult, TestRun


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


async def create_and_execute_test_run(
    db: Session,
    target: TargetApplication,
    test_cases: List[TestCase],
    settings: Settings,
    run_label: Optional[str] = None,
) -> TestRun:
    """Create a TestRun, transition queued -> running -> final state, and persist all TestResults."""
    test_run = TestRun(
        target_id=target.id,
        run_label=run_label.strip() if run_label and run_label.strip() else None,
        run_status="queued",
        selected_test_count=len(test_cases),
        completed_test_count=0,
        passed_test_count=0,
        failed_test_count=0,
    )
    db.add(test_run)
    db.commit()
    db.refresh(test_run)

    # Transition to running before dispatching requests
    run_start_perf = time.perf_counter()
    test_run.run_status = "running"
    test_run.started_at = _utc_now()
    db.commit()

    passed_count = 0
    failed_count = 0
    completed_count = 0
    error_messages: List[str] = []

    for test_case in test_cases:
        result: TestResult = await execute_test_case(
            run_id=test_run.id,
            test_case=test_case,
            target=target,
            settings=settings,
        )
        db.add(result)
        completed_count += 1
        if result.passed:
            passed_count += 1
        else:
            failed_count += 1
            detail = result.error_details or result.evaluation_reason
            error_messages.append(f"{test_case.id} ({result.execution_status}): {detail}")

        test_run.completed_test_count = completed_count
        test_run.passed_test_count = passed_count
        test_run.failed_test_count = failed_count
        db.commit()

    total_duration_ms = round((time.perf_counter() - run_start_perf) * 1000.0, 2)
    test_run.ended_at = _utc_now()
    test_run.total_duration_ms = total_duration_ms

    if failed_count == 0:
        test_run.run_status = "completed"
    elif passed_count > 0:
        test_run.run_status = "partially_completed"
    else:
        test_run.run_status = "failed"

    if error_messages:
        test_run.error_summary = " | ".join(error_messages[:10])

    db.commit()
    db.refresh(test_run)
    return test_run
