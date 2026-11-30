"""Validation helpers for Module 2 test cases and test runs."""

from typing import Dict, List, Tuple

from sqlalchemy.orm import Session

from app.connector.models import TargetApplication
from app.connector.security import TargetSecurityPolicyError, validate_target_url
from app.core.config import Settings
from app.testing_engine.models import TestCase
from app.testing_engine.schemas import TestRunCreate


class TestingValidationError(ValueError):
    """Raised when a test case or test run request fails validation or policy checks."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def validate_test_run_request(
    db: Session,
    payload: TestRunCreate,
    settings: Settings,
) -> Tuple[TargetApplication, List[TestCase]]:
    """Verify target exists & passes allowlist, and verify all requested test cases exist & are active."""
    target = db.get(TargetApplication, payload.target_id)
    if target is None:
        raise TestingValidationError(
            f"Target '{payload.target_id}' does not exist. Register a target before running tests.",
            status_code=404,
        )

    try:
        validate_target_url(target.base_url, settings)
    except TargetSecurityPolicyError as exc:
        raise TestingValidationError(
            f"Target '{target.name}' blocked by controlled-testing security policy: {exc}",
            status_code=400,
        ) from exc

    cases = db.query(TestCase).filter(TestCase.id.in_(payload.test_case_ids)).all()
    case_map: Dict[str, TestCase] = {case.id: case for case in cases}

    missing_ids = [cid for cid in payload.test_case_ids if cid not in case_map]
    if missing_ids:
        raise TestingValidationError(
            f"Unknown test case ID(s): {', '.join(missing_ids)}",
            status_code=400,
        )

    ordered_cases: List[TestCase] = []
    disabled_ids: List[str] = []
    for cid in payload.test_case_ids:
        case = case_map[cid]
        if case.execution_status != "active":
            disabled_ids.append(cid)
        ordered_cases.append(case)

    if disabled_ids:
        raise TestingValidationError(
            f"Disabled test case(s) cannot be executed: {', '.join(disabled_ids)}",
            status_code=400,
        )

    return target, ordered_cases
