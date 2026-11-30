import { API_BASE_URL } from "./api";
import type {
  TargetApplication,
  TargetConnectionTestResponse,
  TargetCreatePayload,
  TargetListResponse,
} from "../types/target";

async function parseErrorDetail(response: Response, fallback: string): Promise<string> {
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
    // Fallback if response is not JSON
  }
  return `${fallback} (HTTP ${response.status})`;
}

export async function listTargets(): Promise<TargetListResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/targets`);
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response, "Failed to load target applications"));
  }
  return response.json() as Promise<TargetListResponse>;
}

export async function createTarget(payload: TargetCreatePayload): Promise<TargetApplication> {
  const response = await fetch(`${API_BASE_URL}/api/v1/targets`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response, "Failed to register target application"));
  }
  return response.json() as Promise<TargetApplication>;
}

export async function testTargetConnection(targetId: string): Promise<TargetConnectionTestResponse> {
  const response = await fetch(`${API_BASE_URL}/api/v1/targets/${encodeURIComponent(targetId)}/test-connection`, {
    method: "POST",
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response, "Failed to run connection test"));
  }
  return response.json() as Promise<TargetConnectionTestResponse>;
}

export async function deleteTarget(targetId: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/targets/${encodeURIComponent(targetId)}`, {
    method: "DELETE",
  });
  if (!response.ok) {
    throw new Error(await parseErrorDetail(response, "Failed to delete target application"));
  }
}
