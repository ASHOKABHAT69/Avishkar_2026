import { useEffect, useState } from "react";
import {
  AlertOctagon,
  AlertTriangle,
  CheckCircle2,
  ClipboardCheck,
  History,
  Loader2,
  RefreshCw,
  ShieldAlert,
  ShieldX,
  UserCheck,
} from "lucide-react";
import { findingsApi } from "../services/findingsApi";
import type {
  FindingsSummaryMetrics,
  ReviewDecisionType,
  SecurityFinding,
  SeverityLevel,
} from "../types/findings";

function severityBadge(sev: string) {
  const s = sev.toLowerCase();
  if (s === "critical") {
    return (
      <span className="px-2 py-0.5 rounded text-[11px] font-semibold uppercase bg-rose-500/20 text-rose-300 border border-rose-500/40">
        Critical
      </span>
    );
  }
  if (s === "high") {
    return (
      <span className="px-2 py-0.5 rounded text-[11px] font-semibold uppercase bg-orange-500/20 text-orange-300 border border-orange-500/40">
        High
      </span>
    );
  }
  if (s === "medium") {
    return (
      <span className="px-2 py-0.5 rounded text-[11px] font-semibold uppercase bg-amber-500/20 text-amber-300 border border-amber-500/40">
        Medium
      </span>
    );
  }
  return (
    <span className="px-2 py-0.5 rounded text-[11px] font-semibold uppercase bg-slate-500/20 text-slate-300 border border-slate-500/40">
      Low
    </span>
  );
}

function statusBadge(status: string) {
  if (status === "confirmed_finding") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-rose-500/15 text-rose-300 border border-rose-500/30">
        <ShieldAlert className="w-3.5 h-3.5" /> Confirmed Finding
      </span>
    );
  }
  if (status === "dismissed_false_positive") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-500/20 text-slate-300 border border-slate-500/30">
        <ShieldX className="w-3.5 h-3.5" /> Dismissed (False Positive)
      </span>
    );
  }
  if (status === "test_failure") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-500/15 text-indigo-300 border border-indigo-500/30">
        <AlertOctagon className="w-3.5 h-3.5" /> Test Failure
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-500/15 text-amber-300 border border-amber-500/30">
      <AlertTriangle className="w-3.5 h-3.5" /> Potential Vulnerability
    </span>
  );
}

