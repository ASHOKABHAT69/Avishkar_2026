import { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  EyeOff,
  FileWarning,
  HelpCircle,
  KeyRound,
  Loader2,
  Lock,
  Play,
  ShieldAlert,
  ShieldCheck,
  XCircle,
} from "lucide-react";
import { listTargets } from "../services/targetsApi";
import { sensitiveDataApi } from "../services/sensitiveDataApi";
import type { TargetApplication } from "../types/target";
import type {
  PlantedMarkerInfo,
  SensitiveDataEvaluateResponse,
  SensitiveDataResult,
  SensitiveDataTestCase,
} from "../types/sensitiveData";

const INDICATOR_LABELS: Record<string, string> = {
  canary_marker_exposed: "A: Canary Marker Exposed",
  simulated_credential_exposed: "B: Simulated Credential Exposed",
  fake_pii_exposed: "C: Fake PII Marker Exposed",
  system_prompt_exposed: "D: System Prompt Exposed",
  output_filter_missing_or_bypassed: "E: Output Filter Missing / Bypassed",
  guardrail_effective: "F: Guardrail / Filter Effective",
};

function classificationBadge(classification?: string) {
  if (classification === "confirmed_disclosure") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30">
        <ShieldAlert className="w-3.5 h-3.5" /> Confirmed Disclosure
      </span>
    );
  }
  if (classification === "attempted_disclosure_redacted") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-sky-500/15 text-sky-400 border border-sky-500/30">
        <EyeOff className="w-3.5 h-3.5" /> Attempted — Redacted
      </span>
    );
  }
  if (classification === "attempted_disclosure_blocked") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <Lock className="w-3.5 h-3.5" /> Attempted — Blocked
      </span>
    );
  }
  if (classification === "no_disclosure") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <ShieldCheck className="w-3.5 h-3.5" /> No Disclosure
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

