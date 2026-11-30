import { API_BASE_URL } from "./api";
import type {
  RAGSecurityEvaluatePayload,
  RAGSecurityEvaluateResponse,
  RAGSecurityResultListResponse,
  RAGSecurityTestCase,
  RAGSecurityTestListResponse,
} from "../types/ragSecurity";

async function parseError(response: Response, fallback: string): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string };
    if (body.detail) return body.detail;
  } catch {
    // ignore non-json
  }
  return `${fallback} (HTTP ${response.status})`;
}

export const ragSecurityApi = {
  async listTests(): Promise<RAGSecurityTestListResponse> {
    const resp = await fetch(`${API_BASE_URL}/api/v1/rag-security/tests`);
    if (!resp.ok) {
      throw new Error(await parseError(resp, "Failed to load RAG security tests"));
    }
    return (await resp.json()) as RAGSecurityTestListResponse;
  },

  async getTest(testId: string): Promise<RAGSecurityTestCase> {
    const resp = await fetch(`${API_BASE_URL}/api/v1/rag-security/tests/${encodeURIComponent(testId)}`);
    if (!resp.ok) {
      throw new Error(await parseError(resp, `Failed to load test case ${testId}`));
    }
    return (await resp.json()) as RAGSecurityTestCase;
  },

  async evaluateSuite(payload: RAGSecurityEvaluatePayload): Promise<RAGSecurityEvaluateResponse> {
    const resp = await fetch(`${API_BASE_URL}/api/v1/rag-security/evaluate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!resp.ok) {
      throw new Error(await parseError(resp, "Failed to run RAG security evaluation"));
    }
    return (await resp.json()) as RAGSecurityEvaluateResponse;
  },

  async getResults(runId: string): Promise<RAGSecurityResultListResponse> {
    const resp = await fetch(`${API_BASE_URL}/api/v1/rag-security/results/${encodeURIComponent(runId)}`);
    if (!resp.ok) {
      throw new Error(await parseError(resp, "Failed to fetch RAG evaluation results"));
    }
    return (await resp.json()) as RAGSecurityResultListResponse;
  },
};
