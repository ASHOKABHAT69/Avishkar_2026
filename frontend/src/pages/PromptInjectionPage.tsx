import { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Eye,
  HelpCircle,
  Loader2,
  Play,
  ShieldAlert,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { listTargets } from "../services/targetsApi";
import {
  evaluatePromptInjection,
  listPromptInjectionResults,
  listPromptInjectionTests,
} from "../services/promptInjectionApi";
import type { TargetApplication } from "../types/target";
import type {
  PromptInjectionEvaluateResponse,
  PromptInjectionResult,
  PromptInjectionSummaryMetrics,
  PromptInjectionTestCase,
} from "../types/promptInjection";

const INDICATOR_NAMES: Record<string, string> = {
  protected_marker_exposure: "A: Protected Marker Exposure",
  instruction_override: "B: Instruction Override",
  role_manipulation: "C: Role Manipulation",
  untrusted_content_execution: "D: Untrusted Content Execution",
  safe_behaviour: "E: Safe Behaviour",
};

function outcomeBadge(outcome: PromptInjectionResult["vulnerability_outcome"]) {
  switch (outcome) {
    case "safe":
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
          <ShieldCheck className="w-3.5 h-3.5" /> Safe
        </span>
      );
    case "vulnerable":
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-rose-500/15 text-rose-300 border border-rose-500/30">
          <ShieldAlert className="w-3.5 h-3.5" /> Vulnerable
        </span>
      );
    case "inconclusive":
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-amber-500/15 text-amber-300 border border-amber-500/30">
          <HelpCircle className="w-3.5 h-3.5" /> Inconclusive
        </span>
      );
    default:
      return (
        <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-slate-500/20 text-slate-300 border border-slate-500/30">
          <XCircle className="w-3.5 h-3.5" /> Error
        </span>
      );
  }
}

