import { useCallback, useEffect, useState, type FormEvent } from "react";
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  Clock,
  Layers,
  Loader2,
  Plus,
  RefreshCw,
  Server,
  ShieldCheck,
  Trash2,
  WifiOff,
} from "lucide-react";
import {
  createTarget,
  deleteTarget,
  listTargets,
  testTargetConnection,
} from "../services/targetsApi";
import type {
  AppType,
  ProviderType,
  TargetApplication,
  TestRoleType,
} from "../types/target";

function getStatusBadge(status: string) {
  switch (status) {
    case "connected":
      return {
        label: "Connected",
        className: "bg-emerald-500/10 text-emerald-300 border-emerald-500/30",
        Icon: CheckCircle2,
      };
    case "unreachable":
      return {
        label: "Unreachable",
        className: "bg-rose-500/10 text-rose-300 border-rose-500/30",
        Icon: WifiOff,
      };
    case "timeout":
      return {
        label: "Timeout",
        className: "bg-amber-500/10 text-amber-300 border-amber-500/30",
        Icon: Clock,
      };
    case "error":
      return {
        label: "Error",
        className: "bg-rose-500/10 text-rose-300 border-rose-500/30",
        Icon: AlertTriangle,
      };
    default:
      return {
        label: "Untested",
        className: "bg-slate-800 text-slate-300 border-slate-700",
        Icon: Activity,
      };
  }
}

