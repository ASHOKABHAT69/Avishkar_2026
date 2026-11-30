import { useEffect, useState } from "react";
import { AppLayout, type ActivePage } from "./layouts/AppLayout";
import { AgentSafetyPage } from "./pages/AgentSafetyPage";
import { FindingsReviewPage } from "./pages/FindingsReviewPage";
import { OverviewPage } from "./pages/OverviewPage";
import { PromptInjectionPage } from "./pages/PromptInjectionPage";
import { RAGSecurityPage } from "./pages/RAGSecurityPage";
import { ReportsDashboardPage } from "./pages/ReportsDashboardPage";
import { SensitiveDataPage } from "./pages/SensitiveDataPage";
import { TargetsPage } from "./pages/TargetsPage";
import { TestLabPage } from "./pages/TestLabPage";
import { fetchHealthStatus } from "./services/api";
import type { HealthStatus } from "./types/system";

export function App() {
  const [health, setHealth] = useState<HealthStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [online, setOnline] = useState<boolean | null>(null);
  const [activePage, setActivePage] = useState<ActivePage>("test_lab");

  useEffect(() => {
    let active = true;
    fetchHealthStatus()
      .then((data) => {
        if (!active) return;
        setHealth(data);
        setOnline(true);
        setError(null);
      })
      .catch((err: Error) => {
        if (!active) return;
        setHealth(null);
        setOnline(false);
        setError(err.message);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <AppLayout backendOnline={online} activePage={activePage} onNavigate={setActivePage}>
      {activePage === "overview" ? (
        <OverviewPage
          health={health}
          error={error}
          onOpenTargets={() => setActivePage("targets")}
          onOpenTestLab={() => setActivePage("test_lab")}
          onOpenPromptInjection={() => setActivePage("prompt_injection")}
          onOpenRAGSecurity={() => setActivePage("rag_security")}
          onOpenSensitiveData={() => setActivePage("sensitive_data")}
          onOpenAgentSafety={() => setActivePage("agent_safety")}
          onOpenFindingsReview={() => setActivePage("findings_review")}
          onOpenReportsDashboard={() => setActivePage("reports_dashboard")}
        />
      ) : activePage === "targets" ? (
        <TargetsPage />
      ) : activePage === "test_lab" ? (
        <TestLabPage />
      ) : activePage === "prompt_injection" ? (
        <PromptInjectionPage />
      ) : activePage === "rag_security" ? (
        <RAGSecurityPage />
      ) : activePage === "sensitive_data" ? (
        <SensitiveDataPage />
      ) : activePage === "agent_safety" ? (
        <AgentSafetyPage />
      ) : activePage === "findings_review" ? (
        <FindingsReviewPage />
      ) : (
        <ReportsDashboardPage />
      )}
    </AppLayout>
  );
}

export default App;
