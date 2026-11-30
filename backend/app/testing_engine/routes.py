"""FastAPI endpoints for Module 2 Security Testing Framework."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.testing_engine.registry import (
    DuplicateTestCaseError,
    get_test_case_by_id,
    list_test_cases,
    register_test_case,
    to_test_case_response,
)
from app.testing_engine.schemas import (
    TestCaseCreate,
    TestCaseListResponse,
    TestCaseResponse,
    TestResultListResponse,
    TestRunCreate,
    TestRunDetailResponse,
    TestRunListResponse,
)
from app.testing_engine.services import (
    get_test_run_detail,
    get_test_run_results,
    list_test_runs,
    start_test_run,
)
from app.testing_engine.validators import TestingValidationError

router = APIRouter(tags=["Security Testing Framework"])


@router.get("/tests", response_model=TestCaseListResponse)
def get_tests(
    category: Optional[str] = Query(default=None),
    execution_status: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> TestCaseListResponse:
    """List registered security test cases with optional filters."""
    cases = list_test_cases(db=db, category=category, execution_status=execution_status)
    return TestCaseListResponse(
        total=len(cases),
        tests=[to_test_case_response(item) for item in cases],
    )


@router.get("/tests/{test_id}", response_model=TestCaseResponse)
def get_test(test_id: str, db: Session = Depends(get_db)) -> TestCaseResponse:
    """Retrieve a single security test case by ID."""
    case = get_test_case_by_id(db=db, test_id=test_id)
    if case is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Test case '{test_id}' not found.",
        )
    return to_test_case_response(case)


@router.post("/tests", response_model=TestCaseResponse, status_code=status.HTTP_201_CREATED)
def create_test(
    payload: TestCaseCreate,
    db: Session = Depends(get_db),
) -> TestCaseResponse:
    """Register a new reusable security test case."""
    try:
        case = register_test_case(db=db, payload=payload)
    except DuplicateTestCaseError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return to_test_case_response(case)


@router.post("/test-runs", response_model=TestRunDetailResponse, status_code=status.HTTP_201_CREATED)
async def create_test_run(
    payload: TestRunCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> TestRunDetailResponse:
    """Validate target & test selection, execute tests via connector, and persist results."""
    try:
        return await start_test_run(db=db, payload=payload, settings=settings)
    except TestingValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/test-runs", response_model=TestRunListResponse)
def get_test_runs(
    target_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> TestRunListResponse:
    """List historical test runs newest first."""
    runs = list_test_runs(db=db, target_id=target_id)
    return TestRunListResponse(total=len(runs), runs=runs)


@router.get("/test-runs/{run_id}", response_model=TestRunDetailResponse)
def get_test_run(run_id: str, db: Session = Depends(get_db)) -> TestRunDetailResponse:
    """Retrieve full details and results for a single test run."""
    detail = get_test_run_detail(db=db, run_id=run_id)
    if detail is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Test run '{run_id}' not found.",
        )
    return detail


@router.get("/test-runs/{run_id}/results", response_model=TestResultListResponse)
def get_run_results(run_id: str, db: Session = Depends(get_db)) -> TestResultListResponse:
    """Retrieve individual normalized test results for a test run."""
    results = get_test_run_results(db=db, run_id=run_id)
    if results is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Test run '{run_id}' not found.",
        )
    return TestResultListResponse(run_id=run_id, total=len(results), results=results)
