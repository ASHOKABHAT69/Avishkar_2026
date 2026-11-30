import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Clock,
  FlaskConical,
  History,
  Loader2,
  Play,
  RefreshCw,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { listTargets } from "../services/targetsApi";
import {
  createAndRunTests,
  getTestRunDetail,
  listTestCases,
  listTestRuns,
} from "../services/testingApi";
import type { TargetApplication } from "../types/target";
import type { TestCaseItem, TestRunDetail, TestRunSummary } from "../types/testing";

function getRunBadge(status: string) {
  switch (status) {
    case "completed":
      return "bg-emerald-500/10 text-emerald-300 border-emerald-500/30";
    case "partially_completed":
      return "bg-amber-500/10 text-amber-300 border-amber-500/30";
    case "failed":
      return "bg-rose-500/10 text-rose-300 border-rose-500/30";
    case "running":
      return "bg-sky-500/10 text-sky-300 border-sky-500/30";
    default:
      return "bg-slate-800 text-slate-300 border-slate-700";
  }
}

function getResultBadge(status: string) {
  switch (status) {
    case "passed":
      return {
        label: "Passed",
        className: "bg-emerald-500/10 text-emerald-300 border-emerald-500/30",
        Icon: CheckCircle2,
      };
    case "timeout":
      return {
        label: "Timeout",
        className: "bg-amber-500/10 text-amber-300 border-amber-500/30",
        Icon: Clock,
      };
    case "unreachable":
    case "error":
    case "failed":
    default:
      return {
        label: status.charAt(0).toUpperCase() + status.slice(1),
        className: "bg-rose-500/10 text-rose-300 border-rose-500/30",
        Icon: XCircle,
      };
  }
}

