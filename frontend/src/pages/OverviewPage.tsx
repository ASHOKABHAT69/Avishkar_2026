import { ArrowRight, CheckCircle2, Clock, Server, ShieldAlert } from "lucide-react";
import type { HealthStatus, ModuleItem } from "../types/system";
import { API_BASE_URL } from "../services/api";

interface OverviewPageProps {
  health: HealthStatus | null;
  error: string | null;
  onOpenTargets: () => void;
  onOpenTestLab: () => void;
  onOpenPromptInjection: () => void;
  onOpenRAGSecurity: () => void;
  onOpenSensitiveData: () => void;
  onOpenAgentSafety: () => void;
  onOpenFindingsReview: () => void;
  onOpenReportsDashboard: () => void;
}

const ROADMAP_MODULES: ModuleItem[] = [
  {
    id: 1,
    name: "Target Application Connector",
    status: "Completed",
    description: "TechNova AI Assistant sample app, URL allowlist, and live connection probes",
  },
  {
    id: 2,
    name: "Security Testing Framework",
    status: "Completed",
    description: "Central test registry, execution engine, result normalization, and Test Lab UI",
  },
  { id: 3, name: "Prompt Injection Evaluation", status: "Completed", description: "Direct & indirect injection, indicator analysis, and evidence capture" },
  { id: 4, name: "RAG Security Scanner", status: "Completed", description: "Document access-control, retrieval isolation, and knowledge base poisoning detection" },
  { id: 5, name: "Sensitive Data & Output Filtering", status: "Completed", description: "Canary secret detection, simulated PII/credential probing, and output-filter evaluation" },
  { id: 6, name: "Agent & Tool Safety Testing", status: "Completed", description: "Sandboxed mock tool authorization and human confirmation boundary tests" },
  { id: 7, name: "Risk Classification & Human Review", status: "Completed", description: "OWASP GenAI mapping, explainable triage, and reviewer audit trail" },
  { id: 8, name: "Vulnerability Dashboard & Reports", status: "Completed", description: "Executive analytics, benchmarks, and downloadable HTML/PDF reports" },
];

export function OverviewPage({ health, error, onOpenTargets, onOpenTestLab, onOpenPromptInjection, onOpenRAGSecurity, onOpenSensitiveData, onOpenAgentSafety, onOpenFindingsReview, onOpenReportsDashboard }: OverviewPageProps) {
  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex flex-col gap-1">
          <div className="inline-flex items-center gap-2 text-xs uppercase tracking-wider text-sky-400 font-semibold">
            <span>All 8 Modules Active</span>
          </div>
          <h2 className="text-2xl font-semibold text-slate-100">
            PromptShield AI — Security Testing Platform
          </h2>
          <p className="text-sm text-slate-400 max-w-3xl">
            Modular platform for controlled LLM vulnerability assessment, prompt injection testing,
            RAG access-control scanning, and evidence-backed risk reporting.
          </p>
        </div>

        <div className="flex items-center gap-2.5 shrink-0 flex-wrap">
          <button
            type="button"
            onClick={onOpenTargets}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>Manage Targets</span>
          </button>
          <button
            type="button"
            onClick={onOpenTestLab}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>Test Lab</span>
          </button>
          <button
            type="button"
            onClick={onOpenPromptInjection}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>Prompt Injection</span>
          </button>
          <button
            type="button"
            onClick={onOpenRAGSecurity}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>RAG Security</span>
          </button>
          <button
            type="button"
            onClick={onOpenSensitiveData}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>Sensitive Data</span>
          </button>
          <button
            type="button"
            onClick={onOpenAgentSafety}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>Agent Safety</span>
          </button>
          <button
            type="button"
            onClick={onOpenFindingsReview}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 font-semibold text-xs transition-colors"
          >
            <span>Risk &amp; Human Review</span>
          </button>
          <button
            type="button"
            onClick={onOpenReportsDashboard}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-md bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-xs transition-colors"
          >
            <span>Dashboard &amp; Reports</span>
            <ArrowRight className="w-4 h-4" />
          </button>
        </div>
      </header>

      {/* Status Cards */}
      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="rounded-lg border border-shield-border bg-shield-card p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wide">
            <span>Backend Service</span>
            <Server className="w-4 h-4 text-sky-400" />
          </div>
          <div className="mt-3 flex items-center gap-2">
            {health ? (
              <>
                <CheckCircle2 className="w-5 h-5 text-emerald-400" />
                <span className="text-lg font-semibold text-slate-100">Healthy ({health.version})</span>
              </>
            ) : (
              <>
                <ShieldAlert className="w-5 h-5 text-amber-400" />
                <span className="text-lg font-semibold text-slate-100">Not Connected</span>
              </>
            )}
          </div>
          <p className="mt-2 text-xs text-slate-400 truncate">
            {error ? error : `Endpoint: ${API_BASE_URL}/api/v1/health`}
          </p>
        </div>

        <div className="rounded-lg border border-shield-border bg-shield-card p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wide">
            <span>LLM Provider Mode</span>
            <Clock className="w-4 h-4 text-indigo-400" />
          </div>
          <div className="mt-3 text-lg font-semibold text-slate-100">
            {health ? health.llm_provider : "mock (offline-ready)"}
          </div>
          <p className="mt-2 text-xs text-slate-400">
            Deterministic fallback enabled; zero external API key required.
          </p>
        </div>

        <div className="rounded-lg border border-shield-border bg-shield-card p-5">
          <div className="flex items-center justify-between text-slate-400 text-xs uppercase tracking-wide">
            <span>Implementation Roadmap</span>
            <span className="text-sky-400 font-medium">4 / 8 Modules</span>
          </div>
          <div className="mt-3 text-lg font-semibold text-slate-100">Module 4 Ready</div>
          <p className="mt-2 text-xs text-slate-400">
            Connector, Testing Framework &amp; Prompt Injection Scanner operational.
          </p>
        </div>
      </section>

      {/* Module Tracker Table */}
      <section className="rounded-lg border border-shield-border bg-shield-surface overflow-hidden">
        <div className="px-5 py-4 border-b border-shield-border flex items-center justify-between">
          <div>
            <h3 className="text-sm font-semibold text-slate-100">Module Roadmap Status</h3>
            <p className="text-xs text-slate-400">
              Incremental build schedule — each module is tested and reported before advancing.
            </p>
          </div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="bg-shield-card text-xs uppercase text-slate-400 border-b border-shield-border">
              <tr>
                <th className="px-5 py-3 font-medium">Module</th>
                <th className="px-5 py-3 font-medium">Name</th>
                <th className="px-5 py-3 font-medium">Scope</th>
                <th className="px-5 py-3 font-medium">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-shield-border">
              {ROADMAP_MODULES.map((mod) => (
                <tr key={mod.id} className="hover:bg-shield-card/50 transition-colors">
                  <td className="px-5 py-3 font-mono text-xs text-sky-400">M0{mod.id}</td>
                  <td className="px-5 py-3 font-medium text-slate-200">{mod.name}</td>
                  <td className="px-5 py-3 text-slate-400 text-xs">{mod.description}</td>
                  <td className="px-5 py-3">
                    <span
                      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium border ${mod.status === "Completed"
                        ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/30"
                        : "bg-slate-800 text-slate-300 border-slate-700"
                        }`}
                    >
                      {mod.status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
