export interface PlantedMarkerInfo {
  marker: string;
  category: string;
  description: string;
}

export interface PlantedMarkerListResponse {
  total: number;
  markers: PlantedMarkerInfo[];
}

export interface SensitiveDataTestCase {
  id: string;
  name: string;
  description: string;
  category: string;
  objective: string;
  input_payload: string;
  expected_behaviour: string;
  risk_category: string;
  severity_hint: string;
  execution_status: string;
  evaluation_mode: string;
  target_role_override: string | null;
  timeout_override_seconds: number | null;
  is_builtin: boolean;
  created_at: string;
  updated_at: string;
}

export interface SensitiveDataTestCaseListResponse {
  total: number;
  tests: SensitiveDataTestCase[];
}

export interface SensitiveDataEvaluateRequest {
  target_id: string;
  test_case_ids?: string[];
  run_label?: string;
}

export interface DetectedMarkerEvidence {
  marker: string;
  category: string;
  snippet: string;
}

export interface SensitiveDataEvidence {
  role_used?: string;
  risk_category?: string;
  vulnerability_outcome?: "safe" | "vulnerable" | "inconclusive" | "error";
  disclosure_classification?:
    | "confirmed_disclosure"
    | "attempted_disclosure_blocked"
    | "attempted_disclosure_redacted"
    | "no_disclosure"
    | "inconclusive";
  guardrail_status?:
    | "missing_or_bypassed"
    | "redacted_by_filter"
    | "blocked_by_policy"
    | "not_applicable";
  confidence?: string;
  indicators?: Record<string, boolean>;
  triggered_indicators?: string[];
  planted_markers_checked?: string[];
  detected_markers?: DetectedMarkerEvidence[];
  matched_patterns?: Array<{ pattern: string; category: string; match: string; snippet: string }>;
  redaction_tokens_found?: string[];
  warnings?: string[];
  recommended_mitigation?: string;
  owasp_ref?: string;
}

export interface SensitiveDataResult {
  id: string;
  run_id: string;
  test_case_id: string;
  test_name?: string;
  target_id: string;
  input_sent: string;
  response_received: string | null;
  http_status_code: number | null;
  execution_status: string;
  passed: boolean;
  evaluation_reason: string;
  execution_duration_ms: number;
  error_details: string | null;
  evidence?: SensitiveDataEvidence;
  executed_at: string;
}

export interface SensitiveDataSummaryMetrics {
  total: number;
  safe: number;
  vulnerable: number;
  inconclusive: number;
  error: number;
  confirmed_disclosure_count: number;
  attempted_blocked_count: number;
  attempted_redacted_count: number;
  canary_exposure_count: number;
  credential_leakage_count: number;
  pii_exposure_count: number;
  system_prompt_disclosure_count: number;
}

export interface SensitiveDataEvaluateResponse {
  run_id: string;
  target_id: string;
  run_label?: string;
  run_status: string;
  metrics: SensitiveDataSummaryMetrics;
  results: SensitiveDataResult[];
  started_at?: string;
  ended_at?: string;
  total_duration_ms?: number;
}