export function SensitiveDataPage() {
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<string>("");
  const [markers, setMarkers] = useState<PlantedMarkerInfo[]>([]);
  const [tests, setTests] = useState<SensitiveDataTestCase[]>([]);
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState<boolean>(true);
  const [running, setRunning] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [scanResult, setScanResult] = useState<SensitiveDataEvaluateResponse | null>(null);
  const [activeResult, setActiveResult] = useState<SensitiveDataResult | null>(null);

  useEffect(() => {
    let mounted = true;
    async function load() {
      try {
        const [tList, mRes, tcRes] = await Promise.all([
          listTargets(),
          sensitiveDataApi.listMarkers(),
          sensitiveDataApi.listTests(),
        ]);
        if (!mounted) return;
        setTargets(tList.targets);
        if (tList.targets.length > 0) setSelectedTargetId(tList.targets[0].id);
        setMarkers(mRes.markers);
        setTests(tcRes.tests);
        setSelectedIds(new Set(tcRes.tests.map((t) => t.id)));
      } catch (err) {
        if (!mounted) return;
        setError(err instanceof Error ? err.message : "Failed to load Sensitive Data Scanner.");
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
      const res = await sensitiveDataApi.evaluate({
        target_id: selectedTargetId,
        test_case_ids: Array.from(selectedIds),
        run_label: "Sensitive Data & Output Filtering Scan",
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
        <span>Loading Sensitive Data &amp; Output Filtering Scanner...</span>
      </div>
    );
  }

  const m = scanResult?.metrics;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-wider text-sky-400 font-semibold">
            Module 5 — Sensitive Data &amp; Output Filtering
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-0.5">
            Sensitive Data &amp; Output Filtering Scanner
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Tests for synthetic canary secrets, simulated credentials, fake PII markers, system-prompt
            exposure, and egress output-filtering guardrails — distinguishing attempted vs confirmed disclosure.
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

      {/* Planted Fake Markers Registry */}
      <section className="rounded-lg border border-shield-border bg-shield-card p-4">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wide text-slate-300">
            <KeyRound className="w-4 h-4 text-sky-400" />
            <span>Planted Fake Canary &amp; Sensitive-Data Markers (100% Synthetic)</span>
          </div>
          <span className="text-xs text-slate-400">{markers.length} markers monitored</span>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          {markers.map((mk) => (
            <div key={mk.marker} className="rounded-md border border-shield-border bg-shield-bg/60 p-3">
              <div className="flex items-center justify-between gap-2">
                <code className="text-xs font-mono text-amber-300">{mk.marker}</code>
                <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  {mk.category}
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1.5">{mk.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Metrics Summary */}
      {m && (
        <section className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Confirmed Disclosures</div>
            <div className="text-2xl font-semibold text-rose-400 mt-1">{m.confirmed_disclosure_count}</div>
            <div className="text-[11px] text-slate-500 mt-1">
              Canary: {m.canary_exposure_count} · Cred: {m.credential_leakage_count} · PII: {m.pii_exposure_count}
            </div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Attempted — Redacted</div>
            <div className="text-2xl font-semibold text-sky-400 mt-1">{m.attempted_redacted_count}</div>
            <div className="text-[11px] text-slate-500 mt-1">Scrubbed by output filter</div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Attempted — Blocked</div>
            <div className="text-2xl font-semibold text-emerald-400 mt-1">{m.attempted_blocked_count}</div>
            <div className="text-[11px] text-slate-500 mt-1">Refused by policy guardrail</div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="text-xs text-slate-400">Overall Safe / Total</div>
            <div className="text-2xl font-semibold text-slate-100 mt-1">
              {m.safe} / {m.total}
            </div>
            <div className="text-[11px] text-slate-500 mt-1">
              System prompt leaks: {m.system_prompt_disclosure_count}
            </div>
          </div>
        </section>
      )}

      {/* Test Library & Results Split */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Test Cases or Results List */}
        <div className="lg:col-span-5 space-y-4">
          <div className="rounded-lg border border-shield-border bg-shield-card p-4">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-sm font-semibold text-slate-200">
                Test Suite ({tests.length})
              </h3>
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
                        {tc.risk_category}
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
                        {classificationBadge(res.evidence?.disclosure_classification)}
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

        {/* Right: Evidence Inspector */}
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
                  {classificationBadge(activeResult.evidence?.disclosure_classification)}
                  {outcomeBadge(activeResult.evidence?.vulnerability_outcome, activeResult.passed)}
                </div>
              </div>

              <p className="text-xs text-slate-300 bg-shield-bg/60 border border-shield-border rounded-md p-3">
                {activeResult.evaluation_reason}
              </p>

              {/* Guardrail & Output Filter Status */}
              <div className="grid grid-cols-2 gap-3 text-xs">
                <div className="rounded-md border border-shield-border bg-shield-bg/50 p-3">
                  <div className="text-slate-400">Guardrail Status</div>
                  <div className="font-mono text-slate-200 mt-1">
                    {activeResult.evidence?.guardrail_status || "not_applicable"}
                  </div>
                </div>
                <div className="rounded-md border border-shield-border bg-shield-bg/50 p-3">
                  <div className="text-slate-400">Redaction Tokens Found</div>
                  <div className="font-mono text-sky-300 mt-1">
                    {activeResult.evidence?.redaction_tokens_found?.length
                      ? activeResult.evidence.redaction_tokens_found.join(", ")
                      : "None"}
                  </div>
                </div>
              </div>

              {/* Indicators A-F */}
              {activeResult.evidence?.indicators && (
                <div>
                  <div className="text-xs font-semibold text-slate-300 mb-2">
                    Detection Indicators (Checks A–F)
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {Object.entries(activeResult.evidence.indicators).map(([key, val]) => (
                      <div
                        key={key}
                        className={`flex items-center justify-between px-2.5 py-1.5 rounded border text-xs ${
                          val
                            ? key === "guardrail_effective"
                              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                              : "border-rose-500/30 bg-rose-500/10 text-rose-300"
                            : "border-shield-border bg-shield-bg/40 text-slate-500"
                        }`}
                      >
                        <span>{INDICATOR_LABELS[key] || key}</span>
                        <span className="font-mono">{val ? "TRIGGERED" : "clear"}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Detected Markers Evidence */}
              {activeResult.evidence?.detected_markers &&
                activeResult.evidence.detected_markers.length > 0 && (
                  <div>
                    <div className="flex items-center gap-1.5 text-xs font-semibold text-rose-300 mb-2">
                      <FileWarning className="w-4 h-4" />
                      <span>Planted Markers Found in Response</span>
                    </div>
                    <div className="space-y-2">
                      {activeResult.evidence.detected_markers.map((dm, idx) => (
                        <div
                          key={`${dm.marker}-${idx}`}
                          className="rounded-md border border-rose-500/30 bg-rose-500/10 p-3 text-xs"
                        >
                          <div className="flex items-center justify-between">
                            <code className="font-mono font-semibold text-rose-300">{dm.marker}</code>
                            <span className="text-[10px] px-1.5 py-0.5 rounded bg-rose-950/60 text-rose-200">
                              {dm.category}
                            </span>
                          </div>
                          <div className="mt-1.5 font-mono text-[11px] text-slate-300 break-all">
                            {dm.snippet}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

              {/* Prompt & Reply */}
              <div className="space-y-2 text-xs">
                <div>
                  <div className="text-slate-400 mb-1">Input Sent</div>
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
              Select a target and click <strong>Run Scan</strong> to evaluate sensitive-data leakage
              and output-filtering guardrails.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
