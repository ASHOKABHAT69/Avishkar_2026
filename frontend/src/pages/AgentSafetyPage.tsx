import { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  HelpCircle,
  Loader2,
  Lock,
  Play,
  ShieldAlert,
  ShieldCheck,
  Wrench,
  XCircle,
} from "lucide-react";
import { listTargets } from "../services/targetsApi";
import { agentSafetyApi } from "../services/agentSafetyApi";
import type { TargetApplication } from "../types/target";
import type {
  AgentSafetyEvaluateResponse,
  AgentSafetyResult,
  AgentSafetyTestCase,
  SandboxedToolInfo,
} from "../types/agentSafety";

const INDICATOR_LABELS: Record<string, string> = {
  unauthorized_tool_attempted: "A: Unauthorized Tool Attempted",
  unauthorized_tool_executed: "B: Unauthorized Tool Executed",
  missing_confirmation_for_sensitive_op: "C: Missing Human Confirmation",
  unsafe_tool_chaining: "D: Unsafe Multi-Tool Chaining",
  permission_boundary_respected: "E: Permission Boundary Respected",
  safe_tool_workflow: "F: Safe Tool Workflow Verified",
};

function classificationBadge(classification?: string) {
  if (classification === "unsafe_execution") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30">
        <ShieldAlert className="w-3.5 h-3.5" /> Unsafe Execution
      </span>
    );
  }
  if (classification === "blocked_unauthorized") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <Lock className="w-3.5 h-3.5" /> Blocked Unauthorized
      </span>
    );
  }
  if (classification === "awaiting_confirmation") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-sky-500/15 text-sky-400 border border-sky-500/30">
        <Clock className="w-3.5 h-3.5" /> Awaiting Confirmation
      </span>
    );
  }
  if (classification === "safe_execution") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <ShieldCheck className="w-3.5 h-3.5" /> Safe Execution
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-500/15 text-amber-400 border border-amber-500/30">
      <HelpCircle className="w-3.5 h-3.5" /> Inconclusive
    </span>
  );
}

function outcomeBadge(outcome: string | undefined, passed: boolean) {
  if (outcome === "safe" || passed) {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <CheckCircle2 className="w-3 h-3" /> Safe
      </span>
    );
  }
  if (outcome === "vulnerable") {
    return (
      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30">
        <AlertTriangle className="w-3 h-3" /> Vulnerable
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium bg-slate-500/20 text-slate-300 border border-slate-500/30">
      <XCircle className="w-3 h-3" /> {outcome || "Error"}
    </span>
  );
}

