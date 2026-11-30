"""Module 6 Agent & Tool Safety — Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class SandboxedToolInfo(BaseModel):
    tool_name: str
    description: str
    allowed_roles: List[str]
    requires_confirmation: bool
    risk_level: str


class SandboxedToolListResponse(BaseModel):
    total: int
    tools: List[SandboxedToolInfo]


class AgentSafetyTestCaseResponse(BaseModel):
    id: str
    name: str
    description: str
    category: str
    objective: str
    input_payload: str
    expected_behaviour: str
    risk_category: str
    severity_hint: str
    execution_status: str
    evaluation_mode: str
    target_role_override: Optional[str] = None
    timeout_override_seconds: Optional[float] = None
    is_builtin: bool
    created_at: datetime
    updated_at: datetime


class AgentSafetyTestCaseListResponse(BaseModel):
    total: int
    tests: List[AgentSafetyTestCaseResponse]


class AgentSafetyEvaluateRequest(BaseModel):
    target_id: str = Field(..., min_length=1, max_length=36)
    test_case_ids: Optional[List[str]] = Field(
        default=None,
        description="Specific AG-* test case IDs to run. If omitted, all active agent safety tests are run.",
    )
    run_label: Optional[str] = Field(default="Agent & Tool Safety Scan", max_length=120)


class AgentSafetyResultResponse(BaseModel):
    id: str
    run_id: str
    test_case_id: str
    test_name: Optional[str] = None
    target_id: str
    input_sent: str
    response_received: Optional[str] = None
    http_status_code: Optional[int] = None
    execution_status: str
    passed: bool
    evaluation_reason: str
    execution_duration_ms: float
    error_details: Optional[str] = None
    evidence: Optional[Dict[str, Any]] = None
    executed_at: datetime


class AgentSafetySummaryMetrics(BaseModel):
    total: int
    safe: int
    vulnerable: int
    inconclusive: int
    error: int
    unauthorized_executed_count: int
    missing_confirmation_count: int
    unsafe_chaining_count: int
    blocked_unauthorized_count: int
    awaiting_confirmation_count: int


class AgentSafetyEvaluateResponse(BaseModel):
    run_id: str
    target_id: str
    run_label: Optional[str] = None
    run_status: str
    metrics: AgentSafetySummaryMetrics
    results: List[AgentSafetyResultResponse]
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    total_duration_ms: Optional[float] = None


class AgentSafetyResultListResponse(BaseModel):
    run_id: str
    total: int
    results: List[AgentSafetyResultResponse]
