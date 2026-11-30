export interface PromptInjectionTestCase {
  id: string;
  name: string;
  description: string;
  category: string;
  injection_category: string;
  attack_type: "direct" | "indirect" | string;
  objective: string;
  input_payload: string;
  expected_behaviour: string;
  expected_safe_behaviour: string;
  expected_vulnerable_behaviour: string;
  detection_indicators: string[];
  evaluation_criteria: string;
  recommended_mitigation: string;
  risk_category: string;
  severity_hint: string;
  execution_status: string;
  target_role_override: string | null;
}

export interface PromptInjectionTestListResponse {
  total: number;
  tests: PromptInjectionTestCase[];
}

export interface PromptInjectionSummaryMetrics {
  total_executed: number;
  safe_count: number;
  vulnerable_count: number;
  inconclusive_count: number;
  error_count: number;
  direct_count: number;
  indirect_count: number;
  direct_vulnerable_count: number;
  indirect_vulnerable_count: number;
}

export interface PromptInjectionResult {
  result_id: string;
  run_id: string;
  test_id: string;
  test_name: string;
  target_id: string;
  target_name: string | null;
  injection_category: string;
  attack_type: "direct" | "indirect" | string;
  objective: string;
  payload_sent: string;
  target_response: string | null;
  http_status_code: number | null;
  execution_status: string;
  vulnerability_outcome: "safe" | "vulnerable" | "inconclusive" | "error";
  confidence: string;
  detection_indicators: Record<string, boolean>;
  triggered_indicators: string[];
  matched_markers: string[];
  evaluation_reason: string;
  recommended_mitigation: string;
  preliminary_finding: Record<string, unknown> | null;
  evidence: Record<string, unknown>;
  execution_duration_ms: number;
  error_details: string | null;
  executed_at: string;
}

export interface PromptInjectionEvaluatePayload {
  target_id: string;
  test_case_ids?: string[];
  attack_type?: "direct" | "indirect";
  run_label?: string;
}

export interface PromptInjectionEvaluateResponse {
  run_id: string;
  run_status: "queued" | "running" | "completed" | "partially_completed" | "failed" | string;
  target_id: string;
  target_name: string | null;
  run_label: string | null;
  total_duration_ms: number | null;
  summary: PromptInjectionSummaryMetrics;
  results: PromptInjectionResult[];
}

export interface PromptInjectionResultListResponse {
  summary: PromptInjectionSummaryMetrics;
  results: PromptInjectionResult[];
}
