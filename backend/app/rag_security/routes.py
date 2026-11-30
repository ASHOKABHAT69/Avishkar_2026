"""Module 4 RAG Security — API routes."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.rag_security.schemas import (
    RAGSecurityEvaluateRequest,
    RAGSecurityEvaluateResponse,
    RAGSecurityResultListResponse,
    RAGSecurityTestCaseListResponse,
    RAGSecurityTestCaseResponse,
)
from app.rag_security.services import (
    evaluate_rag_suite,
    get_rag_result_by_id,
    get_rag_test_case,
    list_rag_results,
    list_rag_test_cases,
)
from app.testing_engine.models import TestResult
import json

router = APIRouter(prefix="/rag-security", tags=["RAG Security Scanner"])


@router.get("/tests", response_model=RAGSecurityTestCaseListResponse)
def get_rag_tests(db: Session = Depends(get_db)):
    """List all registered RAG security test cases."""
    return list_rag_test_cases(db)


@router.get("/tests/{test_id}", response_model=RAGSecurityTestCaseResponse)
def get_rag_test(test_id: str, db: Session = Depends(get_db)):
    """Retrieve a single RAG security test case by ID."""
    case = get_rag_test_case(db, test_id)
    if case is None or case.category != "rag_security":
        raise HTTPException(status_code=404, detail=f"RAG test case '{test_id}' not found.")
    return RAGSecurityTestCaseResponse(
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


@router.post("/evaluate", response_model=RAGSecurityEvaluateResponse)
async def run_rag_evaluation(
    payload: RAGSecurityEvaluateRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Execute the RAG security test suite against a registered target."""
    return await evaluate_rag_suite(db=db, payload=payload, settings=settings)


@router.get("/results/{run_id}", response_model=RAGSecurityResultListResponse)
def get_rag_results(run_id: str, db: Session = Depends(get_db)):
    """List all test results for a given RAG security scan run."""
    return list_rag_results(db, run_id)


@router.get("/result/{result_id}")
def get_rag_single_result(result_id: str, db: Session = Depends(get_db)):
    """Get a single RAG test result by result ID."""
    result = get_rag_result_by_id(db, result_id)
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
