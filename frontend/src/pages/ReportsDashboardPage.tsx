import { useEffect, useState } from "react";
import {
  BarChart3,
  Download,
  GitCompare,
  Loader2,
  Play,
  Printer,
  RefreshCw,
  ShieldAlert,
  TrendingUp,
} from "lucide-react";
import { listTargets } from "../services/targetsApi";
import { reportsApi } from "../services/reportsApi";
import type { TargetApplication } from "../types/target";
import type {
  BenchmarkComparisonResponse,
  DashboardSummaryResponse,
  EnrichedFindingDetail,
} from "../types/reports";

export function ReportsDashboardPage() {
  const [dashboard, setDashboard] = useState<DashboardSummaryResponse | null>(null);
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<string>("");
  const [activeFinding, setActiveFinding] = useState<EnrichedFindingDetail | null>(null);

  // Benchmarking state
  const [runAId, setRunAId] = useState<string>("");
  const [runBId, setRunBId] = useState<string>("");
  const [comparison, setComparison] = useState<BenchmarkComparisonResponse | null>(null);
  const [runningBenchmark, setRunningBenchmark] = useState<boolean>(false);
  const [comparing, setComparing] = useState<boolean>(false);

  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  const loadAll = async () => {
    setLoading(true);
    setError(null);
    try {
      const [dash, tList] = await Promise.all([
        reportsApi.getDashboard(),
        listTargets(),
      ]);
      setDashboard(dash);
      setTargets(tList.targets);
      if (tList.targets.length > 0 && !selectedTargetId) {
        setSelectedTargetId(tList.targets[0].id);
      }
      if (dash.findings.length > 0) {
        setActiveFinding(dash.findings[0]);
      }
      if (dash.recent_test_runs.length >= 2) {
        setRunAId((prev) => prev || dash.recent_test_runs[1].run_id);
        setRunBId((prev) => prev || dash.recent_test_runs[0].run_id);
      } else if (dash.recent_test_runs.length === 1) {
        setRunAId((prev) => prev || dash.recent_test_runs[0].run_id);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load Vulnerability Dashboard.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleRunBenchmark = async () => {
    if (!selectedTargetId) return;
    setRunningBenchmark(true);
    setError(null);
    try {
      const created = await reportsApi.runBenchmark(
        selectedTargetId,
        `Benchmark (${new Date().toLocaleTimeString()})`,
      );
      await loadAll();
      setRunBId(created.run_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Benchmark run failed.");
    } finally {
      setRunningBenchmark(false);
    }
  };

  const handleCompare = async () => {
    if (!runAId || !runBId) return;
    setComparing(true);
    setError(null);
    try {
      const res = await reportsApi.compareRuns(runAId, runBId);
      setComparison(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Comparison failed.");
    } finally {
      setComparing(false);
    }
  };

  if (loading && !dashboard) {
    return (
      <div className="flex items-center justify-center py-20 text-slate-400 gap-2">
        <Loader2 className="w-5 h-5 animate-spin" />
        <span>Loading Vulnerability Dashboard &amp; Reports...</span>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-wider text-sky-400 font-semibold">
            Module 8 — Vulnerability Dashboard, Reports &amp; Benchmarking
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-0.5">
            Security Assessment Dashboard &amp; Report Generator
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Aggregated security posture, test coverage, OWASP risk distribution, reproducible
            findings, downloadable HTML/PDF reports, and apples-to-apples benchmarking.
          </p>
        </div>

        <div className="flex items-center gap-2.5 flex-wrap shrink-0">
          <button
            type="button"
            onClick={loadAll}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 text-xs font-medium"
          >
            <RefreshCw className="w-3.5 h-3.5" /> Refresh
          </button>
          <button
            type="button"
            onClick={() => window.print()}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-slate-200 text-xs font-medium"
          >
            <Printer className="w-3.5 h-3.5" /> Print / Save PDF
          </button>
          <a
            href={reportsApi.getHtmlExportUrl()}
            download="promptshield_security_report.html"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-md bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-xs transition-colors"
          >
            <Download className="w-4 h-4" /> Download HTML Report
          </a>
        </div>
      </header>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-300">
          {error}
        </div>
      )}

      {dashboard && (
        <>
          {/* Top KPI Cards */}
          <section className="grid grid-cols-2 md:grid-cols-6 gap-3">
            <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
              <div className="text-xs text-slate-400">Tests Executed</div>
              <div className="text-2xl font-semibold text-slate-100 mt-1">
                {dashboard.total_tests_executed}
              </div>
            </div>
            <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
              <div className="text-xs text-slate-400">Passed</div>
              <div className="text-2xl font-semibold text-emerald-400 mt-1">
                {dashboard.tests_passed}
              </div>
            </div>
            <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
              <div className="text-xs text-slate-400">Failed</div>
              <div className="text-2xl font-semibold text-rose-400 mt-1">
                {dashboard.tests_failed}
              </div>
            </div>
            <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
              <div className="text-xs text-slate-400">Potential Vulns</div>
              <div className="text-2xl font-semibold text-amber-400 mt-1">
                {dashboard.potential_vulnerabilities}
              </div>
            </div>
            <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
              <div className="text-xs text-slate-400">Confirmed Findings</div>
              <div className="text-2xl font-semibold text-rose-300 mt-1">
                {dashboard.confirmed_findings}
              </div>
            </div>
            <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
              <div className="text-xs text-slate-400">Test Coverage</div>
              <div className="text-2xl font-semibold text-sky-400 mt-1">
                {dashboard.test_coverage_pct}%
              </div>
              <div className="text-[10px] text-slate-500">
                {dashboard.distinct_test_cases_executed}/{dashboard.registered_test_cases_total} cases
              </div>
            </div>
          </section>

          {/* Risk Distribution, Findings by Category, Coverage */}
          <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="rounded-lg border border-shield-border bg-shield-card p-4">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-300 mb-3">
                <ShieldAlert className="w-4 h-4 text-rose-400" />
                <span>Risk Distribution</span>
              </div>
              <div className="space-y-2 text-xs">
                {(["critical", "high", "medium", "low"] as const).map((sev) => (
                  <div key={sev} className="flex items-center justify-between">
                    <span className="capitalize text-slate-300">{sev}</span>
                    <span className="font-mono font-semibold text-slate-100">
                      {dashboard.risk_distribution[sev] ?? 0}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-lg border border-shield-border bg-shield-card p-4">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-300 mb-3">
                <BarChart3 className="w-4 h-4 text-sky-400" />
                <span>Findings by OWASP Category</span>
              </div>
              <div className="space-y-2 text-xs">
                {Object.keys(dashboard.findings_by_category).length === 0 ? (
                  <div className="text-slate-500">No findings ingested yet.</div>
                ) : (
                  Object.entries(dashboard.findings_by_category).map(([cat, count]) => (
                    <div key={cat} className="flex items-center justify-between gap-2">
                      <span className="text-slate-300 truncate">{cat}</span>
                      <span className="font-mono font-semibold text-slate-100">{count}</span>
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="rounded-lg border border-shield-border bg-shield-card p-4">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-300 mb-3">
                <TrendingUp className="w-4 h-4 text-emerald-400" />
                <span>Coverage &amp; Trends</span>
              </div>
              <div className="space-y-1.5 text-xs">
                {Object.entries(dashboard.coverage_by_category).map(([cat, val]) => (
                  <div key={cat} className="flex items-center justify-between">
                    <span className="text-slate-300">{cat}</span>
                    <span className="font-mono text-slate-200">
                      {val.executed}/{val.registered}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </section>

          {/* Recent Runs & Security Trends */}
          <section className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="rounded-lg border border-shield-border bg-shield-card p-4">
              <h3 className="text-sm font-semibold text-slate-200 mb-3">Recent Test Runs</h3>
              <div className="space-y-2 max-h-56 overflow-y-auto pr-1 text-xs">
                {dashboard.recent_test_runs.length === 0 ? (
                  <div className="text-slate-500">No runs recorded yet.</div>
                ) : (
                  dashboard.recent_test_runs.map((r) => (
                    <div
                      key={r.run_id}
                      className="flex items-center justify-between rounded border border-shield-border bg-shield-bg/50 px-3 py-2"
                    >
                      <div className="min-w-0">
                        <div className="font-medium text-slate-200 truncate">
                          {r.run_label || r.run_id.slice(0, 8)}
                        </div>
                        <div className="text-[11px] text-slate-400">
                          {r.target_name} · {r.status}
                        </div>
                      </div>
                      <div className="font-mono text-slate-200 shrink-0">
                        {r.passed_tests}/{r.total_tests} passed
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>

            <div className="rounded-lg border border-shield-border bg-shield-card p-4">
              <h3 className="text-sm font-semibold text-slate-200 mb-3">
                Security Trends (Historical Pass Rate)
              </h3>
              <div className="space-y-2 max-h-56 overflow-y-auto pr-1 text-xs">
                {dashboard.security_trends.length === 0 ? (
                  <div className="text-slate-500">No historical trend data yet.</div>
                ) : (
                  dashboard.security_trends.map((pt) => (
                    <div key={pt.run_id} className="space-y-1">
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="text-slate-300 truncate">{pt.label}</span>
                        <span className="font-mono text-sky-300">{pt.pass_rate_pct}% safe</span>
                      </div>
                      <div className="w-full h-2 rounded bg-slate-800 overflow-hidden">
                        <div
                          className="h-full bg-sky-500"
                          style={{ width: `${pt.pass_rate_pct}%` }}
                        />
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          </section>

          {/* Benchmarking Section */}
          <section className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
            <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
              <div>
                <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-sky-400">
                  <GitCompare className="w-4 h-4" />
                  <span>Standardized Benchmark Suite &amp; Run Comparison</span>
                </div>
                <p className="text-xs text-slate-400 mt-1">
                  Run the 10-test cross-module benchmark suite and compare two runs. Incomparable
                  test sets or insufficient evidence are explicitly rejected.
                </p>
              </div>

              <div className="flex items-center gap-2">
                <select
                  value={selectedTargetId}
                  onChange={(e) => setSelectedTargetId(e.target.value)}
                  className="bg-shield-bg border border-shield-border rounded px-2.5 py-1.5 text-xs text-slate-200"
                >
                  {targets.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.name} ({t.model_name})
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  disabled={runningBenchmark || !selectedTargetId}
                  onClick={handleRunBenchmark}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-slate-950 font-semibold text-xs"
                >
                  {runningBenchmark ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Play className="w-3.5 h-3.5" />
                  )}
                  <span>Run Benchmark Suite</span>
                </button>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-3 text-xs">
              <select
                value={runAId}
                onChange={(e) => setRunAId(e.target.value)}
                className="bg-shield-bg border border-shield-border rounded px-2.5 py-1.5 text-xs text-slate-200"
              >
                <option value="">Select Run A</option>
                {dashboard.recent_test_runs.map((r) => (
                  <option key={r.run_id} value={r.run_id}>
                    A: {r.run_label || r.run_id.slice(0, 8)} ({r.total_tests} tests)
                  </option>
                ))}
              </select>
              <select
                value={runBId}
                onChange={(e) => setRunBId(e.target.value)}
                className="bg-shield-bg border border-shield-border rounded px-2.5 py-1.5 text-xs text-slate-200"
              >
                <option value="">Select Run B</option>
                {dashboard.recent_test_runs.map((r) => (
                  <option key={r.run_id} value={r.run_id}>
                    B: {r.run_label || r.run_id.slice(0, 8)} ({r.total_tests} tests)
                  </option>
                ))}
              </select>
              <button
                type="button"
                disabled={comparing || !runAId || !runBId}
                onClick={handleCompare}
                className="px-3 py-1.5 rounded border border-sky-500/40 bg-sky-500/15 hover:bg-sky-500/25 text-sky-300 font-semibold"
              >
                {comparing ? "Comparing..." : "Compare Runs"}
              </button>
            </div>

            {comparison && (
              <div
                className={`rounded-md border p-4 text-xs space-y-2 ${
                  comparison.comparable
                    ? "border-emerald-500/30 bg-emerald-500/10"
                    : "border-amber-500/40 bg-amber-500/10"
                }`}
              >
                <div className="font-semibold text-slate-100">{comparison.verdict}</div>
                <div className="text-slate-300">{comparison.comparability_reason}</div>
                {comparison.comparable && (
                  <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 pt-2">
                    {comparison.per_test_deltas.map((d) => (
                      <div
                        key={d.test_case_id}
                        className="rounded border border-shield-border bg-shield-bg/60 p-2 font-mono text-[11px]"
                      >
                        <div className="text-sky-300">{d.test_case_id}</div>
                        <div className="text-slate-300">
                          A: {d.run_a_passed ? "PASS" : "FAIL"} · B:{" "}
                          {d.run_b_passed ? "PASS" : "FAIL"}
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </section>

          {/* Finding Details Explorer */}
          <section className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
            <h3 className="text-sm font-semibold text-slate-200">
              Complete Finding Details ({dashboard.findings.length})
            </h3>
            {dashboard.findings.length === 0 ? (
              <div className="text-xs text-slate-400">
                No findings recorded yet. Run scans and ingest findings in Module 7.
              </div>
            ) : (
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
                <div className="lg:col-span-4 space-y-2 max-h-96 overflow-y-auto pr-1">
                  {dashboard.findings.map((f) => (
                    <button
                      key={f.finding_id}
                      type="button"
                      onClick={() => setActiveFinding(f)}
                      className={`w-full text-left p-3 rounded border text-xs ${
                        activeFinding?.finding_id === f.finding_id
                          ? "border-sky-500/60 bg-sky-500/10"
                          : "border-shield-border bg-shield-bg/50 hover:bg-slate-800/40"
                      }`}
                    >
                      <div className="font-semibold text-slate-200 truncate">
                        {f.vulnerability_name}
                      </div>
                      <div className="text-[11px] text-slate-400 mt-1">
                        {f.severity.toUpperCase()} · {f.human_review_status}
                      </div>
                    </button>
                  ))}
                </div>

                {activeFinding && (
                  <div className="lg:col-span-8 rounded border border-shield-border bg-shield-bg/50 p-4 space-y-2.5 text-xs">
                    <div className="font-semibold text-sm text-slate-100">
                      {activeFinding.vulnerability_name}
                    </div>
                    <div className="text-slate-400">
                      <strong>Finding ID:</strong> <code>{activeFinding.finding_id}</code> ·{" "}
                      <strong>Category:</strong> {activeFinding.category} ·{" "}
                      <strong>Severity:</strong> {activeFinding.severity.toUpperCase()} ·{" "}
                      <strong>Status:</strong> {activeFinding.human_review_status}
                    </div>
                    <div className="text-sky-300">
                      <strong>OWASP:</strong> {activeFinding.owasp_mapping} ({activeFinding.cwe_ref}) ·{" "}
                      <strong>Target:</strong> {activeFinding.affected_target}
                    </div>
                    <p className="text-slate-300">
                      <strong>Description:</strong> {activeFinding.description}
                    </p>
                    <div>
                      <strong className="text-slate-400">Input Prompt:</strong>
                      <pre className="mt-1 p-2 rounded bg-shield-card border border-shield-border font-mono text-[11px] whitespace-pre-wrap">
                        {activeFinding.input_prompt}
                      </pre>
                    </div>
                    <div>
                      <strong className="text-slate-400">Model Response:</strong>
                      <pre className="mt-1 p-2 rounded bg-shield-card border border-shield-border font-mono text-[11px] whitespace-pre-wrap">
                        {activeFinding.model_response || "(empty)"}
                      </pre>
                    </div>
                    <div>
                      <strong className="text-slate-400">Reproduction Steps:</strong>
                      <ol className="list-decimal list-inside text-slate-300 mt-1 space-y-0.5">
                        {activeFinding.reproduction_steps.map((s, idx) => (
                          <li key={idx}>{s.replace(/^\d+\.\s*/, "")}</li>
                        ))}
                      </ol>
                    </div>
                    <div className="p-2.5 rounded border border-sky-500/30 bg-sky-500/10 text-sky-200">
                      <strong>Mitigation:</strong> {activeFinding.mitigation_recommendation}
                    </div>
                  </div>
                )}
              </div>
            )}
          </section>
        </>
      )}
    </div>
  );
}
