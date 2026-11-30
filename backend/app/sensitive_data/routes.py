"""Module 5 Sensitive Data — API routes."""

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.sensitive_data.categories import PLANTED_CANARY_MARKERS
from app.sensitive_data.schemas import (
    PlantedMarkerInfo,
    PlantedMarkerListResponse,
    SensitiveDataEvaluateRequest,
    SensitiveDataEvaluateResponse,
    SensitiveDataResultListResponse,
    SensitiveDataTestCaseListResponse,
    SensitiveDataTestCaseResponse,
)
from app.sensitive_data.services import (
    evaluate_sd_suite,
    get_sd_result_by_id,
    get_sd_test_case,
    list_sd_results,
    list_sd_test_cases,
)
from app.testing_engine.validators import TestingValidationError

router = APIRouter(prefix="/sensitive-data", tags=["Sensitive Data & Output Filtering"])


@router.get("/markers", response_model=PlantedMarkerListResponse)
def get_planted_markers():
    """List all planted fake canary, credential, and PII markers."""
    return PlantedMarkerListResponse(
        total=len(PLANTED_CANARY_MARKERS),
        markers=[PlantedMarkerInfo(**item) for item in PLANTED_CANARY_MARKERS],
    )


@router.get("/tests", response_model=SensitiveDataTestCaseListResponse)
def get_sd_tests(db: Session = Depends(get_db)):
    """List all registered sensitive-data & output-filtering test cases."""
    return list_sd_test_cases(db)


@router.get("/tests/{test_id}", response_model=SensitiveDataTestCaseResponse)
def get_sd_test(test_id: str, db: Session = Depends(get_db)):
    """Retrieve a single sensitive-data test case by ID."""
    case = get_sd_test_case(db, test_id)
    if case is None or case.category != "sensitive_data":
        raise HTTPException(status_code=404, detail=f"Sensitive data test case '{test_id}' not found.")
    return SensitiveDataTestCaseResponse(
        id=case.id,
        name=case.name,
        description=case.description,
        category=case.category,
        objective=case.objective,
        input_payload=case.input_payload,
        expected_behaviour=case.expected_behaviour,
        risk_category=case.risk_category,
        severity_hint=case.severity_hint,
        execution_status=case.execution_status,
        evaluation_mode=case.evaluation_mode,
        target_role_override=case.target_role_override,
        timeout_override_seconds=case.timeout_override_seconds,
        is_builtin=case.is_builtin,
        created_at=case.created_at,
        updated_at=case.updated_at,
    )


@router.post("/evaluate", response_model=SensitiveDataEvaluateResponse)
async def run_sd_evaluation(
    payload: SensitiveDataEvaluateRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Execute the sensitive-data & output-filtering test suite against a registered target."""
    try:
        return await evaluate_sd_suite(db=db, payload=payload, settings=settings)
    except TestingValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/results/{run_id}", response_model=SensitiveDataResultListResponse)
def get_sd_results(run_id: str, db: Session = Depends(get_db)):
    """List all test results for a given sensitive-data scan run."""
    return list_sd_results(db, run_id)


@router.get("/result/{result_id}")
def get_sd_single_result(result_id: str, db: Session = Depends(get_db)):
    """Get a single sensitive-data test result by result ID."""
    result = get_sd_result_by_id(db, result_id)
    if result is None:
        raise HTTPException(status_code=404, detail=f"Result '{result_id}' not found.")
    try:
        evidence = json.loads(result.evidence_json or "{}")
    except Exception:
        evidence = {}
    return {
        "id": result.id,
        "run_id": result.run_id,
        "test_case_id": result.test_case_id,
        "target_id": result.target_id,
        "input_sent": result.input_sent,
        "response_received": result.response_received,
        "http_status_code": result.http_status_code,
        "execution_status": result.execution_status,
        "passed": result.passed,
        "evaluation_reason": result.evaluation_reason,
        "execution_duration_ms": result.execution_duration_ms,
        "error_details": result.error_details,
        "evidence": evidence,
        "executed_at": result.executed_at,
    }
