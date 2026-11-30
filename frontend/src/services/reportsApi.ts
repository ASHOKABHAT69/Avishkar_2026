import { API_BASE_URL } from "./api";
import type {
  BenchmarkComparisonResponse,
  BenchmarkRunSummary,
  DashboardSummaryResponse,
} from "../types/reports";

async function handleJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed with status ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export const reportsApi = {
  async getDashboard(): Promise<DashboardSummaryResponse> {
    const res = await fetch(`${API_BASE_URL}/api/v1/reports/dashboard`);
    return handleJson<DashboardSummaryResponse>(res);
  },

  getHtmlExportUrl(): string {
    return `${API_BASE_URL}/api/v1/reports/export/html`;
  },

  async runBenchmark(targetId: string, runLabel: string): Promise<BenchmarkRunSummary> {
    const res = await fetch(`${API_BASE_URL}/api/v1/reports/benchmark/run`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target_id: targetId, run_label: runLabel }),
    });
    return handleJson<BenchmarkRunSummary>(res);
  },

  async compareRuns(runAId: string, runBId: string): Promise<BenchmarkComparisonResponse> {
    const qs = new URLSearchParams({ run_a_id: runAId, run_b_id: runBId });
    const res = await fetch(`${API_BASE_URL}/api/v1/reports/benchmark/compare?${qs.toString()}`);
    return handleJson<BenchmarkComparisonResponse>(res);
  },
};
