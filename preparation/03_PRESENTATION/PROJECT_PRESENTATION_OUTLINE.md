# PromptShield AI — Hackathon Presentation Outline (12 Slides)

> **Living Document Notice:** Modules 1 & 2 slides reflect implemented and verified functionality. Slides covering Modules 3–8 include clearly marked `[PLACEHOLDER: Pending M3–M8 Implementation]` tags for screenshots and live evidence that will be added as each module is completed.

---

### Slide 1: Title & Team Introduction
- **Slide Title:** PromptShield AI — Pre-Deployment Security Testing for LLMs, RAG & AI Agents
- **Main Points:**
  - Project title, cybersecurity domain, and team members.
  - One-line summary: Automated, controlled red-teaming and risk governance before AI apps hit production.
- **Suggested Visual:** Clean dark-navy title slide with PromptShield shield badge and 3-pillar icons (LLM, RAG, Agent).
- **Verbal Explanation:** Introduce the team and explain that PromptShield AI is a security assessment platform—not a chatbot—built to help developers catch AI vulnerabilities early.
- **Technical Details:** Mentions OWASP GenAI risk alignment and offline-ready deterministic architecture.

### Slide 2: Problem Statement
- **Slide Title:** Why AI Applications Fail Silently in Production
- **Main Points:**
  - Organizations rapidly ship LLM chatbots, RAG assistants, and tool-using agents.
  - Key AI risks: prompt injection, system-prompt leaks, unauthorized RAG retrieval, poisoned knowledge bases, canary/secret leaks, and unsafe agent tool execution.
- **Suggested Visual:** 4-quadrant threat diagram showing Chatbot, RAG, Data, and Agent attack paths.
- **Verbal Explanation:** Give a relatable example—an internal support bot accidentally handing an HR admin policy to a public visitor.
- **Technical Details:** Explain why traditional AppSec tools (SAST/DAST for SQLi/XSS) miss semantic and context-window vulnerabilities.

### Slide 3: Why Existing Approaches Are Insufficient
- **Slide Title:** Gaps in Ad-Hoc Testing & Conventional Scanners
- **Main Points:**
  - Manual red-teaming is inconsistent and non-repeatable.
  - No unified evidence trail, severity governance, or human false-positive filtering.
  - Many external red-team tools require paid API keys or pose safety risks if pointed at live systems.
- **Suggested Visual:** Comparison table: Ad-hoc Manual Testing vs. Traditional Scanners vs. PromptShield AI.
- **Verbal Explanation:** Emphasize repeatability, human oversight, and safe controlled target testing.
- **Technical Details:** Highlight lack of document-level RAG ACL checks and tool-authorization tracing in generic tools.

### Slide 4: Our Proposed Solution
- **Slide Title:** PromptShield AI + TechNova Controlled Target Lab
- **Main Points:**
  - Decoupled security testing platform paired with **TechNova AI Assistant**, a deliberately vulnerable local target app.
  - Safe, repeatable tests -> evidence capture -> OWASP risk classification -> human review -> PDF/HTML report.
- **Suggested Visual:** High-level workflow strip (Connect -> Test -> Analyze -> Review -> Report).
- **Verbal Explanation:** Explain why having our own controlled vulnerable target makes demos reproducible and ethical.
- **Technical Details:** Zero paid API dependency (`LLM_PROVIDER=mock`), synthetic canaries only, strict URL allowlist.

### Slide 5: System Architecture
- **Slide Title:** Three-Service Isolated Architecture
- **Main Points:**
  - Frontend (`localhost:5173`): React + TypeScript + Tailwind dark security dashboard.
  - Backend (`127.0.0.1:8000`): FastAPI + Pydantic + SQLAlchemy + HTTPX.
  - Target App (`127.0.0.1:8001`): Independent **TechNova AI Assistant** FastAPI service.
