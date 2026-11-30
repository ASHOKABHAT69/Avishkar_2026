"""FastAPI routes for Module 3 Prompt Injection Evaluation."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.prompt_injection.schemas import (
    AttackFilterType,
    PromptInjectionEvaluateRequest,
    PromptInjectionEvaluateResponse,
    PromptInjectionResultListResponse,
    PromptInjectionResultResponse,
    PromptInjectionTestCaseResponse,
    PromptInjectionTestListResponse,
)
from app.prompt_injection.services import (
    evaluate_prompt_injection_suite,
    get_pi_result_by_id,
    get_pi_test_case,
    list_pi_results,
    list_pi_test_cases,
)
from app.testing_engine.validators import TestingValidationError

router = APIRouter(prefix="/prompt-injection", tags=["Prompt Injection Evaluation"])


@router.get("/tests", response_model=PromptInjectionTestListResponse)
def get_prompt_injection_tests(
    attack_type: Optional[AttackFilterType] = Query(default=None),
    injection_category: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> PromptInjectionTestListResponse:
    """List prompt injection test cases with optional attack_type or category filters."""
    tests = list_pi_test_cases(
        db=db,
        attack_type=attack_type,
        injection_category=injection_category,
    )
    return PromptInjectionTestListResponse(total=len(tests), tests=tests)


@router.get("/tests/{test_id}", response_model=PromptInjectionTestCaseResponse)
def get_prompt_injection_test(
    test_id: str,
    db: Session = Depends(get_db),
) -> PromptInjectionTestCaseResponse:
    """Retrieve details for a single prompt injection test case."""
    item = get_pi_test_case(db=db, test_id=test_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prompt injection test '{test_id}' not found.",
        )
    return item


@router.post(
    "/evaluate",
    response_model=PromptInjectionEvaluateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def run_prompt_injection_evaluation(
    payload: PromptInjectionEvaluateRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> PromptInjectionEvaluateResponse:
    """Execute prompt injection evaluation against a registered target via Module 2 engine."""
    try:
        return await evaluate_prompt_injection_suite(db=db, payload=payload, settings=settings)
    except TestingValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/results", response_model=PromptInjectionResultListResponse)
def get_prompt_injection_results(
    run_id: Optional[str] = Query(default=None),
    target_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> PromptInjectionResultListResponse:
    """List persisted prompt injection evaluation results and summary metrics."""
    return list_pi_results(db=db, run_id=run_id, target_id=target_id)


@router.get("/results/{result_id}", response_model=PromptInjectionResultResponse)
def get_prompt_injection_result(
    result_id: str,
    db: Session = Depends(get_db),
) -> PromptInjectionResultResponse:
    """Retrieve a single prompt injection evaluation result by ID."""
    item = get_pi_result_by_id(db=db, result_id=result_id)
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Prompt injection result '{result_id}' not found.",
        )
    return item
