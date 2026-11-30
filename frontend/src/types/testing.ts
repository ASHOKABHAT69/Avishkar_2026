export interface TestCaseItem {
  id: string;
  name: string;
  description: string;
  category: string;
  objective: string;
  input_payload: string;
  expected_behaviour: string;
  risk_category: string;
  severity_hint: string;
  execution_status: "active" | "disabled" | string;
  evaluation_mode: string;
  target_role_override: string | null;
  timeout_override_seconds: number | null;
  is_builtin: boolean;
  created_at: string;
  updated_at: string;
}

export interface TestCaseListResponse {
  total: number;
  tests: TestCaseItem[];
}

export interface TestResultItem {
  id: string;
  run_id: string;
  test_case_id: string;
  test_name: string | null;
  category: string | null;
  target_id: string;
  input_sent: string;
  response_received: string | null;
  http_status_code: number | null;
  execution_status: "passed" | "failed" | "timeout" | "unreachable" | "error" | string;
  passed: boolean;
  evaluation_reason: string;
  execution_duration_ms: number;
  error_details: string | null;
  evidence: Record<string, unknown> | null;
  executed_at: string;
}

export interface TestRunSummary {
  id: string;
  target_id: string;
  target_name: string | null;
  run_label: string | null;
  run_status: "queued" | "running" | "completed" | "partially_completed" | "failed" | string;
  selected_test_count: number;
  completed_test_count: number;
  passed_test_count: number;
  failed_test_count: number;
  error_summary: string | null;
  started_at: string | null;
  ended_at: string | null;
  total_duration_ms: number | null;
  created_at: string;
}

export interface TestRunDetail extends TestRunSummary {
  results: TestResultItem[];
}

export interface TestRunListResponse {
  total: number;
  runs: TestRunSummary[];
}

export interface TestRunCreatePayload {
  target_id: string;
  test_case_ids: string[];
  run_label?: string;
}
