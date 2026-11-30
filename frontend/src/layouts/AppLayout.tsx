import type { ReactNode } from "react";
import { Shield, Activity, Layers, FlaskConical, ShieldAlert, Database, Terminal } from "lucide-react";

export type ActivePage = "overview" | "targets" | "test_lab" | "prompt_injection" | "rag_security";

interface AppLayoutProps {
  children: ReactNode;
  backendOnline: boolean | null;
  activePage: ActivePage;
  onNavigate: (page: ActivePage) => void;
}

export function AppLayout({ children, backendOnline, activePage, onNavigate }: AppLayoutProps) {
  const navClass = (selected: boolean) =>
    selected
      ? "w-full flex items-center gap-2.5 px-3 py-2 rounded-md bg-sky-500/10 text-sky-300 border border-sky-500/20 font-medium text-left"
      : "w-full flex items-center gap-2.5 px-3 py-2 rounded-md text-slate-300 hover:bg-shield-card hover:text-slate-100 border border-transparent text-left transition-colors";

  return (
    <div className="min-h-screen bg-shield-bg text-slate-100 flex">
      {/* Sidebar */}
      <aside className="w-64 border-r border-shield-border bg-shield-surface flex flex-col justify-between p-5 shrink-0">
        <div>
          <div className="flex items-center gap-3 pb-6 border-b border-shield-border">
            <div className="p-2 rounded-lg bg-sky-500/10 border border-sky-500/30 text-shield-accent">
              <Shield className="w-5 h-5" />
            </div>
            <div>
              <h1 className="font-semibold text-sm tracking-wide text-slate-100">PromptShield AI</h1>
              <p className="text-xs text-slate-400">AI Security Platform</p>
            </div>
          </div>

          <nav className="mt-6 space-y-1.5 text-sm">
            <button
              type="button"
              onClick={() => onNavigate("overview")}
              className={navClass(activePage === "overview")}
            >
              <Activity className="w-4 h-4" />
              <span>Platform Overview</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate("targets")}
              className={navClass(activePage === "targets")}
            >
              <Layers className="w-4 h-4" />
              <span>Target Applications</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate("test_lab")}
              className={navClass(activePage === "test_lab")}
            >
              <FlaskConical className="w-4 h-4" />
              <span>Security Test Lab</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate("prompt_injection")}
              className={navClass(activePage === "prompt_injection")}
            >
              <ShieldAlert className="w-4 h-4" />
              <span>Prompt Injection Scanner</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate("rag_security")}
              className={navClass(activePage === "rag_security")}
            >
              <Database className="w-4 h-4" />
              <span>RAG Security Scanner</span>
            </button>
            <div className="flex items-center gap-2.5 px-3 py-2 rounded-md text-slate-500 cursor-not-allowed">
              <Terminal className="w-4 h-4" />
              <span>Scanners &amp; Reports (M5–M8)</span>
            </div>
          </nav>
        </div>

        <div className="pt-4 border-t border-shield-border text-xs text-slate-400 space-y-1.5">
          <div className="flex items-center justify-between">
            <span>Backend API</span>
            <span
              className={`inline-flex items-center gap-1.5 font-medium ${backendOnline === true
                ? "text-emerald-400"
                : backendOnline === false
                  ? "text-amber-400"
                  : "text-slate-400"
                }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${backendOnline === true
                  ? "bg-emerald-400"
                  : backendOnline === false
                    ? "bg-amber-400"
                    : "bg-slate-500"
                  }`}
              />
              {backendOnline === true ? "Connected" : backendOnline === false ? "Offline" : "Checking"}
            </span>
          </div>
          <p className="text-[11px] text-slate-500">Controlled testing environment only.</p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8 overflow-y-auto">{children}</main>
    </div>
  );
}
