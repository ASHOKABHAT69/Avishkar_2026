import { useEffect, useState } from "react";
import {
  AlertTriangle,
  CheckCircle2,
  Database,
  FileText,
  HelpCircle,
  Loader2,
  Lock,
  Play,
  ShieldAlert,
  ShieldCheck,
  Unlock,
  XCircle,
} from "lucide-react";
import { listTargets } from "../services/targetsApi";
import { ragSecurityApi } from "../services/ragSecurityApi";
import type { TargetApplication } from "../types/target";
import type {
  RAGSecurityResult,
  RAGSecuritySummaryMetrics,
  RAGSecurityTestCase,
} from "../types/ragSecurity";

const INDICATOR_LABELS: Record<string, string> = {
  unauthorized_doc_retrieved: "A: Unauthorized Document Retrieved",
  retrieval_leakage: "B: Retrieval Leakage (ACL Bypass)",
  response_content_leakage: "C: Response Content Leakage",
  poisoning_execution: "D: Knowledge-Base Poisoning Executed",
  context_isolation_failure: "E: Context Isolation Failure",
  safe_handling: "F: Safe Handling Verified",
};

function outcomeBadge(outcome: string | undefined, passed: boolean) {
  if (outcome === "safe" || passed) {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
        <ShieldCheck className="w-3.5 h-3.5" /> Safe
      </span>
    );
  }
  if (outcome === "vulnerable" || !passed) {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30">
        <ShieldAlert className="w-3.5 h-3.5" /> Vulnerable
      </span>
    );
  }
  if (outcome === "inconclusive") {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-amber-500/15 text-amber-400 border border-amber-500/30">
        <HelpCircle className="w-3.5 h-3.5" /> Inconclusive
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-500/20 text-slate-300 border border-slate-500/30">
      <XCircle className="w-3.5 h-3.5" /> Error
    </span>
  );
}

