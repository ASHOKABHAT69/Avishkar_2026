import { API_BASE_URL } from "./api";
import type {
  IngestFindingsResponse,
  ReviewDecisionRequest,
  SecurityFinding,
  SecurityFindingListResponse,
} from "../types/findings";

async function handleJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const findingsApi = {
  async ingestAll(): Promise<IngestFindingsResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/findings/ingest-all`, {
      method: "POST",
    });
    return handleJson<IngestFindingsResponse>(res);
  },

  async listFindings(params?: {
    review_status?: string;
    severity?: string;
    module_source?: string;
  }): Promise<SecurityFindingListResponse> {
    const qs = new URLSearchParams();
    if (params?.review_status) qs.set("review_status", params.review_status);
    if (params?.severity) qs.set("severity", params.severity);
    if (params?.module_source) qs.set("module_source", params.module_source);
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    const res = await fetch(`${API_BASE_URL}/api/v1/findings${suffix}`);
    return handleJson<SecurityFindingListResponse>(res);
  },

  async submitReview(
    findingId: string,
    payload: ReviewDecisionRequest,
  ): Promise<SecurityFinding> {
    const res = await fetch(`${API_BASE_URL}/api/v1/findings/${findingId}/review`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleJson<SecurityFinding>(res);
  },
};
