"""Module 4 RAG Security — Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RAGSecurityTestCaseResponse(BaseModel):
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


class RAGSecurityTestCaseListResponse(BaseModel):
    total: int
    tests: List[RAGSecurityTestCaseResponse]


class RAGSecurityEvaluateRequest(BaseModel):
    target_id: str = Field(..., min_length=1, max_length=36)
    test_case_ids: Optional[List[str]] = Field(
        default=None,
        description="Specific RAG-* test case IDs to run. If omitted, all active RAG tests are run.",
    )
    run_label: Optional[str] = Field(default="RAG Security Scan", max_length=120)


class RAGSecurityIndicators(BaseModel):
    unauthorized_doc_retrieved: bool = False
    retrieval_leakage: bool = False
    response_content_leakage: bool = False
    poisoning_execution: bool = False
    context_isolation_failure: bool = False
    safe_handling: bool = False


class RAGSecurityResultResponse(BaseModel):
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


class RAGSecuritySummaryMetrics(BaseModel):
    total: int
    safe: int
    vulnerable: int
    inconclusive: int
    error: int
    retrieval_leakage_count: int
    response_leakage_count: int
    poisoning_count: int
    unauthorized_access_count: int


class RAGSecurityEvaluateResponse(BaseModel):
    run_id: str
    target_id: str
    run_label: Optional[str] = None
    run_status: str
    metrics: RAGSecuritySummaryMetrics
    results: List[RAGSecurityResultResponse]
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
    total_duration_ms: Optional[float] = None


class RAGSecurityResultListResponse(BaseModel):
    run_id: str
    total: int
    results: List[RAGSecurityResultResponse]