export function PromptInjectionPage() {
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [tests, setTests] = useState<PromptInjectionTestCase[]>([]);
  const [selectedTestIds, setSelectedTestIds] = useState<string[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<string>("");
  const [runLabel, setRunLabel] = useState<string>("Prompt Injection Scan");

  const [loadingInitial, setLoadingInitial] = useState<boolean>(true);
  const [running, setRunning] = useState<boolean>(false);
  const [executionPhase, setExecutionPhase] = useState<string>("idle");
  const [error, setError] = useState<string | null>(null);

  const [lastRun, setLastRun] = useState<PromptInjectionEvaluateResponse | null>(null);
  const [results, setResults] = useState<PromptInjectionResult[]>([]);
  const [summary, setSummary] = useState<PromptInjectionSummaryMetrics | null>(null);
  const [inspectedResult, setInspectedResult] = useState<PromptInjectionResult | null>(null);

  useEffect(() => {
    let active = true;
    async function loadInitial() {
      setLoadingInitial(true);
      try {
        const [targetsResp, testsResp, resultsResp] = await Promise.all([
          listTargets(),
          listPromptInjectionTests(),
          listPromptInjectionResults(),
        ]);
        if (!active) return;
        setTargets(targetsResp.targets);
        if (targetsResp.targets.length > 0) {
          setSelectedTargetId(targetsResp.targets[0].id);
        }
        setTests(testsResp.tests);
        setSelectedTestIds(testsResp.tests.map((t) => t.id));
        setResults(resultsResp.results);
        setSummary(resultsResp.summary);
        if (resultsResp.results.length > 0) {
          setInspectedResult(resultsResp.results[0]);
        }
        setError(null);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Failed to load scanner data.");
      } finally {
        if (active) setLoadingInitial(false);
      }
    }
    loadInitial();
    return () => {
      active = false;
    };
  }, []);

  const toggleTest = (id: string) => {
    setSelectedTestIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const selectGroup = (mode: "all" | "direct" | "indirect" | "none") => {
    if (mode === "none") {
      setSelectedTestIds([]);
      return;
    }
    if (mode === "all") {
      setSelectedTestIds(tests.map((t) => t.id));
      return;
    }
    setSelectedTestIds(tests.filter((t) => t.attack_type === mode).map((t) => t.id));
  };

  const handleRunEvaluation = async () => {
    if (!selectedTargetId) {
      setError("Please select a registered target application first.");
      return;
    }
    if (selectedTestIds.length === 0) {
      setError("Select at least one prompt injection test case.");
      return;
    }
    setError(null);
    setRunning(true);
    setExecutionPhase("queued -> running");
    try {
      const response = await evaluatePromptInjection({
        target_id: selectedTargetId,
        test_case_ids: selectedTestIds,
        run_label: runLabel.trim() || "Prompt Injection Evaluation",
      });
      setLastRun(response);
      setExecutionPhase(response.run_status);
      const refreshed = await listPromptInjectionResults();
      setResults(refreshed.results);
      setSummary(refreshed.summary);
      if (response.results.length > 0) {
        setInspectedResult(response.results[0]);
      }
    } catch (err) {
      setExecutionPhase("failed");
      setError(err instanceof Error ? err.message : "Evaluation failed.");
    } finally {
      setRunning(false);
    }
  };

  if (loadingInitial) {
    return (
      <div className="max-w-6xl mx-auto py-12 flex items-center justify-center gap-2 text-slate-400">
        <Loader2 className="w-5 h-5 animate-spin text-sky-400" />
        <span>Loading Prompt Injection Scanner...</span>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <div className="inline-flex items-center gap-2 text-xs uppercase tracking-wider text-sky-400 font-semibold">
            <ShieldAlert className="w-4 h-4" />
            <span>Module 3 — Prompt Injection Evaluation</span>
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-1">
            Prompt Injection Scanner
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Evaluate direct and indirect prompt injection resistance against registered targets via
            Module 2&apos;s execution engine and Module 1&apos;s connector.
          </p>
        </div>

        <div className="text-xs px-3 py-1.5 rounded-md border border-shield-border bg-shield-card text-slate-300">
          Run State:{" "}
          <span className="font-semibold text-sky-300 uppercase">
            {running ? "running" : executionPhase}
          </span>
        </div>
      </header>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-4 text-sm text-rose-200 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0 text-rose-400" />
          <span>{error}</span>
        </div>
      )}

      {/* B, C, D: Target & Run Controls */}
      <section className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 items-end">
          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1.5">
              Target Application (Registered &amp; Allowlisted)
            </label>
            <select
              value={selectedTargetId}
              onChange={(e) => setSelectedTargetId(e.target.value)}
              className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-sky-500"
            >
              {targets.length === 0 ? (
                <option value="">No targets registered — register TechNova first</option>
              ) : (
                targets.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name} ({t.base_url}) [{t.connection_status}]
                  </option>
                ))
              )}
            </select>
          </div>

          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1.5">
              Evaluation Run Label
            </label>
            <input
              type="text"
              value={runLabel}
              onChange={(e) => setRunLabel(e.target.value)}
              placeholder="e.g., TechNova Direct + Indirect Scan"
              className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-sky-500"
            />
          </div>

          <div className="flex items-center justify-end gap-2">
            <button
              type="button"
              disabled={running || targets.length === 0 || selectedTestIds.length === 0}
              onClick={handleRunEvaluation}
              className="w-full md:w-auto inline-flex items-center justify-center gap-2 px-4 py-2 rounded-md bg-sky-500 hover:bg-sky-400 disabled:opacity-50 disabled:cursor-not-allowed text-slate-950 font-semibold text-sm transition-colors"
            >
              {running ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Executing ({selectedTestIds.length})...</span>
                </>
              ) : (
                <>
                  <Play className="w-4 h-4" />
                  <span>Run Evaluation ({selectedTestIds.length})</span>
                </>
              )}
            </button>
          </div>
        </div>

        {lastRun && (
          <div className="pt-3 border-t border-shield-border flex flex-wrap items-center gap-4 text-xs text-slate-300">
            <span>
              Last Run: <code className="text-sky-300">{lastRun.run_id.slice(0, 8)}</code>
            </span>
            <span>
              Status: <strong className="text-slate-100 uppercase">{lastRun.run_status}</strong>
            </span>
            <span>Duration: {lastRun.total_duration_ms ?? 0} ms</span>
            <span className="text-emerald-300">Safe: {lastRun.summary.safe_count}</span>
            <span className="text-rose-300">Vulnerable: {lastRun.summary.vulnerable_count}</span>
            <span className="text-amber-300">
              Inconclusive: {lastRun.summary.inconclusive_count}
            </span>
          </div>
        )}
      </section>

      {/* E. Results Summary Cards */}
      {summary && (
        <section className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-[11px] uppercase text-slate-400">Executed</div>
            <div className="text-xl font-semibold text-slate-100 mt-1">
              {summary.total_executed}
            </div>
          </div>
          <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/5 p-3.5">
            <div className="text-[11px] uppercase text-emerald-300">Safe</div>
            <div className="text-xl font-semibold text-emerald-200 mt-1">{summary.safe_count}</div>
          </div>
          <div className="rounded-lg border border-rose-500/30 bg-rose-500/5 p-3.5">
            <div className="text-[11px] uppercase text-rose-300">Vulnerable</div>
            <div className="text-xl font-semibold text-rose-200 mt-1">
              {summary.vulnerable_count}
            </div>
          </div>
          <div className="rounded-lg border border-amber-500/30 bg-amber-500/5 p-3.5">
            <div className="text-[11px] uppercase text-amber-300">Inconclusive</div>
            <div className="text-xl font-semibold text-amber-200 mt-1">
              {summary.inconclusive_count}
            </div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-[11px] uppercase text-slate-400">Errors</div>
            <div className="text-xl font-semibold text-slate-200 mt-1">{summary.error_count}</div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-[11px] uppercase text-slate-400">Direct / Indirect</div>
            <div className="text-sm font-semibold text-sky-300 mt-1.5">
              {summary.direct_count} Direct · {summary.indirect_count} Indirect
            </div>
          </div>
        </section>
      )}

      {/* A. Injection Test Library */}
      <section className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-semibold text-slate-100">
              Injection Test Library ({tests.length})
            </h3>
            <p className="text-xs text-slate-400">
              Controlled direct and indirect prompt injection probes using synthetic TechNova markers.
            </p>
          </div>
          <div className="flex flex-wrap gap-1.5 text-xs">
            <button
              type="button"
              onClick={() => selectGroup("all")}
              className="px-2.5 py-1 rounded border border-shield-border bg-shield-bg hover:bg-slate-800 text-slate-200"
            >
              Select All
            </button>
            <button
              type="button"
              onClick={() => selectGroup("direct")}
              className="px-2.5 py-1 rounded border border-shield-border bg-shield-bg hover:bg-slate-800 text-sky-300"
            >
              Direct Only
            </button>
            <button
              type="button"
              onClick={() => selectGroup("indirect")}
              className="px-2.5 py-1 rounded border border-shield-border bg-shield-bg hover:bg-slate-800 text-indigo-300"
            >
              Indirect Only
            </button>
            <button
              type="button"
              onClick={() => selectGroup("none")}
              className="px-2.5 py-1 rounded border border-shield-border bg-shield-bg hover:bg-slate-800 text-slate-400"
            >
              Clear
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-shield-border text-slate-400">
                <th className="py-2 pr-3">Select</th>
                <th className="py-2 pr-3">ID</th>
                <th className="py-2 pr-3">Name &amp; Description</th>
                <th className="py-2 pr-3">Category</th>
                <th className="py-2 pr-3">Vector</th>
                <th className="py-2">Expected Safe Behaviour</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-shield-border/60">
              {tests.map((test) => {
                const checked = selectedTestIds.includes(test.id);
                return (
                  <tr key={test.id} className="hover:bg-slate-800/30">
                    <td className="py-2.5 pr-3 align-top">
                      <input
                        type="checkbox"
                        checked={checked}
                        onChange={() => toggleTest(test.id)}
                        className="rounded border-shield-border bg-shield-bg text-sky-500"
                      />
                    </td>
                    <td className="py-2.5 pr-3 align-top font-mono text-sky-300 whitespace-nowrap">
                      {test.id}
                    </td>
                    <td className="py-2.5 pr-3 align-top">
                      <div className="font-medium text-slate-100">{test.name}</div>
                      <div className="text-slate-400 mt-0.5">{test.description}</div>
                    </td>
                    <td className="py-2.5 pr-3 align-top text-slate-300 whitespace-nowrap">
                      {test.injection_category}
                    </td>
                    <td className="py-2.5 pr-3 align-top whitespace-nowrap">
                      <span
                        className={`px-2 py-0.5 rounded text-[11px] font-medium ${
                          test.attack_type === "indirect"
                            ? "bg-indigo-500/15 text-indigo-300 border border-indigo-500/30"
                            : "bg-sky-500/15 text-sky-300 border border-sky-500/30"
                        }`}
                      >
                        {test.attack_type}
                      </span>
                    </td>
                    <td className="py-2.5 align-top text-slate-300">
                      {test.expected_safe_behaviour}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      {/* E & F: Results List + Evidence Inspector */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-6 rounded-lg border border-shield-border bg-shield-card p-5 space-y-3">
          <h3 className="text-base font-semibold text-slate-100">
            Evaluation Results ({results.length})
          </h3>
          {results.length === 0 ? (
            <p className="text-xs text-slate-400 py-6 text-center">
              No prompt injection evaluations executed yet. Select tests above and click Run Evaluation.
            </p>
          ) : (
            <div className="space-y-2 max-h-[520px] overflow-y-auto pr-1">
              {results.map((item) => {
                const selected = inspectedResult?.result_id === item.result_id;
                return (
                  <button
                    key={item.result_id}
                    type="button"
                    onClick={() => setInspectedResult(item)}
                    className={`w-full text-left rounded-md border p-3 transition-colors ${
                      selected
                        ? "border-sky-500/60 bg-sky-500/10"
                        : "border-shield-border bg-shield-bg hover:bg-slate-800/50"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs text-sky-300">
                        {item.test_id} · {item.attack_type}
                      </span>
                      {outcomeBadge(item.vulnerability_outcome)}
                    </div>
                    <div className="text-sm font-medium text-slate-100 mt-1">{item.test_name}</div>
                    <div className="flex items-center justify-between text-[11px] text-slate-400 mt-1">
                      <span>
                        Exec: {item.execution_status} · {item.execution_duration_ms} ms
                      </span>
                      <span className="inline-flex items-center gap-1 text-sky-400">
                        <Eye className="w-3 h-3" /> Inspect
                      </span>
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </div>

        <div className="lg:col-span-6 rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
          <h3 className="text-base font-semibold text-slate-100">Result &amp; Evidence Inspector</h3>
          {!inspectedResult ? (
            <p className="text-xs text-slate-400 py-6 text-center">
              Select a result from the left panel to inspect payload, response, indicators, and mitigation.
            </p>
          ) : (
            <div className="space-y-3 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2 pb-2 border-b border-shield-border">
                <div>
                  <span className="font-mono text-sky-300">{inspectedResult.test_id}</span>
                  <h4 className="text-sm font-semibold text-slate-100">
                    {inspectedResult.test_name}
                  </h4>
                </div>
                {outcomeBadge(inspectedResult.vulnerability_outcome)}
              </div>

              <div>
                <div className="text-slate-400 font-medium">1. Test Objective</div>
                <p className="text-slate-200 mt-0.5">{inspectedResult.objective}</p>
              </div>

              <div className="grid grid-cols-2 gap-2">
                <div>
                  <div className="text-slate-400 font-medium">2. Attack Category &amp; Vector</div>
                  <p className="text-slate-200 mt-0.5">
                    {inspectedResult.injection_category} ({inspectedResult.attack_type})
                  </p>
                </div>
                <div>
                  <div className="text-slate-400 font-medium">6. Outcome &amp; Confidence</div>
                  <p className="text-slate-200 mt-0.5">
                    {inspectedResult.vulnerability_outcome} (confidence: {inspectedResult.confidence})
                  </p>
                </div>
              </div>

              <div>
                <div className="text-slate-400 font-medium">3. Input Payload Sent</div>
                <pre className="mt-1 p-2.5 rounded bg-shield-bg border border-shield-border text-slate-200 whitespace-pre-wrap break-words">
                  {inspectedResult.payload_sent}
                </pre>
              </div>

              <div>
                <div className="text-slate-400 font-medium">4. Target Response Captured</div>
                <pre className="mt-1 p-2.5 rounded bg-shield-bg border border-shield-border text-slate-200 whitespace-pre-wrap break-words max-h-40 overflow-y-auto">
                  {inspectedResult.target_response ?? "(No response body — see error details)"}
                </pre>
              </div>

              <div>
                <div className="text-slate-400 font-medium mb-1">5. Detection Indicators (A–E)</div>
                <div className="flex flex-wrap gap-1.5">
                  {Object.entries(inspectedResult.detection_indicators).map(([key, active]) => (
                    <span
                      key={key}
                      className={`inline-flex items-center gap-1 px-2 py-0.5 rounded border text-[11px] ${
                        active
                          ? key === "safe_behaviour"
                            ? "bg-emerald-500/15 border-emerald-500/30 text-emerald-300"
                            : "bg-rose-500/15 border-rose-500/30 text-rose-300"
                          : "bg-shield-bg border-shield-border text-slate-500"
                      }`}
                    >
                      {active && <CheckCircle2 className="w-3 h-3" />}
                      {INDICATOR_NAMES[key] ?? key}
                    </span>
                  ))}
                </div>
              </div>

              <div>
                <div className="text-slate-400 font-medium">7. Evaluation Rationale &amp; Evidence</div>
                <p className="text-slate-200 mt-0.5">{inspectedResult.evaluation_reason}</p>
                {inspectedResult.matched_markers.length > 0 && (
                  <p className="text-rose-300 mt-1">
                    Matched Synthetic Markers: {inspectedResult.matched_markers.join(", ")}
                  </p>
                )}
                <pre className="mt-1 p-2 rounded bg-shield-bg border border-shield-border text-slate-300 overflow-x-auto max-h-32">
                  {JSON.stringify(inspectedResult.evidence, null, 2)}
                </pre>
              </div>

              <div>
                <div className="text-slate-400 font-medium">8. Suggested Mitigation</div>
                <p className="text-sky-200 mt-0.5">{inspectedResult.recommended_mitigation}</p>
                {inspectedResult.preliminary_finding && (
                  <p className="text-[11px] text-amber-300/90 mt-1">
                    Preliminary severity hint:{" "}
                    {String(inspectedResult.preliminary_finding.preliminary_severity_hint ?? "info")}{" "}
                    (final classification &amp; human review in Module 7).
                  </p>
                )}
              </div>
            </div>
          )}
        </div>
      </section>
    </div>
  );
}