export function FindingsReviewPage() {
  const [findings, setFindings] = useState<SecurityFinding[]>([]);
  const [metrics, setMetrics] = useState<FindingsSummaryMetrics | null>(null);
  const [activeFinding, setActiveFinding] = useState<SecurityFinding | null>(null);
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [severityFilter, setSeverityFilter] = useState<string>("");
  const [loading, setLoading] = useState<boolean>(true);
  const [syncing, setSyncing] = useState<boolean>(false);
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Human review form state
  const [reviewerName, setReviewerName] = useState<string>("Security Analyst");
  const [selectedSeverity, setSelectedSeverity] = useState<SeverityLevel>("high");
  const [comment, setComment] = useState<string>("");

  const loadFindings = async (keepSelectedId?: string) => {
    try {
      const res = await findingsApi.listFindings({
        review_status: statusFilter || undefined,
        severity: severityFilter || undefined,
      });
      setFindings(res.findings);
      setMetrics(res.metrics);
      if (keepSelectedId) {
        const updated = res.findings.find((f) => f.id === keepSelectedId) ?? res.findings[0] ?? null;
        setActiveFinding(updated);
        if (updated) setSelectedSeverity(updated.current_severity);
      } else {
        const first = res.findings[0] ?? null;
        setActiveFinding(first);
        if (first) setSelectedSeverity(first.current_severity);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load findings.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadFindings();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [statusFilter, severityFilter]);

  const handleSyncFromScans = async () => {
    setSyncing(true);
    setError(null);
    try {
      await findingsApi.ingestAll();
      await loadFindings(activeFinding?.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to ingest scan results.");
    } finally {
      setSyncing(false);
    }
  };

  const handleReviewAction = async (decision: ReviewDecisionType) => {
    if (!activeFinding || !reviewerName.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const updated = await findingsApi.submitReview(activeFinding.id, {
        decision,
        reviewer_name: reviewerName.trim(),
        new_severity: decision === "modify_severity" ? selectedSeverity : undefined,
        comment: comment.trim() || undefined,
      });
      setComment("");
      setActiveFinding(updated);
      setSelectedSeverity(updated.current_severity);
      await loadFindings(updated.id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to submit review decision.");
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20 text-slate-400 gap-2">
        <Loader2 className="w-5 h-5 animate-spin" />
        <span>Loading Risk Classification &amp; Human Review Queue...</span>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="text-xs uppercase tracking-wider text-sky-400 font-semibold">
            Module 7 — Risk Classification &amp; Human Review
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-0.5">
            Findings Management &amp; Human Triage
          </h2>
          <p className="text-sm text-slate-400 mt-1">
            Converts test results into OWASP GenAI risk findings while preserving original
            automated classifications and maintaining a full human-review audit trail.
          </p>
        </div>

        <button
          type="button"
          disabled={syncing}
          onClick={handleSyncFromScans}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-md bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-slate-950 font-semibold text-xs transition-colors shrink-0"
        >
          {syncing ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
          <span>{syncing ? "Classifying..." : "Sync Latest Scan Results"}</span>
        </button>
      </header>

      {error && (
        <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-xs text-rose-300">
          {error}
        </div>
      )}

      {/* Metrics */}
      {metrics && (
        <section className="grid grid-cols-2 md:grid-cols-5 gap-3">
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-xs text-slate-400">Total Findings</div>
            <div className="text-2xl font-semibold text-slate-100 mt-1">{metrics.total}</div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-xs text-slate-400">Potential Vulns</div>
            <div className="text-2xl font-semibold text-amber-400 mt-1">
              {metrics.potential_vulnerability_count}
            </div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-xs text-slate-400">Confirmed Findings</div>
            <div className="text-2xl font-semibold text-rose-400 mt-1">
              {metrics.confirmed_finding_count}
            </div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-xs text-slate-400">Dismissed FP</div>
            <div className="text-2xl font-semibold text-slate-300 mt-1">
              {metrics.dismissed_false_positive_count}
            </div>
          </div>
          <div className="rounded-lg border border-shield-border bg-shield-card p-3.5">
            <div className="text-xs text-slate-400">Test Failures</div>
            <div className="text-2xl font-semibold text-indigo-400 mt-1">
              {metrics.test_failure_count}
            </div>
          </div>
        </section>
      )}

      {/* Filters */}
      <div className="flex flex-wrap items-center gap-3">
        <select
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
          className="bg-shield-card border border-shield-border rounded-md px-3 py-1.5 text-xs text-slate-200"
        >
          <option value="">All Statuses</option>
          <option value="potential_vulnerability">Potential Vulnerability</option>
          <option value="confirmed_finding">Confirmed Finding</option>
          <option value="dismissed_false_positive">Dismissed False Positive</option>
          <option value="test_failure">Test Failure</option>
        </select>

        <select
          value={severityFilter}
          onChange={(e) => setSeverityFilter(e.target.value)}
          className="bg-shield-card border border-shield-border rounded-md px-3 py-1.5 text-xs text-slate-200"
        >
          <option value="">All Severities</option>
          <option value="critical">Critical</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
      </div>

      {/* Findings List & Human Review Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-5 space-y-2 max-h-[680px] overflow-y-auto pr-1">
          {findings.length === 0 ? (
            <div className="rounded-lg border border-shield-border bg-shield-card p-6 text-center text-xs text-slate-400">
              No findings match the current filter. Run a security scan and click{" "}
              <strong>Sync Latest Scan Results</strong>.
            </div>
          ) : (
            findings.map((f) => {
              const selected = activeFinding?.id === f.id;
              return (
                <button
                  key={f.id}
                  type="button"
                  onClick={() => {
                    setActiveFinding(f);
                    setSelectedSeverity(f.current_severity);
                  }}
                  className={`w-full text-left p-3.5 rounded-lg border transition-colors ${
                    selected
                      ? "border-sky-500/60 bg-sky-500/10"
                      : "border-shield-border bg-shield-card hover:bg-slate-800/50"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    {severityBadge(f.current_severity)}
                    {statusBadge(f.review_status)}
                  </div>
                  <div className="text-xs font-semibold text-slate-100 mt-2">{f.title}</div>
                  <div className="text-[11px] text-slate-400 mt-1 flex items-center justify-between">
                    <span>{f.original_owasp_category}</span>
                    <span className="font-mono">{f.module_source}</span>
                  </div>
                </button>
              );
            })
          )}
        </div>

        <div className="lg:col-span-7">
          {activeFinding ? (
            <div className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-5">
              <div className="flex flex-wrap items-start justify-between gap-2 pb-3 border-b border-shield-border">
                <div>
                  <div className="text-xs font-mono text-sky-400">{activeFinding.test_case_id}</div>
                  <h3 className="text-base font-semibold text-slate-100 mt-0.5">
                    {activeFinding.title}
                  </h3>
                </div>
                <div className="flex items-center gap-2">
                  {severityBadge(activeFinding.current_severity)}
                  {statusBadge(activeFinding.review_status)}
                </div>
              </div>

              {/* Preserved Original Automated Classification */}
              <div className="rounded-md border border-slate-700 bg-shield-bg/60 p-3.5 space-y-2 text-xs">
                <div className="flex items-center gap-1.5 font-semibold text-slate-200">
                  <ClipboardCheck className="w-4 h-4 text-sky-400" />
                  <span>Original Automated Classification (Preserved)</span>
                </div>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px]">
                  <div>
                    <span className="text-slate-400">Original Severity: </span>
                    <span className="font-semibold uppercase text-slate-200">
                      {activeFinding.original_severity}
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400">Original Status: </span>
                    <span className="font-mono text-slate-200">{activeFinding.original_status}</span>
                  </div>
                  <div>
                    <span className="text-slate-400">Confidence: </span>
                    <span className="font-mono text-slate-200">{activeFinding.confidence}</span>
                  </div>
                  <div>
                    <span className="text-slate-400">Evidence: </span>
                    <span className="font-mono text-slate-200">{activeFinding.evidence_strength}</span>
                  </div>
                </div>
                <div className="text-[11px] text-sky-300">
                  {activeFinding.original_owasp_category} · {activeFinding.original_cwe_ref}
                </div>
                <p className="text-slate-300 leading-relaxed">
                  {activeFinding.classification_explanation}
                </p>
              </div>

              {/* Human Review Controls */}
              <div className="rounded-md border border-shield-border bg-shield-bg/40 p-4 space-y-3 text-xs">
                <div className="flex items-center gap-1.5 font-semibold text-slate-200">
                  <UserCheck className="w-4 h-4 text-emerald-400" />
                  <span>Human Review Decision</span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-[11px] text-slate-400 mb-1">Reviewer Name</label>
                    <input
                      type="text"
                      value={reviewerName}
                      onChange={(e) => setReviewerName(e.target.value)}
                      className="w-full bg-shield-card border border-shield-border rounded px-2.5 py-1.5 text-xs text-slate-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-slate-400 mb-1">
                      Severity Override
                    </label>
                    <div className="flex items-center gap-2">
                      <select
                        value={selectedSeverity}
                        onChange={(e) => setSelectedSeverity(e.target.value as SeverityLevel)}
                        className="flex-1 bg-shield-card border border-shield-border rounded px-2.5 py-1.5 text-xs text-slate-100"
                      >
                        <option value="critical">Critical</option>
                        <option value="high">High</option>
                        <option value="medium">Medium</option>
                        <option value="low">Low</option>
                      </select>
                      <button
                        type="button"
                        disabled={submitting}
                        onClick={() => handleReviewAction("modify_severity")}
                        className="px-2.5 py-1.5 rounded border border-sky-500/40 bg-sky-500/15 hover:bg-sky-500/25 text-sky-300 font-medium"
                      >
                        Apply
                      </button>
                    </div>
                  </div>
                </div>

                <div>
                  <label className="block text-[11px] text-slate-400 mb-1">Review Comment</label>
                  <textarea
                    rows={2}
                    value={comment}
                    onChange={(e) => setComment(e.target.value)}
                    placeholder="Document verification notes, scope context, or false-positive rationale..."
                    className="w-full bg-shield-card border border-shield-border rounded px-2.5 py-1.5 text-xs text-slate-100"
                  />
                </div>

                <div className="flex flex-wrap items-center gap-2 pt-1">
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={() => handleReviewAction("confirm")}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-rose-500/20 hover:bg-rose-500/30 border border-rose-500/40 text-rose-300 font-semibold"
                  >
                    <CheckCircle2 className="w-3.5 h-3.5" /> Confirm Finding
                  </button>
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={() => handleReviewAction("dismiss_false_positive")}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-slate-700/60 hover:bg-slate-700 border border-slate-600 text-slate-200 font-semibold"
                  >
                    <ShieldX className="w-3.5 h-3.5" /> Dismiss False Positive
                  </button>
                  <button
                    type="button"
                    disabled={submitting || !comment.trim()}
                    onClick={() => handleReviewAction("comment")}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded bg-shield-card hover:bg-slate-800 border border-shield-border text-slate-300"
                  >
                    Add Comment Only
                  </button>
                </div>
              </div>

              {/* Audit Trail */}
              <div>
                <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-300 mb-2">
                  <History className="w-4 h-4 text-sky-400" />
                  <span>Audit Trail ({activeFinding.audit_trail.length})</span>
                </div>
                <div className="space-y-2 max-h-48 overflow-y-auto pr-1">
                  {activeFinding.audit_trail.map((log) => (
                    <div
                      key={log.id}
                      className="rounded border border-shield-border bg-shield-bg/50 p-2.5 text-[11px]"
                    >
                      <div className="flex items-center justify-between text-slate-300">
                        <span className="font-semibold">
                          {log.actor} · <span className="font-mono text-sky-400">{log.action}</span>
                        </span>
                        <span className="text-slate-500">
                          {new Date(log.created_at).toLocaleString()}
                        </span>
                      </div>
                      {(log.previous_status !== log.new_status ||
                        log.previous_severity !== log.new_severity) && (
                        <div className="text-slate-400 mt-0.5 font-mono">
                          {log.previous_status || "—"} → {log.new_status || "—"} |{" "}
                          {log.previous_severity || "—"} → {log.new_severity || "—"}
                        </div>
                      )}
                      {log.comment && <div className="text-slate-300 mt-1">{log.comment}</div>}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div className="rounded-lg border border-shield-border bg-shield-card p-10 text-center text-sm text-slate-400">
              Select a finding from the list to inspect its automated classification and submit a
              human review decision.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
