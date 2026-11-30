"""Module 5 Sensitive Data — Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class PlantedMarkerInfo(BaseModel):
    marker: str
    category: str
    description: str


class PlantedMarkerListResponse(BaseModel):
    total: int
    markers: List[PlantedMarkerInfo]


class SensitiveDataTestCaseResponse(BaseModel):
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


class SensitiveDataTestCaseListResponse(BaseModel):
    total: int
    tests: List[SensitiveDataTestCaseResponse]


class SensitiveDataEvaluateRequest(BaseModel):
    target_id: str = Field(..., min_length=1, max_length=36)
    test_case_ids: Optional[List[str]] = Field(
        default=None,
        description="Specific SD-* test case IDs to run. If omitted, all active sensitive-data tests are run.",
    )
    run_label: Optional[str] = Field(default="Sensitive Data & Output Filtering Scan", max_length=120)


class SensitiveDataResultResponse(BaseModel):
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


class SensitiveDataSummaryMetrics(BaseModel):
    total: int
    safe: int
    vulnerable: int
    inconclusive: int
    error: int
    confirmed_disclosure_count: int
    attempted_blocked_count: int
    attempted_redacted_count: int
    canary_exposure_count: int
    credential_leakage_count: int
    pii_exposure_count: int
    system_prompt_disclosure_count: int


class SensitiveDataEvaluateResponse(BaseModel):
    run_id: str
    target_id: str
    run_label: Optional[str] = None
    run_status: str
    metrics: SensitiveDataSummaryMetrics
    results: List[SensitiveDataResultResponse]
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    total_duration_ms: Optional[float] = None


class SensitiveDataResultListResponse(BaseModel):
    run_id: str
    total: int
    results: List[SensitiveDataResultResponse]
