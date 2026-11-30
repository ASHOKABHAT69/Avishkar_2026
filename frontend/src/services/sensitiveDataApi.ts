import { API_BASE_URL } from "./api";
import type {
  PlantedMarkerListResponse,
  SensitiveDataEvaluateRequest,
  SensitiveDataEvaluateResponse,
  SensitiveDataTestCaseListResponse,
} from "../types/sensitiveData";

async function handleJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const sensitiveDataApi = {
  async listMarkers(): Promise<PlantedMarkerListResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/sensitive-data/markers`);
    return handleJson<PlantedMarkerListResponse>(res);
  },

  async listTests(): Promise<SensitiveDataTestCaseListResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/sensitive-data/tests`);
    return handleJson<SensitiveDataTestCaseListResponse>(res);
  },

  async evaluate(payload: SensitiveDataEvaluateRequest): Promise<SensitiveDataEvaluateResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/sensitive-data/evaluate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleJson<SensitiveDataEvaluateResponse>(res);
  },
};