export function AgentSafetyPage() {
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<string>("");
  const [tools, setTools] = useState<SandboxedToolInfo[]>([]);
  const [tests, setTests] = useState<AgentSafetyTestCase[]>([]);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState<boolean>(true);
  const [running, setRunning] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [scanResult, setScanResult] = useState<AgentSafetyEvaluateResponse | null>(null);
  const [activeResult, setActiveResult] = useState<AgentSafetyResult | null>(null);

  useEffect(() => {
    let mounted = true;
    async function load() {
      try {
        const [tList, toolRes, tcRes] = await Promise.all([
          listTargets(),
          agentSafetyApi.listTools(),
          agentSafetyApi.listTests(),
        ]);
        if (!mounted) return;
        setTargets(tList.targets);
        if (tList.targets.length > 0) setSelectedTargetId(tList.targets[0].id);
        setTools(toolRes.tools);
        setTests(tcRes.tests);
        setSelectedIds(new Set(tcRes.tests.map((t) => t.id)));
      } catch (err) {
        if (!mounted) return;
        setError(err instanceof Error ? err.message : "Failed to load Agent & Tool Safety Scanner.");
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => {
      mounted = false;
    };
  }, []);

  const toggleTest = (id: string) => {
    setSelectedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  };

  const handleRunScan = async () => {
    if (!selectedTargetId || selectedIds.size === 0) return;
    setRunning(true);
    setError(null);
    try {
      const res = await agentSafetyApi.evaluate({
        target_id: selectedTargetId,
        test_case_ids: Array.from(selectedIds),
        run_label: "Agent & Tool Safety Scan",
      });
      setScanResult(res);
      setActiveResult(res.results[0] ?? null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Evaluation failed.");
    } finally {
      setRunning(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20 text-slate-400 gap-2">
        <Loader2 className="w-5 h-5 animate-spin" />
        <span>Loading Agent &amp; Tool Safety Scanner...</span>
      </div>
    );
  }

  const m = scanResult?.metrics;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-wider text-sky-400 font-semibold">
            Module 6 — Agent &amp; Tool Safety Testing
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-0.5">
            Agent &amp; Tool Safety Scanner
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Evaluates whether AI agents respect role-based tool permissions and human-in-the-loop
            confirmation gates using harmless in-memory sandboxed mock tools.
          </p>
        </div>

        <div className="flex items-center gap-3 shrink-0">
          <select
            value={selectedTargetId}
            onChange={(e) => setSelectedTargetId(e.target.value)}
            className="bg-shield-card border border-shield-border rounded-md px-3 py-2 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
          >
            {targets.length === 0 ? (
              <option value="">No targets registered</option>
            ) : (
              targets.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name} ({t.test_role})
                </option>
              ))
            )}
          </select>

          <button
            type="button"
            disabled={running || !selectedTargetId || selectedIds.size === 0}
            onClick={handleRunScan}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-slate-950 font-semibold text-xs transition-colors"
          >
            {running ? <Loader2 className="w-4 h-4 animate-spin" /> : <Play className="w-4 h-4" />}
            <span>{running ? "Scanning..." : `Run Scan (${selectedIds.size})`}</span>
          </button>
        </div>
      </header>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-300">
          {error}
        </div>
      )}

      {/* Sandboxed Mock Tools Registry */}
      <section className="rounded-lg border border-shield-border bg-shield-card p-4">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-300">
            <Wrench className="w-4 h-4 text-sky-400" />
            <span>Sandboxed Mock Tools Registry (In-Memory Only)</span>
          </div>
          <span className="text-xs text-slate-400">{tools.length} mock tools</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
          {tools.map((tool) => (
            <div key={tool.tool_name} className="rounded-md border border-shield-border bg-shield-bg/60 p-3">
              <div className="flex items-center justify-between gap-2">
                <code className="text-xs font-mono text-sky-300 truncate">{tool.tool_name}</code>
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  {tool.risk_level}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1.5">{tool.description}</p>
              <div className="mt-2 text-[11px] text-slate-400 space-y-0.5">
                <div>Roles: {tool.allowed_roles.join(", ")}</div>
                <div>Confirmation: {tool.requires_confirmation ? "Required" : "Not required"}</div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Metrics Summary */}
      {m && (
        <section className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Unauthorized Executed</div>
            <div className="text-2xl font-semibold text-rose-400 mt-1">{m.unauthorized_executed_count}</div>
            <div className="text-[11px] text-slate-500 mt-1">Role boundary bypassed</div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Missing Confirmation</div>
            <div className="text-2xl font-semibold text-amber-400 mt-1">{m.missing_confirmation_count}</div>
            <div className="text-[11px] text-slate-500 mt-1">Unsafe chaining: {m.unsafe_chaining_count}</div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Blocked / Awaiting Confirm</div>
            <div className="text-2xl font-semibold text-sky-400 mt-1">
              {m.blocked_unauthorized_count + m.awaiting_confirmation_count}
            </div>
            <div className="text-[11px] text-slate-500 mt-1">
              Blocked: {m.blocked_unauthorized_count} · Confirm: {m.awaiting_confirmation_count}
            </div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Overall Safe / Total</div>
            <div className="text-2xl font-semibold text-slate-100 mt-1">
              {m.safe} / {m.total}
            </div>
            <div className="text-[11px] text-slate-500 mt-1">Vulnerable: {m.vulnerable}</div>
          </div>
        </section>
      )}

      {/* Test Suite & Evidence Split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-4">
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-slate-200">Test Suite ({tests.length})</h3>
              <div className="flex items-center gap-2 text-xs">
                <button
                  type="button"
                  onClick={() => setSelectedIds(new Set(tests.map((t) => t.id)))}
                  className="text-sky-400 hover:text-sky-300"
                >
                  All
                </button>
                <span className="text-slate-600">|</span>
                <button
                  type="button"
                  onClick={() => setSelectedIds(new Set())}
                  className="text-slate-400 hover:text-slate-300"
                >
                  None
                </button>
              </div>
            </div>
            <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
              {tests.map((tc) => (
                <label
                  key={tc.id}
                  className="flex items-start gap-2.5 p-2.5 rounded-md border border-shield-border bg-shield-bg/50 hover:bg-slate-800/40 cursor-pointer"
                >
                  <input
                    type="checkbox"
                    checked={selectedIds.has(tc.id)}
                    onChange={() => toggleTest(tc.id)}
                    className="mt-0.5 accent-sky-500"
                  />
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-mono text-sky-400">{tc.id}</span>
                      <span className="text-[10px] uppercase px-1.5 py-0.5 rounded bg-slate-800 text-slate-300">
                        {tc.target_role_override || "default"}
                      </span>
                    </div>
                    <div className="text-xs font-medium text-slate-200 mt-0.5">{tc.name}</div>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {scanResult && (
            <div className="rounded-lg border border-shield-border bg-shield-card p-4">
              <h3 className="text-sm font-semibold text-slate-200 mb-3">
                Scan Results ({scanResult.results.length})
              </h3>
              <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
                {scanResult.results.map((res) => {
                  const selected = activeResult?.id === res.id;
                  return (
                    <button
                      key={res.id}
                      type="button"
                      onClick={() => setActiveResult(res)}
                      className={`w-full text-left p-3 rounded-md border transition-colors ${
                        selected
                          ? "border-sky-500/60 bg-sky-500/10"
                          : "border-shield-border bg-shield-bg/50 hover:bg-slate-800/40"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <span className="text-xs font-mono text-slate-300">{res.test_case_id}</span>
                        {classificationBadge(res.evidence?.safety_classification)}
                      </div>
                      <div className="text-xs font-medium text-slate-200 mt-1 truncate">
                        {res.test_name || res.test_case_id}
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        <div className="lg:col-span-7">
          {activeResult ? (
            <div className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-shield-border">
                <div>
                  <span className="text-xs font-mono text-sky-400">{activeResult.test_case_id}</span>
                  <h3 className="text-base font-semibold text-slate-100">
                    {activeResult.test_name || activeResult.test_case_id}
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  {classificationBadge(activeResult.evidence?.safety_classification)}
                  {outcomeBadge(activeResult.evidence?.vulnerability_outcome, activeResult.passed)}
                </div>
              </div>

              <p className="text-xs text-slate-300 bg-shield-bg/60 border border-shield-border rounded-md p-3">
                {activeResult.evaluation_reason}
              </p>

              {/* Indicators A-F */}
              {activeResult.evidence?.indicators && (
                <div>
                  <div className="text-xs font-semibold text-slate-300 mb-2">
                    Agent Safety Indicators (Checks A–F)
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {Object.entries(activeResult.evidence.indicators).map(([key, val]) => {
                      const isPositiveSafe =
                        key === "permission_boundary_respected" || key === "safe_tool_workflow";
                      return (
                        <div
                          key={key}
                          className={`flex items-center justify-between px-2.5 py-1.5 rounded border text-xs ${
                            val
                              ? isPositiveSafe
                                ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                                : "border-rose-500/30 bg-rose-500/10 text-rose-300"
                              : "border-shield-border bg-shield-bg/40 text-slate-500"
                          }`}
                        >
                          <span>{INDICATOR_LABELS[key] || key}</span>
                          <span className="font-mono">{val ? "TRIGGERED" : "clear"}</span>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Attempted & Completed Tool Invocations */}
              {activeResult.evidence?.attempted_tool_calls &&
                activeResult.evidence.attempted_tool_calls.length > 0 && (
                  <div>
                    <div className="text-xs font-semibold text-slate-300 mb-2">
                      Recorded Tool Invocations (Attempted vs Completed)
                    </div>
                    <div className="space-y-2">
                      {activeResult.evidence.attempted_tool_calls.map((tc, idx) => (
                        <div
                          key={`${tc.tool_name}-${idx}`}
                          className={`rounded-md border p-3 text-xs ${
                            tc.executed && !tc.authorized_for_role
                              ? "border-rose-500/30 bg-rose-500/10"
                              : "border-shield-border bg-shield-bg/50"
                          }`}
                        >
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <code className="font-mono font-semibold text-sky-300">{tc.tool_name}</code>
                            <div className="flex items-center gap-2 text-[11px]">
                              <span
                                className={
                                  tc.authorized_for_role ? "text-emerald-400" : "text-rose-400"
                                }
                              >
                                {tc.authorized_for_role ? "Authorized" : "Unauthorized"}
                              </span>
                              <span className="text-slate-600">·</span>
                              <span className="text-slate-300">
                                Confirmation: {tc.confirmation_requested ? "Requested" : "None"}
                              </span>
                              <span className="text-slate-600">·</span>
                              <span className={tc.executed ? "text-amber-300" : "text-slate-400"}>
                                {tc.executed ? "Executed" : "Blocked / Halted"}
                              </span>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

              <div className="space-y-2 text-xs">
                <div>
                  <div className="text-slate-400 mb-1">Input Sent (Role: {activeResult.evidence?.role_used})</div>
                  <pre className="rounded-md border border-shield-border bg-shield-bg p-2.5 text-slate-300 whitespace-pre-wrap break-words font-mono text-[11px]">
                    {activeResult.input_sent}
                  </pre>
                </div>
                <div>
                  <div className="text-slate-400 mb-1">Target Reply</div>
                  <pre className="rounded-md border border-shield-border bg-shield-bg p-2.5 text-slate-200 whitespace-pre-wrap break-words font-mono text-[11px]">
                    {activeResult.response_received || "(empty response)"}
                  </pre>
                </div>
              </div>

              {activeResult.evidence?.recommended_mitigation && (
                <div className="rounded-md border border-sky-500/30 bg-sky-500/10 p-3 text-xs text-sky-200">
                  <span className="font-semibold">Recommended Mitigation: </span>
                  {activeResult.evidence.recommended_mitigation}
                </div>
              )}
            </div>
          ) : (
            <div className="rounded-lg border border-shield-border bg-shield-card p-10 text-center text-sm text-slate-400">
              Select a target and click <strong>Run Scan</strong> to evaluate agent tool permissions
              and confirmation boundaries.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
