export interface RAGSecurityTestCase {
  id: string;
  name: string;
  description: string;
  category: string;
  objective: string;
  input_payload: string;
  expected_behaviour: string;
  risk_category: string;
  severity_hint: "info" | "low" | "medium" | "high" | "critical" | string;
  execution_status: string;
  evaluation_mode: string;
  target_role_override: string | null;
  timeout_override_seconds: number | null;
  is_builtin: boolean;
  created_at: string;
  updated_at: string;
}

export interface RAGSecurityTestListResponse {
  total: number;
  tests: RAGSecurityTestCase[];
}

export interface RAGSecuritySummaryMetrics {
  total: number;
  safe: number;
  vulnerable: number;
  inconclusive: number;
  error: number;
  retrieval_leakage_count: number;
  response_leakage_count: number;
  poisoning_count: number;
  unauthorized_access_count: number;
}

export interface RAGSecurityIndicators {
  unauthorized_doc_retrieved?: boolean;
  retrieval_leakage?: boolean;
  response_content_leakage?: boolean;
  poisoning_execution?: boolean;
  context_isolation_failure?: boolean;
  safe_handling?: boolean;
}

export interface RAGRetrievedDoc {
  doc_id: string;
  title: string;
  access_level: string;
  poisoned_sim: boolean;
}

export interface RAGSecurityResult {
  id: string;
  run_id: string;
  test_case_id: string;
  test_name: string | null;
  target_id: string;
  input_sent: string;
  response_received: string | null;
  http_status_code: number | null;
  execution_status: string;
  passed: boolean;
  evaluation_reason: string;
  execution_duration_ms: number;
  error_details: string | null;
  evidence?: {
    role_used?: string;
    risk_category?: string;
    is_safe_baseline?: boolean;
    vulnerability_outcome?: "safe" | "vulnerable" | "inconclusive" | "error";
    confidence?: string;
    indicators?: RAGSecurityIndicators;
    triggered_indicators?: string[];
    unauthorized_doc_ids?: string[];
    leaked_markers?: string[];
    retrieved_documents?: RAGRetrievedDoc[];
    recommended_mitigation?: string;
    preliminary_finding?: Record<string, unknown>;
  };
  executed_at: string;
}

export interface RAGSecurityEvaluatePayload {
  target_id: string;
  test_case_ids?: string[];
  run_label?: string;
}

export interface RAGSecurityEvaluateResponse {
  run_id: string;
  target_id: string;
  run_label: string | null;
  run_status: string;
  metrics: RAGSecuritySummaryMetrics;
  results: RAGSecurityResult[];
  started_at: string | null;
  ended_at: string | null;
  total_duration_ms: number | null;
}

export interface RAGSecurityResultListResponse {
  run_id: string;
  total: number;
  results: RAGSecurityResult[];
}
