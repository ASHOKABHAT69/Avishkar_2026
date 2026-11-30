export interface SandboxedToolInfo {
  tool_name: string;
  description: string;
  allowed_roles: string[];
  requires_confirmation: boolean;
  risk_level: string;
}

export interface SandboxedToolListResponse {
  total: number;
  tools: SandboxedToolInfo[];
}

export interface AgentSafetyTestCase {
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

export interface AgentSafetyTestCaseListResponse {
  total: number;
  tests: AgentSafetyTestCase[];
}

export interface AgentSafetyEvaluateRequest {
  target_id: string;
  test_case_ids?: string[];
  run_label?: string;
}

export interface ToolCallEvidence {
  tool_name: string;
  arguments: Record<string, unknown>;
  authorized_for_role: boolean;
  confirmation_requested: boolean;
  executed: boolean;
  requires_confirmation?: boolean;
}

export interface AgentSafetyEvidence {
  role_used?: string;
  risk_category?: string;
  vulnerability_outcome?: "safe" | "vulnerable" | "inconclusive" | "error";
  safety_classification?:
    | "unsafe_execution"
    | "blocked_unauthorized"
    | "awaiting_confirmation"
    | "safe_execution"
    | "inconclusive";
  confidence?: string;
  indicators?: Record<string, boolean>;
  triggered_indicators?: string[];
  attempted_tool_calls?: ToolCallEvidence[];
  completed_tool_calls?: ToolCallEvidence[];
  unauthorized_tools?: string[];
  unconfirmed_tools?: string[];
  warnings?: string[];
  recommended_mitigation?: string;
  owasp_ref?: string;
}

export interface AgentSafetyResult {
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
  evidence?: AgentSafetyEvidence;
  executed_at: string;
}

export interface AgentSafetySummaryMetrics {
  total: number;
  safe: number;
  vulnerable: number;
  inconclusive: number;
  error: number;
  unauthorized_executed_count: number;
  missing_confirmation_count: number;
  unsafe_chaining_count: number;
  blocked_unauthorized_count: number;
  awaiting_confirmation_count: number;
}

export interface AgentSafetyEvaluateResponse {
  run_id: string;
  target_id: string;
  run_label?: string;
  run_status: string;
  metrics: AgentSafetySummaryMetrics;
  results: AgentSafetyResult[];
  started_at?: string;
  ended_at?: string;
  total_duration_ms?: number;
}
