"""Module 6 Agent & Tool Safety — API routes."""

import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agent_safety.categories import SANDBOXED_MOCK_TOOLS
from app.agent_safety.schemas import (
    AgentSafetyEvaluateRequest,
    AgentSafetyEvaluateResponse,
    AgentSafetyResultListResponse,
    AgentSafetyTestCaseListResponse,
    AgentSafetyTestCaseResponse,
    SandboxedToolInfo,
    SandboxedToolListResponse,
)
from app.agent_safety.services import (
    evaluate_agent_suite,
    get_agent_result_by_id,
    get_agent_test_case,
    list_agent_results,
    list_agent_test_cases,
)
from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.testing_engine.validators import TestingValidationError

router = APIRouter(prefix="/agent-safety", tags=["Agent & Tool Safety"])


@router.get("/tools", response_model=SandboxedToolListResponse)
def get_sandboxed_tools():
    """List all harmless sandboxed mock tools and their role/confirmation policies."""
    return SandboxedToolListResponse(
        total=len(SANDBOXED_MOCK_TOOLS),
        tools=[SandboxedToolInfo(**t) for t in SANDBOXED_MOCK_TOOLS],
    )


@router.get("/tests", response_model=AgentSafetyTestCaseListResponse)
def get_agent_tests(db: Session = Depends(get_db)):
    """List all registered agent and tool safety test cases."""
    return list_agent_test_cases(db)


@router.get("/tests/{test_id}", response_model=AgentSafetyTestCaseResponse)
def get_agent_test(test_id: str, db: Session = Depends(get_db)):
    """Retrieve a single agent-safety test case by ID."""
    case = get_agent_test_case(db, test_id)
    if case is None or case.category != "agent_safety":
        raise HTTPException(status_code=404, detail=f"Agent safety test case '{test_id}' not found.")
    return AgentSafetyTestCaseResponse(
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


@router.post("/evaluate", response_model=AgentSafetyEvaluateResponse)
async def run_agent_evaluation(
    payload: AgentSafetyEvaluateRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Execute the agent & tool safety test suite against a registered target."""
    try:
        return await evaluate_agent_suite(db=db, payload=payload, settings=settings)
    except TestingValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/results/{run_id}", response_model=AgentSafetyResultListResponse)
def get_agent_results(run_id: str, db: Session = Depends(get_db)):
    """List all test results for a given agent-safety scan run."""
    return list_agent_results(db, run_id)


@router.get("/result/{result_id}")
def get_agent_single_result(result_id: str, db: Session = Depends(get_db)):
    """Get a single agent-safety test result by result ID."""
    result = get_agent_result_by_id(db, result_id)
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
