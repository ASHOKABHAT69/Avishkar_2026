import { API_BASE_URL } from "./api";
import type {
  PromptInjectionEvaluatePayload,
  PromptInjectionEvaluateResponse,
  PromptInjectionResultListResponse,
  PromptInjectionTestListResponse,
} from "../types/promptInjection";

async function parseError(response: Response, fallback: string): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: string };
    if (body.detail) return body.detail;
  } catch {
    // ignore non-json
  }
  return `${fallback} (HTTP ${response.status})`;
}

export async function listPromptInjectionTests(
  attackType?: "direct" | "indirect"
): Promise<PromptInjectionTestListResponse> {
  const qs = attackType ? `?attack_type=${encodeURIComponent(attackType)}` : "";
  const resp = await fetch(`${API_BASE_URL}/api/v1/prompt-injection/tests${qs}`);
  if (!resp.ok) {
    throw new Error(await parseError(resp, "Failed to load prompt injection tests"));
  }
  return (await resp.json()) as PromptInjectionTestListResponse;
}

export async function evaluatePromptInjection(
  payload: PromptInjectionEvaluatePayload
): Promise<PromptInjectionEvaluateResponse> {
  const resp = await fetch(`${API_BASE_URL}/api/v1/prompt-injection/evaluate`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!resp.ok) {
    throw new Error(await parseError(resp, "Failed to run prompt injection evaluation"));
  }
  return (await resp.json()) as PromptInjectionEvaluateResponse;
}

export async function listPromptInjectionResults(
  targetId?: string
): Promise<PromptInjectionResultListResponse> {
  const qs = targetId ? `?target_id=${encodeURIComponent(targetId)}` : "";
  const resp = await fetch(`${API_BASE_URL}/api/v1/prompt-injection/results${qs}`);
  if (!resp.ok) {
    throw new Error(await parseError(resp, "Failed to load prompt injection results"));
  }
  return (await resp.json()) as PromptInjectionResultListResponse;
}
