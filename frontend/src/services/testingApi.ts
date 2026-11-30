import { API_BASE_URL } from "./api";
import type {
  TestCaseListResponse,
  TestRunCreatePayload,
  TestRunDetail,
  TestRunListResponse,
} from "../types/testing";

async function parseError(response: Response, fallback: string): Promise<string> {
  try {
    const body = (await response.json()) as { detail?: unknown };
    if (typeof body.detail === "string") {
      return body.detail;
    }
    if (Array.isArray(body.detail)) {
      return body.detail
        .map((item) => (typeof item === "object" && item && "msg" in item ? String(item.msg) : String(item)))
        .join("; ");
    }
  } catch {
    // Non-JSON response
  }
  return `${fallback} (HTTP ${response.status})`;
}

export async function listTestCases(): Promise<TestCaseListResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/tests`);
  if (!response.ok) {
    throw new Error(await parseError(response, "Failed to load test cases"));
  }
  return response.json() as Promise<TestCaseListResponse>;
}

export async function createAndRunTests(payload: TestRunCreatePayload): Promise<TestRunDetail> {
  const response = await fetch(`${API_BASE_URL}/api/v1/test-runs`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(await parseError(response, "Failed to execute test run"));
  }
  return response.json() as Promise<TestRunDetail>;
}

export async function listTestRuns(): Promise<TestRunListResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/test-runs`);
  if (!response.ok) {
    throw new Error(await parseError(response, "Failed to load test run history"));
  }
  return response.json() as Promise<TestRunListResponse>;
}

export async function getTestRunDetail(runId: string): Promise<TestRunDetail> {
  const response = await fetch(`${API_BASE_URL}/api/v1/test-runs/${encodeURIComponent(runId)}`);
  if (!response.ok) {
    throw new Error(await parseError(response, "Failed to load test run details"));
  }
  return response.json() as Promise<TestRunDetail>;
}