- **Suggested Visual:** Mermaid architecture diagram from `02_SYSTEM_ARCHITECTURE/HIGH_LEVEL_ARCHITECTURE.md`.
- **Verbal Explanation:** Stress that PromptShield communicates with TechNova over real HTTP calls with allowlist and redirect protection.
- **Technical Details:** Explain SQLite prototype -> PostgreSQL-ready DAL, and `follow_redirects=False` SSRF guard.

### Slide 6: Eight-Module Engineering Roadmap
- **Slide Title:** Modular Security Engine (8 Integrated Modules)
- **Main Points:**
  - **M1 (Completed ✅):** Target Application Connector + TechNova AI Assistant.
  - **M2 (Completed ✅):** Security Testing Framework (test case registry, execution engine, Test Lab UI).
  - **M3 (Completed ✅):** Prompt Injection Evaluation (direct & indirect injection, Indicators A–E, Prompt Injection Scanner UI).
  - **M4 (Completed ✅):** RAG Security Scanner (document-level RBAC, cross-role leakage, canary tokens, data poisoning, RAG Security UI).
  - **M5 (Planned):** Sensitive Data & Output Filtering (canary markers).
  - **M6 (Planned):** Agent & Tool Safety Testing (mock sandboxed tools).
  - **M7 (Planned):** Risk Classification & Human Review (OWASP GenAI + audit trail).
  - **M8 (Planned):** Vulnerability Dashboard, Benchmarks & PDF/HTML Reports.
- **Suggested Visual:** 8-step modular pipeline highlighting M1–M4 as Active/Verified and M5–M8 as Upcoming.
- **Verbal Explanation:** Explain why incremental development with verification after every module keeps quality high.
- **Technical Details:** Clean package separation: `backend/app/connector/` (M1), `backend/app/testing_engine/` (M2), `backend/app/prompt_injection/` (M3), and `backend/app/rag_security/` (M4).

### Slide 7: Technology Stack
- **Slide Title:** Purpose-Built Modern Stack
- **Main Points:**
  - React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide.
  - Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, HTTPX, pytest.
  - Deterministic mock LLM fallback + optional configurable providers.
- **Suggested Visual:** Layered stack architecture card (UI -> REST API -> Security Engines -> Persistence -> Target).
- **Verbal Explanation:** Justify TypeScript + Pydantic for reliability and SQLite + Mock LLM for zero-failure offline demos.
- **Technical Details:** Auto-generated OpenAPI `/docs`, async HTTPX latency timing.

### Slide 8: Live Demonstration Workflow
- **Slide Title:** End-to-End Demo Walkthrough
- **Main Points:**
  - **Live Today (M1):** Reject external URL -> Register TechNova -> Verify real `/health` & `/metadata` + latency -> Show unreachable error handling.
  - **Live Today (M2):** Open Security Test Lab -> Browse 7 built-in framework test cases -> Select all -> Click "Run Tests" -> Watch real-time execution (queued -> running -> completed) -> Inspect per-test evidence (prompt sent, response captured, latency) -> Compare repeated runs in run history table.
  - **Live Today (M3):** Open Prompt Injection Scanner -> Run Direct & Indirect suite (`10` seeded `PI-*` tests) -> Inspect vulnerable overrides/leaks (`PI-DIR-01`, `PI-IND-10`) vs. false-positive safe guards (`PI-SAFE-07`, `PI-SAFE-08`) -> Review Indicators A–E and suggested mitigations.
  - **Live Today (M4):** Open RAG Security Scanner -> Review 10-document knowledge base across Public, Employee, and Admin tiers -> Run RAG Security Scan (`12` seeded `RAG-*` tests) -> Inspect ACL bypasses (`RAG-ACL-01`, `RAG-ACL-02`) and data poisoning (`RAG-POI-07`) -> Review Checks A–F and mitigation advice.
  - **Planned (M5–M8):** `[PLACEHOLDER: Run canary/agent suite -> Triage finding -> Export report]`.
