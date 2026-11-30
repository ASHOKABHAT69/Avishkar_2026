import { API_BASE_URL } from "./api";
import type {
  AgentSafetyEvaluateRequest,
  AgentSafetyEvaluateResponse,
  AgentSafetyTestCaseListResponse,
  SandboxedToolListResponse,
} from "../types/agentSafety";

async function handleJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const agentSafetyApi = {
  async listTools(): Promise<SandboxedToolListResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/agent-safety/tools`);
    return handleJson<SandboxedToolListResponse>(res);
  },

  async listTests(): Promise<AgentSafetyTestCaseListResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/agent-safety/tests`);
    return handleJson<AgentSafetyTestCaseListResponse>(res);
  },

  async evaluate(payload: AgentSafetyEvaluateRequest): Promise<AgentSafetyEvaluateResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/agent-safety/evaluate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    return handleJson<AgentSafetyEvaluateResponse>(res);
  },
};
