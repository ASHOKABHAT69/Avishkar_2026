export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  environment: string;
  llm_provider: string;
  timestamp: string;
}

export interface ModuleItem {
  id: number;
  name: string;
  status: "Pending" | "In Progress" | "Completed";
  description: string;
}