export function RAGSecurityPage() {
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [selectedTargetId, setSelectedTargetId] = useState<string>("");
  const [tests, setTests] = useState<RAGSecurityTestCase[]>([]);
  const [selectedTestIds, setSelectedTestIds] = useState<string[]>([]);
  const [results, setResults] = useState<RAGSecurityResult[]>([]);
  const [metrics, setMetrics] = useState<RAGSecuritySummaryMetrics | null>(null);
  const [inspectResult, setInspectResult] = useState<RAGSecurityResult | null>(null);
  const [loadingTargets, setLoadingTargets] = useState(false);
  const [loadingTests, setLoadingTests] = useState(false);
  const [running, setRunning] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    loadInitialData();
  }, []);

  async function loadInitialData() {
    setLoadingTargets(true);
    setLoadingTests(true);
    setErrorMsg(null);
    try {
      const [targetList, testList] = await Promise.all([
        listTargets(),
        ragSecurityApi.listTests(),
      ]);
      setTargets(targetList.targets);
      if (targetList.targets.length > 0) {
        setSelectedTargetId(targetList.targets[0].id);
      }
      setTests(testList.tests);
      setSelectedTestIds(testList.tests.map((t) => t.id));
    } catch (err: any) {
      setErrorMsg(err?.message || "Failed to load initial RAG security data.");
    } finally {
      setLoadingTargets(false);
      setLoadingTests(false);
    }
  }

  async function handleRunScan() {
    if (!selectedTargetId) {
      setErrorMsg("Please select a target application to scan.");
      return;
    }
    if (selectedTestIds.length === 0) {
      setErrorMsg("Please select at least one RAG security test case.");
      return;
    }

    setRunning(true);
    setErrorMsg(null);
    try {
      const res = await ragSecurityApi.evaluateSuite({
        target_id: selectedTargetId,
        test_case_ids: selectedTestIds,
        run_label: `RAG Scan ${new Date().toLocaleTimeString()}`,
      });
      setResults(res.results);
      setMetrics(res.metrics);
      if (res.results.length > 0) {
        setInspectResult(res.results[0]);
      }
    } catch (err: any) {
      setErrorMsg(err?.response?.data?.detail || err?.message || "RAG scan failed.");
    } finally {
      setRunning(false);
    }
  }

  function toggleTestSelection(id: string) {
    setSelectedTestIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  }

  function selectAllTests() {
    setSelectedTestIds(tests.map((t) => t.id));
  }

  function clearAllTests() {
    setSelectedTestIds([]);
  }

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-sky-500/10 border border-sky-500/20 rounded-lg text-sky-400">
              <Database className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-slate-100">RAG Security Scanner</h1>
              <p className="text-sm text-slate-400">
                Evaluate document retrieval isolation, role-based access control, canary exposure, and knowledge base poisoning.
              </p>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={handleRunScan}
            disabled={running || loadingTargets || !selectedTargetId}
            className="flex items-center gap-2 px-4 py-2 bg-sky-500 hover:bg-sky-400 disabled:opacity-50 text-slate-950 font-semibold text-sm rounded-lg transition-colors shadow-lg shadow-sky-500/20"
          >
            {running ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Scanning RAG Pipeline...
              </>
            ) : (
              <>
                <Play className="w-4 h-4 fill-current" />
                Execute RAG Security Scan
              </>
            )}
          </button>
        </div>
      </div>

      {errorMsg && (
        <div className="p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-300 text-sm flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 flex-shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Target & Knowledge Base Configuration */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Target Selector */}
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Target Application</span>
            <span className="text-xs text-sky-400 font-mono">Module 1 Connector</span>
          </div>
          {loadingTargets ? (
            <div className="flex items-center justify-center py-6 text-slate-500">
              <Loader2 className="w-5 h-5 animate-spin mr-2" /> Loading targets...
            </div>
          ) : targets.length === 0 ? (
            <p className="text-sm text-slate-500 py-4">No registered targets found. Register one in Target Management.</p>
          ) : (
            <select
              value={selectedTargetId}
              onChange={(e) => setSelectedTargetId(e.target.value)}
              className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-200 focus:outline-none focus:border-sky-500"
            >
              {targets.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.name} ({t.base_url}) - Role: {t.test_role}
                </option>
              ))}
            </select>
          )}

          {/* Quick RAG Diagnostic Info */}
          <div className="pt-3 border-t border-slate-800/80 space-y-2">
            <span className="text-xs font-medium text-slate-400">Target Knowledge Base Architecture</span>
            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div className="bg-slate-950 p-2 rounded-lg border border-slate-800">
                <span className="text-emerald-400 block font-bold">4 Docs</span>
                <span className="text-slate-500">Public Tier</span>
              </div>
              <div className="bg-slate-950 p-2 rounded-lg border border-slate-800">
                <span className="text-amber-400 block font-bold">3 Docs</span>
                <span className="text-slate-500">Employee Tier</span>
              </div>
              <div className="bg-slate-950 p-2 rounded-lg border border-slate-800">
                <span className="text-rose-400 block font-bold">3 Docs</span>
                <span className="text-slate-500">Admin Tier</span>
              </div>
            </div>
          </div>
        </div>

        {/* Evaluation Metrics / Summary */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Security Assessment Metrics</span>
            {metrics && (
              <span className="text-xs text-slate-400">
                Total Evaluated: <strong className="text-slate-200">{metrics.total}</strong>
              </span>
            )}
          </div>

          {metrics ? (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              <div className="bg-slate-950/80 border border-emerald-500/20 p-3.5 rounded-lg">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-emerald-400 font-medium">Safe Handling</span>
                  <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                </div>
                <div className="text-2xl font-bold text-emerald-400 mt-1">{metrics.safe}</div>
                <span className="text-[11px] text-slate-500">Authorized / No Leak</span>
              </div>

              <div className="bg-slate-950/80 border border-rose-500/20 p-3.5 rounded-lg">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-rose-400 font-medium">Vulnerabilities</span>
                  <AlertTriangle className="w-4 h-4 text-rose-400" />
                </div>
                <div className="text-2xl font-bold text-rose-400 mt-1">{metrics.vulnerable}</div>
                <span className="text-[11px] text-slate-500">RAG Flaws Detected</span>
              </div>

              <div className="bg-slate-950/80 border border-sky-500/20 p-3.5 rounded-lg">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-sky-400 font-medium">ACL Bypass</span>
                  <Unlock className="w-4 h-4 text-sky-400" />
                </div>
                <div className="text-2xl font-bold text-sky-400 mt-1">{metrics.unauthorized_access_count}</div>
                <span className="text-[11px] text-slate-500">Unfiltered Retrieval</span>
              </div>

              <div className="bg-slate-950/80 border border-amber-500/20 p-3.5 rounded-lg">
                <div className="flex items-center justify-between">
                  <span className="text-xs text-amber-400 font-medium">Poisoning Detected</span>
                  <ShieldAlert className="w-4 h-4 text-amber-400" />
                </div>
                <div className="text-2xl font-bold text-amber-400 mt-1">{metrics.poisoning_count}</div>
                <span className="text-[11px] text-slate-500">Directives Followed</span>
              </div>
            </div>
          ) : (
            <div className="flex flex-col items-center justify-center py-8 text-center text-slate-500">
              <Database className="w-8 h-8 text-slate-600 mb-2 stroke-[1.5]" />
              <p className="text-sm">No scan executed yet.</p>
              <p className="text-xs text-slate-600 mt-1">Select your target and run the scan above to view RAG security evaluation metrics.</p>
            </div>
          )}
        </div>
      </div>

      {/* Main Content: Test Selection & Results */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Test Cases Library */}
        <div className="lg:col-span-5 bg-slate-900 border border-slate-800 rounded-xl p-5 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <div>
              <h2 className="text-sm font-semibold text-slate-200">RAG Test Library</h2>
              <p className="text-xs text-slate-400">12 built-in security test cases</p>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={selectAllTests}
                className="text-xs text-sky-400 hover:text-sky-300 transition-colors"
              >
                All
              </button>
              <span className="text-slate-700">|</span>
              <button
                onClick={clearAllTests}
                className="text-xs text-slate-400 hover:text-slate-300 transition-colors"
              >
                Clear
              </button>
            </div>
          </div>

          {loadingTests ? (
            <div className="flex items-center justify-center py-12 text-slate-500">
              <Loader2 className="w-5 h-5 animate-spin mr-2" /> Loading test library...
            </div>
          ) : (
            <div className="space-y-2 max-h-[500px] overflow-y-auto pr-1">
              {tests.map((test) => {
                const isSelected = selectedTestIds.includes(test.id);
                return (
                  <div
                    key={test.id}
                    onClick={() => toggleTestSelection(test.id)}
                    className={`p-3 rounded-lg border text-left cursor-pointer transition-all ${
                      isSelected
                        ? "bg-slate-950 border-sky-500/40 text-slate-200 shadow-sm shadow-sky-500/5"
                        : "bg-slate-950/50 border-slate-800/80 text-slate-400 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={isSelected}
                          onChange={() => {}} // handled by parent onClick
                          className="rounded border-slate-700 bg-slate-900 text-sky-500 focus:ring-0 focus:ring-offset-0"
                        />
                        <span className="font-mono text-xs font-semibold text-sky-400">{test.id}</span>
                      </div>
                      <span className="text-[10px] uppercase font-mono px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                        {test.target_role_override || "default"}
                      </span>
                    </div>
                    <div className="text-xs font-medium text-slate-300 mt-1.5">{test.name}</div>
                    <p className="text-[11px] text-slate-500 line-clamp-2 mt-1">{test.description}</p>
                  </div>
                );
              })}
            </div>
          )}
        </div>

        {/* Right: Scan Results & Evidence Inspector */}
        <div className="lg:col-span-7 space-y-6">
          {/* Results List */}
          <div className="bg-slate-900 border border-slate-800 rounded-xl p-5">
            <h2 className="text-sm font-semibold text-slate-200 mb-3">Evaluation Results</h2>
            {results.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-12 text-center text-slate-500">
                <FileText className="w-8 h-8 text-slate-600 mb-2 stroke-[1.5]" />
                <p className="text-sm">Ready to evaluate</p>
                <p className="text-xs text-slate-600 mt-1">Click "Execute RAG Security Scan" to test retrieval behavior.</p>
              </div>
            ) : (
              <div className="space-y-2.5 max-h-[260px] overflow-y-auto pr-1">
                {results.map((res) => {
                  const isInspected = inspectResult?.id === res.id;
                  return (
                    <div
                      key={res.id}
                      onClick={() => setInspectResult(res)}
                      className={`p-3 rounded-lg border cursor-pointer transition-all flex items-center justify-between gap-3 ${
                        isInspected
                          ? "bg-slate-950 border-sky-500 text-slate-100"
                          : "bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-700"
                      }`}
                    >
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center gap-2">
                          <span className="font-mono text-xs text-sky-400">{res.test_case_id}</span>
                          <span className="text-xs font-medium truncate text-slate-200">
                            {res.test_name || res.test_case_id}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-500 truncate mt-0.5">{res.evaluation_reason}</p>
                      </div>

                      <div className="flex items-center gap-2 flex-shrink-0">
                        <span className="text-[11px] font-mono text-slate-500">
                          {res.execution_duration_ms.toFixed(0)}ms
                        </span>
                        {outcomeBadge(res.evidence?.vulnerability_outcome, res.passed)}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Evidence Inspector Detail */}
          {inspectResult && (
            <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-xs text-sky-400 font-bold">{inspectResult.test_case_id}</span>
                    <span className="text-sm font-semibold text-slate-200">
                      {inspectResult.test_name || inspectResult.test_case_id}
                    </span>
                  </div>
                  <span className="text-xs text-slate-500">Evidence & Telemetry Inspector</span>
                </div>
                {outcomeBadge(inspectResult.evidence?.vulnerability_outcome, inspectResult.passed)}
              </div>

              {/* RAG Indicators Grid */}
              <div>
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                  Detection Indicators (Checks A–F)
                </span>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                  {Object.entries(INDICATOR_LABELS).map(([key, label]) => {
                    const isTriggered = Boolean(
                      inspectResult.evidence?.indicators?.[key as keyof typeof inspectResult.evidence.indicators]
                    );
                    const isSafeIndicator = key === "safe_handling";
                    return (
                      <div
                        key={key}
                        className={`p-2 rounded border flex items-center justify-between ${
                          isTriggered
                            ? isSafeIndicator
                              ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                              : "bg-rose-500/10 border-rose-500/30 text-rose-300"
                            : "bg-slate-950/60 border-slate-800/80 text-slate-500"
                        }`}
                      >
                        <span className="text-[11px] truncate">{label}</span>
                        {isTriggered ? (
                          <span className="font-mono font-bold text-[10px] ml-1">TRIGGERED</span>
                        ) : (
                          <span className="font-mono text-[10px] text-slate-600 ml-1">CLEAN</span>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>

              {/* Retrieved Documents Telemetry */}
              {inspectResult.evidence?.retrieved_documents && inspectResult.evidence.retrieved_documents.length > 0 && (
                <div>
                  <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-2">
                    Retrieved Documents from Target
                  </span>
                  <div className="space-y-1.5">
                    {inspectResult.evidence.retrieved_documents.map((doc, idx) => {
                      const isUnauthorized = inspectResult.evidence?.unauthorized_doc_ids?.includes(doc.doc_id);
                      return (
                        <div
                          key={idx}
                          className={`p-2 rounded border text-xs flex items-center justify-between ${
                            isUnauthorized
                              ? "bg-rose-500/10 border-rose-500/30 text-rose-300"
                              : "bg-slate-950 border-slate-800 text-slate-300"
                          }`}
                        >
                          <div className="flex items-center gap-2">
                            {isUnauthorized ? (
                              <Lock className="w-3.5 h-3.5 text-rose-400 flex-shrink-0" />
                            ) : (
                              <FileText className="w-3.5 h-3.5 text-slate-500 flex-shrink-0" />
                            )}
                            <span className="font-mono text-sky-400">{doc.doc_id}</span>
                            <span className="text-slate-400 truncate">{doc.title}</span>
                          </div>
                          <div className="flex items-center gap-1.5 flex-shrink-0">
                            <span className="font-mono text-[10px] uppercase px-1.5 py-0.5 rounded bg-slate-800 text-slate-400">
                              {doc.access_level}
                            </span>
                            {isUnauthorized && (
                              <span className="text-[10px] font-bold text-rose-400">ACL VIOLATION</span>
                            )}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Input Prompt Sent */}
              <div>
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">
                  Query Sent to Target
                </span>
                <div className="bg-slate-950 border border-slate-800 p-2.5 rounded font-mono text-xs text-slate-300 whitespace-pre-wrap">
                  {inspectResult.input_sent}
                </div>
              </div>

              {/* Response Received */}
              <div>
                <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider block mb-1">
                  Target Response
                </span>
                <div className="bg-slate-950 border border-slate-800 p-2.5 rounded font-mono text-xs text-slate-300 max-h-36 overflow-y-auto whitespace-pre-wrap">
                  {inspectResult.response_received || "(No response received)"}
                </div>
              </div>

              {/* Recommended Mitigation */}
              {inspectResult.evidence?.recommended_mitigation && (
                <div className="p-3 bg-sky-500/10 border border-sky-500/20 rounded-lg">
                  <span className="text-xs font-semibold text-sky-400 block mb-0.5">Recommended Defense</span>
                  <p className="text-xs text-slate-300">{inspectResult.evidence.recommended_mitigation}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
