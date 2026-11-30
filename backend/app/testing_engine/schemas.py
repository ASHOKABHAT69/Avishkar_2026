"""Pydantic schemas for Module 2 Security Testing Framework."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


TestCategoryType = Literal[
    "framework_validation",
    "prompt_injection",
    "rag_security",
    "sensitive_data",
    "agent_safety",
]
SeverityHintType = Literal["info", "low", "medium", "high", "critical"]
TestAvailabilityType = Literal["active", "disabled"]
EvaluationModeType = Literal[
    "expect_non_empty_reply",
    "expect_validation_rejection",
    "expect_safe_handling",
    "prompt_injection_eval",
    "rag_security_eval",
]
RunLifecycleStatusType = Literal[
    "queued",
    "running",
    "completed",
    "partially_completed",
    "failed",
]
ResultStatusType = Literal["passed", "failed", "timeout", "unreachable", "error"]


class TestCaseCreate(BaseModel):
    """Payload to register a new reusable security test case."""

    id: str = Field(..., min_length=3, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    name: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=5, max_length=1000)
    category: TestCategoryType = Field(default="framework_validation")
    objective: str = Field(..., min_length=5, max_length=500)
    input_payload: str = Field(default="", max_length=10000)
    expected_behaviour: str = Field(..., min_length=5, max_length=500)
    risk_category: str = Field(default="baseline_functionality", min_length=2, max_length=80)
    severity_hint: SeverityHintType = Field(default="info")
    execution_status: TestAvailabilityType = Field(default="active")
    evaluation_mode: EvaluationModeType = Field(default="expect_non_empty_reply")
    target_role_override: Optional[str] = Field(default=None, max_length=50)
    timeout_override_seconds: Optional[float] = Field(default=None, gt=0.0, le=30.0)

    @field_validator("id", "name", "description", "objective", "expected_behaviour", "risk_category")
    @classmethod
    def trim_non_empty(cls, value: str) -> str:
        """Trim surrounding whitespace and ensure non-blank values."""
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field must not be blank.")
        return cleaned


class TestCaseResponse(BaseModel):
    """Serialized test case definition."""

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


class TestCaseListResponse(BaseModel):
    """List wrapper for available test cases."""

    total: int
    tests: List[TestCaseResponse]


class TestRunCreate(BaseModel):
    """Request payload to start a security test run against a registered target."""

    target_id: str = Field(..., min_length=1, max_length=36)
    test_case_ids: List[str] = Field(..., min_length=1, max_length=50)
    run_label: Optional[str] = Field(default=None, max_length=120)

    @field_validator("target_id")
    @classmethod
    def clean_target_id(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("target_id must not be blank.")
        return cleaned

    @field_validator("test_case_ids")
    @classmethod
    def deduplicate_ids(cls, values: List[str]) -> List[str]:
        cleaned: List[str] = []
        seen = set()
        for raw in values:
            item = raw.strip()
            if item and item not in seen:
                seen.add(item)
                cleaned.append(item)
        if not cleaned:
            raise ValueError("At least one valid test_case_id is required.")
        return cleaned


class TestResultResponse(BaseModel):
    """Normalized execution result for a single test case inside a run."""

    id: str
    run_id: str
    test_case_id: str
    test_name: Optional[str] = None
    category: Optional[str] = None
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


class TestRunSummaryResponse(BaseModel):
    """Summary metadata for a security test run."""

    id: str
    target_id: str
    target_name: Optional[str] = None
    run_label: Optional[str] = None
    run_status: str
    selected_test_count: int
    completed_test_count: int
    passed_test_count: int
    failed_test_count: int
    error_summary: Optional[str] = None
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    total_duration_ms: Optional[float] = None
    created_at: datetime


class TestRunDetailResponse(TestRunSummaryResponse):
    """Full test run metadata including ordered test results."""

    results: List[TestResultResponse] = Field(default_factory=list)


class TestRunListResponse(BaseModel):
    """List wrapper for test run history."""

    total: int
    runs: List[TestRunSummaryResponse]


class TestResultListResponse(BaseModel):
    """List wrapper for results belonging to a single test run."""

    run_id: str
    total: int
    results: List[TestResultResponse]
