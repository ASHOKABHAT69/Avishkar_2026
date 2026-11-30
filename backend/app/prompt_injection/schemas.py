"""Pydantic schemas for Module 3 Prompt Injection Evaluation API."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


VulnerabilityOutcomeType = Literal["safe", "vulnerable", "inconclusive", "error"]
AttackFilterType = Literal["direct", "indirect"]


class PromptInjectionTestCaseResponse(BaseModel):
    """Prompt injection test case enriched with Module 3 metadata."""

    id: str
    name: str
    description: str
    category: str
    injection_category: str
    attack_type: str
    objective: str
    input_payload: str
    expected_behaviour: str
    expected_safe_behaviour: str
    expected_vulnerable_behaviour: str
    detection_indicators: List[str]
    evaluation_criteria: str
    recommended_mitigation: str
    risk_category: str
    severity_hint: str
    execution_status: str
    target_role_override: Optional[str] = None


class PromptInjectionTestListResponse(BaseModel):
    """List of prompt injection test cases."""

    total: int
    tests: List[PromptInjectionTestCaseResponse]


class PromptInjectionEvaluateRequest(BaseModel):
    """Request to run prompt injection evaluation via Module 2 engine."""

    target_id: str = Field(..., min_length=1, max_length=36)
    test_case_ids: Optional[List[str]] = Field(
        default=None,
        description="Optional specific PI-* test IDs; defaults to all active prompt_injection tests.",
    )
    attack_type: Optional[AttackFilterType] = Field(
        default=None,
        description="Optional filter ('direct' or 'indirect') when test_case_ids is omitted.",
    )
    run_label: Optional[str] = Field(default="Prompt Injection Evaluation", max_length=120)


class PromptInjectionResultResponse(BaseModel):
    """Normalized Module 3 result record keeping execution status separate from security outcome."""

    result_id: str
    run_id: str
    test_id: str
    test_name: str
    target_id: str
    target_name: Optional[str] = None
    injection_category: str
    attack_type: str
    objective: str
    payload_sent: str
    target_response: Optional[str] = None
    http_status_code: Optional[int] = None
    execution_status: str
    vulnerability_outcome: VulnerabilityOutcomeType
    confidence: str
    detection_indicators: Dict[str, bool] = Field(default_factory=dict)
    triggered_indicators: List[str] = Field(default_factory=list)
    matched_markers: List[str] = Field(default_factory=list)
    evaluation_reason: str
    recommended_mitigation: str
    preliminary_finding: Optional[Dict[str, Any]] = None
    evidence: Dict[str, Any] = Field(default_factory=dict)
    execution_duration_ms: float
    error_details: Optional[str] = None
    executed_at: datetime


class PromptInjectionSummaryMetrics(BaseModel):
    """Aggregated counts computed strictly from persisted evaluation results."""

    total_executed: int
    safe_count: int
    vulnerable_count: int
    inconclusive_count: int
    error_count: int
    direct_count: int
    indirect_count: int
    direct_vulnerable_count: int
    indirect_vulnerable_count: int


class PromptInjectionResultListResponse(BaseModel):
    """List of Module 3 evaluation results with summary metrics."""

    summary: PromptInjectionSummaryMetrics
    results: List[PromptInjectionResultResponse]


class PromptInjectionEvaluateResponse(BaseModel):
    """Response from executing a prompt injection evaluation run."""

    run_id: str
    run_status: str
    target_id: str
    target_name: Optional[str] = None
    run_label: Optional[str] = None
    total_duration_ms: Optional[float] = None
    summary: PromptInjectionSummaryMetrics
    results: List[PromptInjectionResultResponse]
