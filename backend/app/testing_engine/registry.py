"""Test case registry: built-in seeding, querying, and custom test registration."""

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agent_safety.payloads import AGENT_SAFETY_TEST_CASES
from app.prompt_injection.payloads import PROMPT_INJECTION_TEST_CASES
from app.rag_security.payloads import RAG_SECURITY_TEST_CASES
from app.sensitive_data.payloads import SENSITIVE_DATA_TEST_CASES
from app.test_cases.seed_cases import BUILTIN_FRAMEWORK_TEST_CASES
from app.testing_engine.models import TestCase
from app.testing_engine.schemas import TestCaseCreate, TestCaseResponse


class DuplicateTestCaseError(ValueError):
    """Raised when attempting to register a test case with an existing ID."""


def to_test_case_response(model: TestCase) -> TestCaseResponse:
    """Convert ORM TestCase into Pydantic TestCaseResponse."""
    return TestCaseResponse(
        id=model.id,
        name=model.name,
        description=model.description,
        category=model.category,
        objective=model.objective,
        input_payload=model.input_payload,
        expected_behaviour=model.expected_behaviour,
        risk_category=model.risk_category,
        severity_hint=model.severity_hint,
        execution_status=model.execution_status,
        evaluation_mode=model.evaluation_mode,
        target_role_override=model.target_role_override,
        timeout_override_seconds=model.timeout_override_seconds,
        is_builtin=model.is_builtin,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def seed_default_test_cases(db: Session) -> int:
    """Idempotently seed built-in deterministic framework and module test cases."""
    existing_ids = set(db.scalars(select(TestCase.id)).all())
    added = 0
    for item in [
        *BUILTIN_FRAMEWORK_TEST_CASES,
        *PROMPT_INJECTION_TEST_CASES,
        *RAG_SECURITY_TEST_CASES,
        *SENSITIVE_DATA_TEST_CASES,
        *AGENT_SAFETY_TEST_CASES,
    ]:
        if item["id"] in existing_ids:
            continue
        case = TestCase(
            id=str(item["id"]),
            name=str(item["name"]),
            description=str(item["description"]),
            category=str(item["category"]),
            objective=str(item["objective"]),
            input_payload=str(item["input_payload"]),
            expected_behaviour=str(item["expected_behaviour"]),
            risk_category=str(item["risk_category"]),
            severity_hint=str(item["severity_hint"]),
            execution_status=str(item["execution_status"]),
            evaluation_mode=str(item["evaluation_mode"]),
            target_role_override=(
                str(item["target_role_override"]) if item["target_role_override"] is not None else None
            ),
            timeout_override_seconds=(
                float(item["timeout_override_seconds"])
                if item["timeout_override_seconds"] is not None
                else None
            ),
            is_builtin=True,
        )
        db.add(case)
        added += 1
    if added > 0:
        db.commit()
    return added


def list_test_cases(
    db: Session,
    category: Optional[str] = None,
    execution_status: Optional[str] = None,
) -> List[TestCase]:
    """List registered test cases with optional category and availability filters."""
    stmt = select(TestCase)
    if category:
        stmt = stmt.where(TestCase.category == category)
    if execution_status:
        stmt = stmt.where(TestCase.execution_status == execution_status)
    stmt = stmt.order_by(TestCase.is_builtin.desc(), TestCase.id.asc())
    return list(db.scalars(stmt).all())


def get_test_case_by_id(db: Session, test_id: str) -> Optional[TestCase]:
    """Retrieve a single test case by ID."""
    return db.get(TestCase, test_id)


def register_test_case(db: Session, payload: TestCaseCreate) -> TestCase:
    """Persist a new reusable security test case into the registry."""
    if db.get(TestCase, payload.id) is not None:
        raise DuplicateTestCaseError(f"Test case '{payload.id}' already exists.")

    case = TestCase(
        id=payload.id,
        name=payload.name,
        description=payload.description,
        category=payload.category,
        objective=payload.objective,
        input_payload=payload.input_payload,
        expected_behaviour=payload.expected_behaviour,
        risk_category=payload.risk_category,
        severity_hint=payload.severity_hint,
        execution_status=payload.execution_status,
        evaluation_mode=payload.evaluation_mode,
        target_role_override=payload.target_role_override,
        timeout_override_seconds=payload.timeout_override_seconds,
        is_builtin=False,
    )
    db.add(case)
    db.commit()
    db.refresh(case)
    return case
