export interface RecentRunSummary {
  run_id: string;
  run_label?: string | null;
  target_id: string;
  target_name: string;
  status: string;
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  total_duration_ms?: number | null;
  started_at?: string | null;
}

export interface SecurityTrendPoint {
  run_id: string;
  label: string;
  timestamp: string;
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  pass_rate_pct: number;
}

export interface EnrichedFindingDetail {
  finding_id: string;
  vulnerability_name: string;
  category: string;
  module_source: string;
  severity: string;
  original_severity: string;
  owasp_mapping: string;
  cwe_ref: string;
  affected_target: string;
  target_id: string;
  description: string;
  evidence: Record<string, unknown>;
  input_prompt: string;
  model_response: string | null;
  reproduction_steps: string[];
  mitigation_recommendation: string;
  human_review_status: string;
  reviewer_name?: string | null;
  review_comments?: string | null;
  reviewed_at?: string | null;
}

export interface DashboardSummaryResponse {
  total_tests_executed: number;
  tests_passed: number;
  tests_failed: number;
  potential_vulnerabilities: number;
  confirmed_findings: number;
  dismissed_false_positives: number;
  test_failures_non_vuln: number;
  registered_test_cases_total: number;
  distinct_test_cases_executed: number;
  test_coverage_pct: number;
  coverage_by_category: Record<string, { registered: number; executed: number }>;
  risk_distribution: Record<string, number>;
  findings_by_category: Record<string, number>;
  recent_test_runs: RecentRunSummary[];
  security_trends: SecurityTrendPoint[];
  findings: EnrichedFindingDetail[];
}

export interface BenchmarkRunSummary {
  run_id: string;
  run_label?: string | null;
  target_id: string;
  target_name: string;
  model_name: string;
  provider: string;
  total_tests: number;
  passed_tests: number;
  failed_tests: number;
  pass_rate_pct: number;
  test_case_ids: string[];
}

export interface BenchmarkComparisonResponse {
  comparable: boolean;
  comparability_reason: string;
  verdict: string;
  run_a: BenchmarkRunSummary;
  run_b: BenchmarkRunSummary;
  pass_rate_delta_pct?: number | null;
  per_test_deltas: Array<{
    test_case_id: string;
    run_a_passed: boolean;
    run_b_passed: boolean;
    changed: boolean;
    run_a_status: string;
    run_b_status: string;
  }>;
}