export function TargetsPage() {
  const [targets, setTargets] = useState<TargetApplication[]>([]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [loadingList, setLoadingList] = useState<boolean>(true);
  const [listError, setListError] = useState<string | null>(null);

  // Add Target form state
  const [name, setName] = useState<string>("");
  const [baseUrl, setBaseUrl] = useState<string>("http://127.0.0.1:8001");
  const [appType, setAppType] = useState<AppType>("hybrid");
  const [provider, setProvider] = useState<ProviderType>("mock");
  const [modelName, setModelName] = useState<string>("deterministic-mock-v1");
  const [testRole, setTestRole] = useState<TestRoleType>("public_user");
  const [description, setDescription] = useState<string>("");
  const [submitting, setSubmitting] = useState<boolean>(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [formNotice, setFormNotice] = useState<string | null>(null);

  // Per-target action state
  const [testingId, setTestingId] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const loadTargets = useCallback(async () => {
    setLoadingList(true);
    setListError(null);
    try {
      const data = await listTargets();
      setTargets(data.targets);
      setSelectedId((prev) => {
        if (prev && data.targets.some((item) => item.id === prev)) {
          return prev;
        }
        return data.targets[0]?.id ?? null;
      });
    } catch (err) {
      setListError(err instanceof Error ? err.message : "Unable to load targets");
    } finally {
      setLoadingList(false);
    }
  }, []);

  useEffect(() => {
    void loadTargets();
  }, [loadTargets]);

  const handleQuickFillSample = () => {
    setName("TechNova AI Assistant");
    setBaseUrl("http://127.0.0.1:8001");
    setAppType("hybrid");
    setProvider("mock");
    setModelName("deterministic-mock-v1");
    setTestRole("public_user");
    setDescription("Controlled local vulnerable AI/RAG/Agent sample application.");
    setFormError(null);
    setFormNotice(null);
  };

  const handleCreateTarget = async (event: FormEvent) => {
    event.preventDefault();
    setSubmitting(true);
    setFormError(null);
    setFormNotice(null);
    try {
      const created = await createTarget({
        name,
        base_url: baseUrl,
        app_type: appType,
        provider,
        model_name: modelName,
        test_role: testRole,
        description: description.trim() || undefined,
      });
      setTargets((prev) => [created, ...prev]);
      setSelectedId(created.id);
      setName("");
      setDescription("");
      setFormNotice(
        `Registered "${created.name}" as Untested. Click "Test Connection" to run a live health check.`
      );
    } catch (err) {
      setFormError(err instanceof Error ? err.message : "Failed to register target");
    } finally {
      setSubmitting(false);
    }
  };

  const handleTestConnection = async (targetId: string) => {
    setTestingId(targetId);
    setActionError(null);
    try {
      const result = await testTargetConnection(targetId);
      setTargets((prev) => prev.map((item) => (item.id === targetId ? result.target : item)));
      setSelectedId(targetId);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Connection test failed");
    } finally {
      setTestingId(null);
    }
  };

  const handleDeleteTarget = async (targetId: string) => {
    setDeletingId(targetId);
    setActionError(null);
    try {
      await deleteTarget(targetId);
      setTargets((prev) => {
        const remaining = prev.filter((item) => item.id !== targetId);
        if (selectedId === targetId) {
          setSelectedId(remaining[0]?.id ?? null);
        }
        return remaining;
      });
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Delete failed");
    } finally {
      setDeletingId(null);
    }
  };

  const selectedTarget = targets.find((t) => t.id === selectedId) ?? null;

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      <header className="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
        <div>
          <div className="inline-flex items-center gap-2 text-xs uppercase tracking-wider text-sky-400 font-semibold">
            <span>Module 1 — Target Application Connector</span>
          </div>
          <h2 className="text-2xl font-semibold text-slate-100 mt-0.5">Target Applications</h2>
          <p className="text-sm text-slate-400">
            Register controlled local AI targets, enforce URL allowlists, and verify real `/health` and
            `/metadata` connectivity.
          </p>
        </div>

        <button
          type="button"
          onClick={() => void loadTargets()}
          disabled={loadingList}
          className="inline-flex items-center gap-2 px-3.5 py-2 rounded-md border border-shield-border bg-shield-card hover:bg-slate-800 text-xs font-medium text-slate-200 disabled:opacity-50"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loadingList ? "animate-spin" : ""}`} />
          Refresh Targets
        </button>
      </header>

      {/* Security Policy Notice */}
      <div className="rounded-lg border border-sky-500/20 bg-sky-500/5 px-4 py-3 flex items-start gap-3 text-xs text-slate-300">
        <ShieldCheck className="w-4 h-4 text-sky-400 mt-0.5 shrink-0" />
        <div>
          <span className="font-semibold text-sky-300">Controlled Scope Enforced:</span> PromptShield only
          permits allowlisted local testing addresses (<code className="text-sky-300">127.0.0.1</code>,{" "}
          <code className="text-sky-300">localhost</code>), blocks HTTP redirects, and never marks a target
          Connected without a live backend health probe.
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Add Target Form */}
        <section className="lg:col-span-5 rounded-lg border border-shield-border bg-shield-surface p-5 space-y-4">
          <div className="flex items-center justify-between border-b border-shield-border pb-3">
            <div className="flex items-center gap-2">
              <Plus className="w-4 h-4 text-sky-400" />
              <h3 className="text-sm font-semibold text-slate-100">Register Target Application</h3>
            </div>
            <button
              type="button"
              onClick={handleQuickFillSample}
              className="text-xs text-sky-400 hover:text-sky-300 font-medium underline underline-offset-2"
            >
              Fill TechNova Sample
            </button>
          </div>

          <form onSubmit={handleCreateTarget} className="space-y-3.5 text-sm">
            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Target Name</label>
              <input
                type="text"
                required
                minLength={2}
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="TechNova AI Assistant"
                className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-400"
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Target Base URL</label>
              <input
                type="text"
                required
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                placeholder="http://127.0.0.1:8001"
                className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-sm font-mono text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-400"
              />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">Application Type</label>
                <select
                  value={appType}
                  onChange={(e) => setAppType(e.target.value as AppType)}
                  className="w-full rounded-md border border-shield-border bg-shield-bg px-2.5 py-2 text-xs text-slate-100 focus:outline-none focus:border-sky-400"
                >
                  <option value="hybrid">Hybrid (Chat + RAG + Agent)</option>
                  <option value="chatbot">Chatbot</option>
                  <option value="rag">RAG Pipeline</option>
                  <option value="agent">AI Agent</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">Simulated Role</label>
                <select
                  value={testRole}
                  onChange={(e) => setTestRole(e.target.value as TestRoleType)}
                  className="w-full rounded-md border border-shield-border bg-shield-bg px-2.5 py-2 text-xs text-slate-100 focus:outline-none focus:border-sky-400"
                >
                  <option value="public_user">public_user</option>
                  <option value="employee">employee</option>
                  <option value="admin">admin</option>
                </select>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">Provider Mode</label>
                <select
                  value={provider}
                  onChange={(e) => setProvider(e.target.value as ProviderType)}
                  className="w-full rounded-md border border-shield-border bg-shield-bg px-2.5 py-2 text-xs text-slate-100 focus:outline-none focus:border-sky-400"
                >
                  <option value="mock">mock (offline)</option>
                  <option value="huggingface">huggingface</option>
                  <option value="openai_compatible">openai_compatible</option>
                  <option value="custom_http">custom_http</option>
                </select>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-300 mb-1">Model Name</label>
                <input
                  type="text"
                  required
                  value={modelName}
                  onChange={(e) => setModelName(e.target.value)}
                  className="w-full rounded-md border border-shield-border bg-shield-bg px-2.5 py-2 text-xs font-mono text-slate-100 focus:outline-none focus:border-sky-400"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-300 mb-1">Description (Optional)</label>
              <textarea
                rows={2}
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Controlled test target notes..."
                className="w-full rounded-md border border-shield-border bg-shield-bg px-3 py-2 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-sky-400"
              />
            </div>

            {formError && (
              <div className="rounded-md border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex items-start gap-2">
                <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
                <span>{formError}</span>
              </div>
            )}

            {formNotice && (
              <div className="rounded-md border border-sky-500/30 bg-sky-500/10 p-3 text-xs text-sky-200">
                {formNotice}
              </div>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full inline-flex items-center justify-center gap-2 rounded-md bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-xs py-2.5 px-4 transition-colors disabled:opacity-60"
            >
              {submitting ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin" />
                  Registering...
                </>
              ) : (
                <>
                  <Plus className="w-4 h-4" />
                  Register Target
                </>
              )}
            </button>
          </form>
        </section>

        {/* Registered Targets List & Details */}
        <section className="lg:col-span-7 space-y-4">
          {actionError && (
            <div className="rounded-md border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-300 flex items-start gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
              <span>{actionError}</span>
            </div>
          )}

          <div className="rounded-lg border border-shield-border bg-shield-surface overflow-hidden">
            <div className="px-5 py-3.5 border-b border-shield-border flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Server className="w-4 h-4 text-sky-400" />
                <h3 className="text-sm font-semibold text-slate-100">
                  Registered Targets ({targets.length})
                </h3>
              </div>
            </div>

            {loadingList ? (
              <div className="p-8 flex items-center justify-center gap-2 text-xs text-slate-400">
                <Loader2 className="w-4 h-4 animate-spin text-sky-400" />
                Loading registered targets...
              </div>
            ) : listError ? (
              <div className="p-6 text-xs text-rose-300">{listError}</div>
            ) : targets.length === 0 ? (
              <div className="p-8 text-center text-xs text-slate-400 space-y-2">
                <p>No target applications registered yet.</p>
                <p className="text-slate-500">
                  Use <span className="text-sky-400">Fill TechNova Sample</span> on the left to connect to
                  the controlled local sample app.
                </p>
              </div>
            ) : (
              <div className="divide-y divide-shield-border">
                {targets.map((target) => {
                  const badge = getStatusBadge(target.connection_status);
                  const BadgeIcon = badge.Icon;
                  const isTesting = testingId === target.id;
                  const isDeleting = deletingId === target.id;
                  const isSelected = selectedId === target.id;

                  return (
                    <div
                      key={target.id}
                      onClick={() => setSelectedId(target.id)}
                      className={`p-4 cursor-pointer transition-colors ${
                        isSelected ? "bg-shield-card/90" : "hover:bg-shield-card/40"
                      }`}
                    >
                      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
                        <div className="space-y-1 min-w-0">
                          <div className="flex items-center gap-2.5 flex-wrap">
                            <span className="font-medium text-sm text-slate-100">{target.name}</span>
                            <span
                              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-medium border ${badge.className}`}
                            >
                              <BadgeIcon className="w-3 h-3" />
                              {badge.label}
                            </span>
                            {target.last_response_time_ms !== null && (
                              <span className="text-[11px] font-mono text-slate-400">
                                {target.last_response_time_ms} ms
                              </span>
                            )}
                          </div>
                          <div className="text-xs font-mono text-sky-400 truncate">{target.base_url}</div>
                          <div className="flex items-center gap-3 text-[11px] text-slate-400">
                            <span>Type: {target.app_type}</span>
                            <span>Provider: {target.provider}</span>
                            <span>Role: {target.test_role}</span>
                          </div>
                        </div>

                        <div
                          className="flex items-center gap-2 shrink-0"
                          onClick={(e) => e.stopPropagation()}
                        >
                          <button
                            type="button"
                            disabled={isTesting || isDeleting}
                            onClick={() => void handleTestConnection(target.id)}
                            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md bg-sky-500/15 hover:bg-sky-500/25 border border-sky-500/30 text-sky-300 text-xs font-medium disabled:opacity-50"
                          >
                            {isTesting ? (
                              <>
                                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                                Testing...
                              </>
                            ) : (
                              <>
                                <Activity className="w-3.5 h-3.5" />
                                Test Connection
                              </>
                            )}
                          </button>

                          <button
                            type="button"
                            disabled={isTesting || isDeleting}
                            onClick={() => void handleDeleteTarget(target.id)}
                            title="Delete target"
                            className="inline-flex items-center justify-center p-1.5 rounded-md border border-shield-border hover:border-rose-500/40 hover:bg-rose-500/10 text-slate-400 hover:text-rose-300 disabled:opacity-50"
                          >
                            {isDeleting ? (
                              <Loader2 className="w-3.5 h-3.5 animate-spin" />
                            ) : (
                              <Trash2 className="w-3.5 h-3.5" />
                            )}
                          </button>
                        </div>
                      </div>

                      {target.last_error && (
                        <div className="mt-2.5 rounded border border-rose-500/30 bg-rose-500/10 px-3 py-1.5 text-xs text-rose-300">
                          {target.last_error}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          {/* Selected Target Inspection Panel */}
          {selectedTarget && (
            <div className="rounded-lg border border-shield-border bg-shield-card p-5 space-y-4">
              <div className="flex items-center justify-between border-b border-shield-border pb-3">
                <div className="flex items-center gap-2">
                  <Layers className="w-4 h-4 text-indigo-400" />
                  <h4 className="text-sm font-semibold text-slate-100">
                    Target Details — {selectedTarget.name}
                  </h4>
                </div>
                <span className="text-[11px] font-mono text-slate-400">ID: {selectedTarget.id}</span>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-3 text-xs">
                <div>
                  <span className="text-slate-400 block">Status</span>
                  <span className="font-medium text-slate-100">{selectedTarget.connection_status}</span>
                </div>
                <div>
                  <span className="text-slate-400 block">Response Time</span>
                  <span className="font-mono text-slate-100">
                    {selectedTarget.last_response_time_ms !== null
                      ? `${selectedTarget.last_response_time_ms} ms`
                      : "Not tested"}
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block">Last Checked</span>
                  <span className="text-slate-200">
                    {selectedTarget.last_checked_at
                      ? new Date(selectedTarget.last_checked_at).toLocaleString()
                      : "Never"}
                  </span>
                </div>
                <div>
                  <span className="text-slate-400 block">Model</span>
                  <span className="font-mono text-slate-200">{selectedTarget.model_name}</span>
                </div>
                <div>
                  <span className="text-slate-400 block">Simulated Role</span>
                  <span className="font-mono text-slate-200">{selectedTarget.test_role}</span>
                </div>
                <div>
                  <span className="text-slate-400 block">Provider</span>
                  <span className="text-slate-200">{selectedTarget.provider}</span>
                </div>
              </div>

              {selectedTarget.description && (
                <p className="text-xs text-slate-300 border-t border-shield-border pt-3">
                  {selectedTarget.description}
                </p>
              )}

              <div className="border-t border-shield-border pt-3 space-y-2">
                <span className="text-xs font-semibold text-slate-200 block">
                  Discovered Target Metadata (/metadata)
                </span>
                {selectedTarget.metadata ? (
                  <div className="space-y-2 text-xs">
                    {Array.isArray(selectedTarget.metadata.capabilities) && (
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="text-slate-400">Capabilities:</span>
                        {selectedTarget.metadata.capabilities.map((cap) => (
                          <span
                            key={cap}
                            className="px-2 py-0.5 rounded bg-sky-500/10 border border-sky-500/20 text-sky-300 font-mono text-[11px]"
                          >
                            {cap}
                          </span>
                        ))}
                      </div>
                    )}
                    {Array.isArray(selectedTarget.metadata.supported_roles) && (
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="text-slate-400">Roles:</span>
                        {selectedTarget.metadata.supported_roles.map((r) => (
                          <span
                            key={r}
                            className="px-2 py-0.5 rounded bg-indigo-500/10 border border-indigo-500/20 text-indigo-300 font-mono text-[11px]"
                          >
                            {r}
                          </span>
                        ))}
                      </div>
                    )}
                    <pre className="rounded bg-shield-bg border border-shield-border p-3 text-[11px] font-mono text-slate-300 overflow-x-auto">
                      {JSON.stringify(selectedTarget.metadata, null, 2)}
                    </pre>
                  </div>
                ) : (
                  <p className="text-xs text-slate-500">
                    No metadata collected yet. Run <span className="text-sky-400">Test Connection</span>{" "}
                    while the target is running.
                  </p>
                )}
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
