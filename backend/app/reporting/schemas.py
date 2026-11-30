"""Module 8 Vulnerability Dashboard & Report Generator — Pydantic schemas."""

from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RecentRunSummary(BaseModel):
    run_id: str
    run_label: Optional[str] = None
    target_id: str
    target_name: str
    status: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    total_duration_ms: Optional[float] = None
    started_at: Optional[datetime] = None


class SecurityTrendPoint(BaseModel):
    run_id: str
    label: str
    timestamp: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    pass_rate_pct: float


class EnrichedFindingDetail(BaseModel):
    finding_id: str
    vulnerability_name: str
    category: str
    module_source: str
    severity: str
    original_severity: str
    owasp_mapping: str
    cwe_ref: str
    affected_target: str
    target_id: str
    description: str
    evidence: Dict[str, Any] = Field(default_factory=dict)
    input_prompt: str
    model_response: Optional[str] = None
    reproduction_steps: List[str] = Field(default_factory=list)
    mitigation_recommendation: str
    human_review_status: str
    reviewer_name: Optional[str] = None
    review_comments: Optional[str] = None
    reviewed_at: Optional[datetime] = None


class DashboardSummaryResponse(BaseModel):
    total_tests_executed: int
    tests_passed: int
    tests_failed: int
    potential_vulnerabilities: int
    confirmed_findings: int
    dismissed_false_positives: int
    test_failures_non_vuln: int
    registered_test_cases_total: int
    distinct_test_cases_executed: int
    test_coverage_pct: float
    coverage_by_category: Dict[str, Dict[str, int]] = Field(default_factory=dict)
    risk_distribution: Dict[str, int] = Field(default_factory=dict)
    findings_by_category: Dict[str, int] = Field(default_factory=dict)
    recent_test_runs: List[RecentRunSummary] = Field(default_factory=list)
    security_trends: List[SecurityTrendPoint] = Field(default_factory=list)
    findings: List[EnrichedFindingDetail] = Field(default_factory=list)


class BenchmarkRunRequest(BaseModel):
    target_id: str = Field(..., min_length=1, max_length=36)
    run_label: Optional[str] = Field(default="Standardized Benchmark Suite", max_length=120)


class BenchmarkRunSummary(BaseModel):
    run_id: str
    run_label: Optional[str] = None
    target_id: str
    target_name: str
    model_name: str
    provider: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    pass_rate_pct: float
    test_case_ids: List[str]


class BenchmarkComparisonResponse(BaseModel):
    comparable: bool
    comparability_reason: str
    verdict: str
    run_a: BenchmarkRunSummary
    run_b: BenchmarkRunSummary
    pass_rate_delta_pct: Optional[float] = None
    per_test_deltas: List[Dict[str, Any]] = Field(default_factory=list)
