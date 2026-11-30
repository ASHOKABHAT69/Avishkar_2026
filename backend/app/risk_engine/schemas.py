"""Module 7 Risk Classification & Human Review — Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field

SeverityLevel = Literal["critical", "high", "medium", "low"]
ReviewStatusType = Literal[
    "potential_vulnerability",
    "test_failure",
    "confirmed_finding",
    "dismissed_false_positive",
]
ReviewDecisionType = Literal[
    "confirm",
    "dismiss_false_positive",
    "modify_severity",
    "comment",
    "reopen",
]


class AuditLogEntryResponse(BaseModel):
    id: str
    finding_id: str
    action: str
    actor: str
    previous_status: Optional[str] = None
    new_status: Optional[str] = None
    previous_severity: Optional[str] = None
    new_severity: Optional[str] = None
    comment: Optional[str] = None
    created_at: datetime


class SecurityFindingResponse(BaseModel):
    id: str
    test_result_id: str
    run_id: str
    target_id: str
    test_case_id: str
    module_source: str
    title: str
    description: str

    # Preserved original automated classification
    original_severity: str
    original_owasp_category: str
    original_cwe_ref: str
    original_status: str
    classification_explanation: str
    confidence: str
    evidence_strength: str
    evidence_summary: Dict[str, Any] = Field(default_factory=dict)

    # Current human-reviewed state
    current_severity: str
    review_status: str
    reviewer_name: Optional[str] = None
    review_comments: Optional[str] = None
    reviewed_at: Optional[datetime] = None

    created_at: datetime
    updated_at: datetime
    audit_trail: List[AuditLogEntryResponse] = Field(default_factory=list)


class FindingsSummaryMetrics(BaseModel):
    total: int
    potential_vulnerability_count: int
    confirmed_finding_count: int
    dismissed_false_positive_count: int
    test_failure_count: int
    by_severity: Dict[str, int] = Field(default_factory=dict)
    by_owasp: Dict[str, int] = Field(default_factory=dict)


class SecurityFindingListResponse(BaseModel):
    total: int
    metrics: FindingsSummaryMetrics
    findings: List[SecurityFindingResponse]


class IngestFindingsResponse(BaseModel):
    ingested_count: int
    skipped_existing_count: int
    passed_ignored_count: int
    findings: List[SecurityFindingResponse]


class ReviewDecisionRequest(BaseModel):
    decision: ReviewDecisionType
    reviewer_name: str = Field(..., min_length=1, max_length=100)
    new_severity: Optional[SeverityLevel] = None
    comment: Optional[str] = Field(default=None, max_length=2000)
