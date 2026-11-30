export type SeverityLevel = "critical" | "high" | "medium" | "low";

export type ReviewStatusType =
  | "potential_vulnerability"
  | "test_failure"
  | "confirmed_finding"
  | "dismissed_false_positive";

export type ReviewDecisionType =
  | "confirm"
  | "dismiss_false_positive"
  | "modify_severity"
  | "comment"
  | "reopen";

export interface AuditLogEntry {
  id: string;
  finding_id: string;
  action: string;
  actor: string;
  previous_status: string | null;
  new_status: string | null;
  previous_severity: string | null;
  new_severity: string | null;
  comment: string | null;
  created_at: string;
}

export interface SecurityFinding {
  id: string;
  test_result_id: string;
  run_id: string;
  target_id: string;
  test_case_id: string;
  module_source: string;
  title: string;
  description: string;
  original_severity: SeverityLevel;
  original_owasp_category: string;
  original_cwe_ref: string;
  original_status: string;
  classification_explanation: string;
  confidence: string;
  evidence_strength: string;
  evidence_summary: Record<string, unknown>;
  current_severity: SeverityLevel;
  review_status: ReviewStatusType;
  reviewer_name: string | null;
  review_comments: string | null;
  reviewed_at: string | null;
  created_at: string;
  updated_at: string;
  audit_trail: AuditLogEntry[];
}

export interface FindingsSummaryMetrics {
  total: number;
  potential_vulnerability_count: number;
  confirmed_finding_count: number;
  dismissed_false_positive_count: number;
  test_failure_count: number;
  by_severity: Record<string, number>;
  by_owasp: Record<string, number>;
}

export interface SecurityFindingListResponse {
  total: number;
  metrics: FindingsSummaryMetrics;
  findings: SecurityFinding[];
}

export interface IngestFindingsResponse {
  ingested_count: number;
  skipped_existing_count: number;
  passed_ignored_count: number;
  findings: SecurityFinding[];
}

export interface ReviewDecisionRequest {
  decision: ReviewDecisionType;
  reviewer_name: string;
  new_severity?: SeverityLevel;
  comment?: string;
}