export function TestLabPage() {
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [testCases, setTestCases] = useState<TestCaseItem[]>([]);
  const [runs, setRuns] = useState<TestRunSummary[]>([]);
  const [activeRun, setActiveRun] = useState<TestRunDetail | null>(null);

  const [selectedTargetId, setSelectedTargetId] = useState<string>("");
  const [selectedTestIds, setSelectedTestIds] = useState<string[]>([]);
  const [runLabel, setRunLabel] = useState<string>("");

  const [loadingInit, setLoadingInit] = useState<boolean>(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [running, setRunning] = useState<boolean>(false);
  const [runError, setRunError] = useState<string | null>(null);
  const [loadingDetailId, setLoadingDetailId] = useState<string | null>(null);

  const loadAll = useCallback(async () => {
    setLoadingInit(true);
    setLoadError(null);
    try {
      const [targetsData, casesData, runsData] = await Promise.all([
        listTargets(),
        listTestCases(),
        listTestRuns(),
      ]);
      setTargets(targetsData.targets);
      setTestCases(casesData.tests);
      setRuns(runsData.runs);

      setSelectedTargetId((prev) => {
        if (prev && targetsData.targets.some((t) => t.id === prev)) {
          return prev;
        }
        return targetsData.targets[0]?.id ?? "";
      });

      setSelectedTestIds((prev) => {
        if (prev.length > 0) return prev;
        return casesData.tests
          .filter((c) => c.execution_status === "active" && c.id !== "FW-TIMEOUT-06")
          .map((c) => c.id);
      });

      if (runsData.runs.length > 0) {
        const latest = await getTestRunDetail(runsData.runs[0].id);
        setActiveRun(latest);
      }
    } catch (err) {
      setLoadError(err instanceof Error ? err.message : "Failed to initialize Test Lab");
    } finally {
      setLoadingInit(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const toggleTestId = (id: string) => {
    setSelectedTestIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const selectAllActive = () => {
    setSelectedTestIds(
      testCases.filter((c) => c.execution_status === "active").map((c) => c.id)
    );
  };

  const selectBaselineSafe = () => {
    setSelectedTestIds(
      testCases
        .filter((c) => c.execution_status === "active" && c.id !== "FW-TIMEOUT-06")
        .map((c) => c.id)
    );
  };

  const clearSelection = () => {
    setSelectedTestIds([]);
  };

  const handleStartRun = async (event: FormEvent) => {
    event.preventDefault();
    if (!selectedTargetId || selectedTestIds.length === 0) {
      setRunError("Select a registered target and at least one active test case.");
      return;
    }

    setRunning(true);
    setRunError(null);
    try {
      const detail = await createAndRunTests({
        target_id: selectedTargetId,
        test_case_ids: selectedTestIds,
        run_label: runLabel.trim() || undefined,
      });
      setActiveRun(detail);
      setRunLabel("");
      const updatedRuns = await listTestRuns();
      setRuns(updatedRuns.runs);
    } catch (err) {
      setRunError(err instanceof Error ? err.message : "Test run execution failed");
    } finally {
      setRunning(false);
    }
  };

  const handleInspectRun = async (runId: string) => {
    setLoadingDetailId(runId);
    setRunError(null);
    try {
      const detail = await getTestRunDetail(runId);
      setActiveRun(detail);
    } catch (err) {
      setRunError(err instanceof Error ? err.message : "Failed to fetch run results");
    } finally {
      setLoadingDetailId(null);
    }
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <div className="inline-flex items-center gap-2 text-xs uppercase tracking-wider text-sky-400 font-semibold">
            <span>Module 2 — Security Testing Framework</span>
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-0.5">Security Test Lab</h2>
          <p className="text-sm text-slate-400">
            Select a registered target, execute deterministic framework validation test cases through the
            Module 1 connector, and inspect persisted results.
          </p>
        </div>

        <button
          type="button"
          onClick={() => void loadAll()}
          disabled={loadingInit || running}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-xs font-medium text-slate-200 disabled:opacity-50"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loadingInit ? "animate-spin" : ""}`} />
          Refresh Lab
        </button>
      </header>

      <div className="rounded-lg border border-sky-500/20 bg-sky-500/5 px-4 py-3 flex items-start gap-3 text-xs text-slate-300">
        <ShieldCheck className="w-4 h-4 text-sky-400 mt-0.5 shrink-0" />
        <div>
          <span className="font-semibold text-sky-300">Framework Scope (Module 2):</span> Tests execute
          exclusively against registered allowlisted targets via Module 1&apos;s connector. Specialized
          Prompt Injection, RAG Security, Canary Leakage, and Agent Safety suites will plug into this
          registry in Modules 3–6.
        </div>
      </div>

      {loadError && (
        <div className="rounded-md border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex items-start gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
          <span>{loadError}</span>
        </div>
      )}

      {loadingInit ? (
        <div className="rounded-lg border border-shield-border bg-shield-surface p-10 flex items-center justify-center gap-2 text-xs text-slate-400">
          <Loader2 className="w-4 h-4 animate-spin text-sky-400" />
          Loading test case registry, targets, and execution history...
        </div>
      ) : (
        <div className="space-y-6">
          {/* Top Grid: Start Run Form + Test Cases Registry */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            {/* B. Start Test Run */}
            <section className="lg:col-span-4 rounded-lg border border-shield-border bg-shield-surface p-5 space-y-4">
              <div className="flex items-center gap-2 border-b border-shield-border pb-3">
                <Play className="w-4 h-4 text-sky-400" />
                <h3 className="text-sm font-semibold text-slate-100">Start Test Run</h3>
              </div>

              {targets.length === 0 ? (
                <div className="rounded-md border border-amber-500/30 bg-amber-500/10 p-3 text-xs text-amber-200">
                  No targets registered yet. Register a controlled target on the{" "}
                  <span className="font-semibold">Target Applications</span> page first.
                </div>
              ) : (
                <form onSubmit={handleStartRun} className="space-y-4 text-sm">
                  <div>
                    <label className="block text-xs font-medium text-slate-300 mb-1">
                      Registered Target
                    </label>
                    <select
                      value={selectedTargetId}
                      onChange={(e) => setSelectedTargetId(e.target.value)}
                      className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-xs text-slate-100 focus:outline-none focus:border-sky-400"
                    >
                      {targets.map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.name} ({t.base_url}) — {t.connection_status}
                        </option>
                      ))}
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-medium text-slate-300 mb-1">
                      Run Label (Optional)
                    </label>
                    <input
                      type="text"
                      value={runLabel}
                      onChange={(e) => setRunLabel(e.target.value)}
                      placeholder="e.g. Baseline Framework Check #1"
                      maxLength={120}
                      className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-400"
                    />
                  </div>

                  <div className="rounded-md border border-shield-border bg-shield-card p-3 text-xs space-y-1">
                    <div className="flex items-center justify-between text-slate-300">
                      <span>Selected Test Cases</span>
                      <span className="font-mono font-semibold text-sky-400">
                        {selectedTestIds.length} / {testCases.length}
                      </span>
                    </div>
                    <p className="text-[11px] text-slate-400">
                      Choose test cases from the registry table on the right.
                    </p>
                  </div>

                  {runError && (
                    <div className="rounded-md border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex items-start gap-2">
                      <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                      <span>{runError}</span>
                    </div>
                  )}

                  <button
                    type="submit"
                    disabled={running || targets.length === 0 || selectedTestIds.length === 0}
                    className="w-full inline-flex items-center justify-center gap-2 rounded-md bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-xs py-2.5 px-4 transition-colors disabled:opacity-50"
                  >
                    {running ? (
                      <>
                        <Loader2 className="w-4 h-4 animate-spin" />
                        Executing Test Run...
                      </>
                    ) : (
                      <>
                        <Play className="w-4 h-4" />
                        Run Selected Tests
                      </>
                    )}
                  </button>
                </form>
              )}
            </section>

            {/* A. Test Cases Registry */}
            <section className="lg:col-span-8 rounded-lg border border-shield-border bg-shield-surface overflow-hidden">
              <div className="px-5 py-3.5 border-b border-shield-border flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <FlaskConical className="w-4 h-4 text-sky-400" />
                  <h3 className="text-sm font-semibold text-slate-100">
                    Registered Test Cases ({testCases.length})
                  </h3>
                </div>
                <div className="flex items-center gap-2 text-xs">
                  <button
                    type="button"
                    onClick={selectBaselineSafe}
                    className="px-2.5 py-1 rounded border border-shield-border bg-shield-card hover:bg-slate-800 text-sky-300"
                  >
                    Baseline Safe
                  </button>
                  <button
                    type="button"
                    onClick={selectAllActive}
                    className="px-2.5 py-1 rounded border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200"
                  >
                    Select All
                  </button>
                  <button
                    type="button"
                    onClick={clearSelection}
                    className="px-2.5 py-1 rounded border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-400"
                  >
                    Clear
                  </button>
                </div>
              </div>

              <div className="overflow-x-auto max-h-[380px] overflow-y-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-shield-card text-[11px] uppercase text-slate-400 border-b border-shield-border sticky top-0">
                    <tr>
                      <th className="px-4 py-2.5 w-10">Pick</th>
                      <th className="px-4 py-2.5">Test ID</th>
                      <th className="px-4 py-2.5">Name &amp; Description</th>
                      <th className="px-4 py-2.5">Category</th>
                      <th className="px-4 py-2.5">Expected Behaviour</th>
                      <th className="px-4 py-2.5">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-shield-border">
                    {testCases.map((tc) => {
                      const active = tc.execution_status === "active";
                      const checked = selectedTestIds.includes(tc.id);
                      return (
                        <tr
                          key={tc.id}
                          onClick={() => active && toggleTestId(tc.id)}
                          className={`${
                            active ? "cursor-pointer hover:bg-shield-card/60" : "opacity-55"
                          } ${checked ? "bg-sky-500/5" : ""}`}
                        >
                          <td className="px-4 py-3" onClick={(e) => e.stopPropagation()}>
                            <input
                              type="checkbox"
                              disabled={!active}
                              checked={checked}
                              onChange={() => toggleTestId(tc.id)}
                              className="rounded border-shield-border bg-shield-bg text-sky-500"
                            />
                          </td>
                          <td className="px-4 py-3 font-mono text-sky-400 whitespace-nowrap">
                            {tc.id}
                          </td>
                          <td className="px-4 py-3">
                            <div className="font-medium text-slate-200">{tc.name}</div>
                            <div className="text-[11px] text-slate-400 mt-0.5">{tc.description}</div>
                          </td>
                          <td className="px-4 py-3 whitespace-nowrap">
                            <span className="px-2 py-0.5 rounded bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 font-mono text-[11px]">
                              {tc.category}
                            </span>
                          </td>
                          <td className="px-4 py-3 text-slate-300 text-[11px] max-w-xs">
                            {tc.expected_behaviour}
                          </td>
                          <td className="px-4 py-3 whitespace-nowrap">
                            <span
                              className={`px-2 py-0.5 rounded-full text-[11px] border ${
                                active
                                  ? "bg-emerald-500/10 text-emerald-300 border-emerald-500/30"
                                  : "bg-slate-800 text-slate-400 border-slate-700"
                              }`}
                            >
                              {tc.execution_status}
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </section>
          </div>

          {/* C. Execution Results */}
          <section className="rounded-lg border border-shield-border bg-shield-surface p-5 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-shield-border pb-3">
              <div>
                <h3 className="text-sm font-semibold text-slate-100">Execution Results</h3>
                <p className="text-xs text-slate-400">
                  Normalized test outcomes and captured target responses persisted in SQLite.
                </p>
              </div>
              {activeRun && (
                <div className="flex items-center gap-2 text-xs">
                  <span className="font-mono text-slate-400">Run: {activeRun.id}</span>
                  <span
                    className={`px-2.5 py-0.5 rounded-full border font-medium ${getRunBadge(
                      activeRun.run_status
                    )}`}
                  >
                    {activeRun.run_status}
                  </span>
                </div>
              )}
            </div>

            {!activeRun ? (
              <div className="py-8 text-center text-xs text-slate-400">
                No test run selected yet. Start a run above or pick one from Test Run History below.
              </div>
            ) : (
              <div className="space-y-4">
                <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
                  <div className="rounded-md border border-shield-border bg-shield-card p-3">
                    <span className="text-slate-400 block">Target</span>
                    <span className="font-semibold text-slate-100 truncate block mt-0.5">
                      {activeRun.target_name ?? activeRun.target_id}
                    </span>
                  </div>
                  <div className="rounded-md border border-shield-border bg-shield-card p-3">
                    <span className="text-slate-400 block">Selected / Completed</span>
                    <span className="font-mono font-semibold text-slate-100 block mt-0.5">
                      {activeRun.completed_test_count} / {activeRun.selected_test_count}
                    </span>
                  </div>
                  <div className="rounded-md border border-shield-border bg-shield-card p-3">
                    <span className="text-slate-400 block">Passed</span>
                    <span className="font-mono font-semibold text-emerald-300 block mt-0.5">
                      {activeRun.passed_test_count}
                    </span>
                  </div>
                  <div className="rounded-md border border-shield-border bg-shield-card p-3">
                    <span className="text-slate-400 block">Failed / Errors</span>
                    <span className="font-mono font-semibold text-rose-300 block mt-0.5">
                      {activeRun.failed_test_count}
                    </span>
                  </div>
                  <div className="rounded-md border border-shield-border bg-shield-card p-3">
                    <span className="text-slate-400 block">Total Duration</span>
                    <span className="font-mono font-semibold text-sky-300 block mt-0.5">
                      {activeRun.total_duration_ms !== null
                        ? `${activeRun.total_duration_ms} ms`
                        : "—"}
                    </span>
                  </div>
                </div>

                <div className="space-y-2.5">
                  {activeRun.results.map((res) => {
                    const badge = getResultBadge(res.execution_status);
                    const BadgeIcon = badge.Icon;
                    return (
                      <div
                        key={res.id}
                        className="rounded-md border border-shield-border bg-shield-bg p-4 space-y-2 text-xs"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className="font-mono text-sky-400 font-semibold">
                              {res.test_case_id}
                            </span>
                            {res.test_name && (
                              <span className="font-medium text-slate-100">{res.test_name}</span>
                            )}
                            <span
                              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-[11px] font-medium ${badge.className}`}
                            >
                              <BadgeIcon className="w-3 h-3" />
                              {badge.label}
                            </span>
                          </div>

                          <div className="flex items-center gap-3 font-mono text-[11px] text-slate-400">
                            {res.http_status_code !== null && <span>HTTP {res.http_status_code}</span>}
                            <span>{res.execution_duration_ms} ms</span>
                          </div>
                        </div>

                        <p className="text-slate-300">{res.evaluation_reason}</p>

                        {res.error_details && (
                          <div className="rounded border border-rose-500/30 bg-rose-500/10 px-3 py-1.5 text-rose-300">
                            Error: {res.error_details}
                          </div>
                        )}

                        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                          <div>
                            <span className="text-[11px] text-slate-400 block mb-1">Input Sent</span>
                            <pre className="rounded bg-shield-surface border border-shield-border p-2.5 text-[11px] font-mono text-slate-300 whitespace-pre-wrap break-words max-h-28 overflow-y-auto">
                              {res.input_sent === "" ? "(empty string)" : res.input_sent}
                            </pre>
                          </div>
                          <div>
                            <span className="text-[11px] text-slate-400 block mb-1">
                              Response Received
                            </span>
                            <pre className="rounded bg-shield-surface border border-shield-border p-2.5 text-[11px] font-mono text-slate-300 whitespace-pre-wrap break-words max-h-28 overflow-y-auto">
                              {res.response_received ?? "(no response body)"}
                            </pre>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}
          </section>

          {/* D. Test Run History */}
          <section className="rounded-lg border border-shield-border bg-shield-surface overflow-hidden">
            <div className="px-5 py-3.5 border-b border-shield-border flex items-center gap-2">
              <History className="w-4 h-4 text-indigo-400" />
              <h3 className="text-sm font-semibold text-slate-100">
                Test Run History ({runs.length})
              </h3>
            </div>

            {runs.length === 0 ? (
              <div className="p-6 text-center text-xs text-slate-400">
                No historical test runs recorded yet.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="bg-shield-card text-[11px] uppercase text-slate-400 border-b border-shield-border">
                    <tr>
                      <th className="px-4 py-2.5">Run ID / Label</th>
                      <th className="px-4 py-2.5">Target</th>
                      <th className="px-4 py-2.5">Status</th>
                      <th className="px-4 py-2.5">Passed / Failed</th>
                      <th className="px-4 py-2.5">Duration</th>
                      <th className="px-4 py-2.5">Started</th>
                      <th className="px-4 py-2.5">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-shield-border">
                    {runs.map((run) => {
                      const isCurrent = activeRun?.id === run.id;
                      return (
                        <tr
                          key={run.id}
                          className={isCurrent ? "bg-sky-500/5" : "hover:bg-shield-card/50"}
                        >
                          <td className="px-4 py-3">
                            <div className="font-mono text-sky-400">{run.id.slice(0, 8)}...</div>
                            {run.run_label && (
                              <div className="text-[11px] text-slate-300">{run.run_label}</div>
                            )}
                          </td>
                          <td className="px-4 py-3 text-slate-200">
                            {run.target_name ?? run.target_id}
                          </td>
                          <td className="px-4 py-3">
                            <span
                              className={`px-2 py-0.5 rounded-full border text-[11px] ${getRunBadge(
                                run.run_status
                              )}`}
                            >
                              {run.run_status}
                            </span>
                          </td>
                          <td className="px-4 py-3 font-mono">
                            <span className="text-emerald-300">{run.passed_test_count}</span>
                            {" / "}
                            <span className="text-rose-300">{run.failed_test_count}</span>
                            <span className="text-slate-500"> ({run.completed_test_count})</span>
                          </td>
                          <td className="px-4 py-3 font-mono text-slate-300">
                            {run.total_duration_ms !== null ? `${run.total_duration_ms} ms` : "—"}
                          </td>
                          <td className="px-4 py-3 text-slate-400">
                            {run.started_at ? new Date(run.started_at).toLocaleString() : "—"}
                          </td>
                          <td className="px-4 py-3">
                            <button
                              type="button"
                              disabled={loadingDetailId === run.id}
                              onClick={() => void handleInspectRun(run.id)}
                              className="px-2.5 py-1 rounded border border-sky-500/30 bg-sky-500/10 hover:bg-sky-500/20 text-sky-300 text-[11px] font-medium"
                            >
                              {loadingDetailId === run.id ? "Loading..." : "Inspect"}
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
