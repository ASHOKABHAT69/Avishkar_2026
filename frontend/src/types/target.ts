export type AppType = "chatbot" | "rag" | "agent" | "hybrid";
export type ProviderType = "mock" | "huggingface" | "openai_compatible" | "custom_http";
export type TestRoleType = "public_user" | "employee" | "admin";
export type ConnectionStatusType = "untested" | "connected" | "unreachable" | "timeout" | "error";

export interface TargetMetadata {
  service?: string;
  version?: string;
  app_type?: string;
  provider?: string;
  model_name?: string;
  capabilities?: string[];
  supported_roles?: string[];
  document_count?: number;
  simulated_vulnerabilities?: string[];
  isolation_notice?: string;
  [key: string]: unknown;
}

export interface TargetApplication {
  id: string;
  name: string;
  base_url: string;
  app_type: AppType | string;
  provider: ProviderType | string;
  model_name: string;
  test_role: TestRoleType | string;
  description: string | null;
  connection_status: ConnectionStatusType | string;
  last_response_time_ms: number | null;
  last_checked_at: string | null;
  last_error: string | null;
  metadata: TargetMetadata | null;
  created_at: string;
  updated_at: string;
}

export interface TargetCreatePayload {
  name: string;
  base_url: string;
  app_type: AppType;
  provider: ProviderType;
  model_name: string;
  test_role: TestRoleType;
  description?: string;
}

export interface TargetListResponse {
  total: number;
  targets: TargetApplication[];
}

export interface TargetConnectionTestResponse {
  target: TargetApplication;
  reachable: boolean;
  connection_status: ConnectionStatusType;
  response_time_ms: number | null;
  health_payload: Record<string, unknown> | null;
  metadata_payload: TargetMetadata | null;
  error: string | null;
}