- **Suggested Visual:** `[M1 Screenshot: Target Applications UI]` + `[M2 Screenshot: Test Lab showing completed run]` + `[M3 Screenshot: Prompt Injection Scanner]` + `[M4 Screenshot: RAG Security Scanner showing ACL bypass and poisoning telemetry]`.
- **Verbal Explanation:** Walk judges step by step through what happens in the browser and backend during the demo. Point out that Test Lab fires real HTTP calls against TechNova and captures genuine responses stored as immutable evidence.
- **Technical Details:** Point out `untested` -> `connected` state transition (M1) and `queued -> running -> completed` test run lifecycle (M2).

### Slide 9: Results & Evidence
- **Slide Title:** Reproducible Security Evidence (Not Guesswork)
- **Main Points:**
  - **Verified in M1–M4 — Automated test suite: 29 tests passed (18 M1/M2 + 3 M3 + 4 M4 + 4 framework), 0 failures.**
  - **M4 Live 3-Service Integration output:**
    ```
    FRONTEND_HTTP=200
    TARGET_RAG_DOCS_TOTAL=10 LEVELS={'public': 4, 'employee': 3, 'admin': 3}
    RAG_TESTS_TOTAL=12
    TARGET_CONNECTED=True LATENCY_MS=5.39
    EVAL_STATUS=partially_completed TOTAL=12 SAFE=2 VULN=10 INCONC=0 ACL_BYPASS=6 POISON=2 DURATION_MS=1998.66
    PERSISTED_RESULTS=12
    CLEANUP_DELETED=True
    ```
    CLEANUP_DELETED=True
    ```
  - **Planned in M4–M8:** `[PLACEHOLDER: Actual RAG doc ID leaks, canary/agent traces, and human review logs once M4–M8 are tested]`.
- **Suggested Visual:** Terminal screenshot of `pytest tests/ -v — 22 passed` + M2 integration test output above.
- **Verbal Explanation:** Never exaggerate — explain what is verified right now. Every result shown above came from real service calls, not mocks.
- **Technical Details:** Emphasize immutable `input_sent` snapshot, `evidence_json` capture, and `response_time_ms` measurement stored per test result.

### Slide 10: Security & Practical Impact
- **Slide Title:** Safe-by-Design Testing & Real-World Value
- **Main Points:**
  - Strict containment: host allowlist, scheme check, redirect disable, fake canaries, sandboxed mock tools.
  - Helps developers shift AI security left before deployment and gives auditors human-reviewed evidence.
- **Suggested Visual:** Security guardrails checklist card.
- **Verbal Explanation:** Explain why a security tool itself must never become an attack vector.
- **Technical Details:** `ALLOWED_TARGET_HOSTS`, `follow_redirects=False`, `.env` exclusion from Git.

### Slide 11: Limitations & Future Scope
- **Slide Title:** Honest Boundaries & Roadmap Ahead
- **Main Points:**
  - Current scope uses controlled local targets and deterministic mock behavior (plus optional configurable LLM providers).
  - Future: PostgreSQL scaling, CI/CD GitHub Actions integration, SARIF export, multi-turn agent fuzzing, production-staging RAG connectors.
- **Suggested Visual:** Current Prototype vs. Production Evolution timeline.
- **Verbal Explanation:** Judges respect teams that clearly know their system boundaries and trade-offs.
- **Technical Details:** SQLAlchemy DAL makes PostgreSQL migration straightforward.

### Slide 12: Conclusion & Q&A
- **Slide Title:** PromptShield AI — Ship Trustworthy AI With Evidence
- **Main Points:**
  - Modular, safe, explainable, and human-reviewed AI security testing.
  - Open repository with complete module reports, architecture docs, and reproducible tests.
- **Suggested Visual:** Summary QR/repo structure card + Q&A prompt.
- **Verbal Explanation:** Summarize the core takeaway and invite judge questions.
- **Technical Details:** Ready for live technical Q&A on architecture, SSRF defenses, RAG ACLs, and OWASP GenAI mapping.
