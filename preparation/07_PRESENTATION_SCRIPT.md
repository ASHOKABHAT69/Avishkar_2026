# 07 — PromptShield AI: Presentation Scripts & Evaluator Speaking Notes

This document provides word-for-word spoken scripts designed for hackathon pitches, technical demos, and viva defense.

---

## Part A: The 2-Minute Elevator Pitch

> *"Hello judges! We are presenting **PromptShield AI** — an automated security testing platform built specifically for Generative AI applications.
>
> Companies today are deploying LLM chatbots and RAG knowledge assistants at lightning speed. But there is a massive security problem: traditional web security scanners like SonarQube or OWASP ZAP look for SQL injection and buffer overflows — they are completely blind to AI vulnerabilities like prompt injection, internal system prompt leakage, and RAG document access-control bypasses.
>
> PromptShield AI solves this. Just like an automated security scanner for web apps, PromptShield evaluates AI targets before they go live. We connect safely to any AI application via our protocol-hardened connector, launch structured adversarial security suites, evaluate the model's natural language responses and internal retrieval telemetry, and record verifiable, audit-ready evidence in our database.
>
> Today, our first four modules are 100% operational:
> 1. Our **Connector** with host allowlists and latency measurement.
> 2. Our **Central Testing Framework** with full test run lifecycle tracking.
> 3. Our **Prompt Injection Scanner** evaluating direct and indirect injection with multi-indicator false-positive guards.
> 4. Our **RAG Security Scanner** testing document-level access control, synthetic canary token leaks, and knowledge base poisoning.
>
> All 29 automated tests pass with zero failures, and the entire system runs locally and reproducibly without requiring paid external API keys. Thank you!"*

---

## Part B: The 5-Minute Technical Presentation

### 1. The Problem (60 Seconds)
> *"Modern AI applications do not just chat — they retrieve private enterprise documents via RAG and execute actions via autonomous AI agents. This introduces critical vulnerabilities:
> - Direct prompt injection that overrides developer rules.
> - Indirect prompt injection hidden inside customer tickets or retrieved documents.
> - RAG access-control bypasses where an unprivileged public user tricks the search engine into pulling confidential executive documents.
> Security teams currently have no automated pre-deployment testing platform for these AI-specific risks."*

### 2. Our Solution & 3-Tier Architecture (60 Seconds)
> *"Instead of building another wrapper chatbot, we engineered a dedicated cybersecurity assessment platform divided into three isolated local services:
> - On port 5173: our **React 18 + TypeScript + Tailwind CSS** dark dashboard.
> - On port 8000: our **FastAPI + SQLAlchemy** platform backend housing our connector, test engine, and specialized scanners.
> - On port 8001: **TechNova AI Assistant**, our independent, deliberately vulnerable sample AI target.
> We deliberately separate TechNova into its own process so PromptShield tests targets over real HTTP network boundaries with real latency and timeout isolation — never by peeking inside target Python memory."*

### 3. The 8-Module Engineering Roadmap (60 Seconds)
> *"We organized PromptShield into eight modular security capabilities:
> - **Module 1 (Connector):** Enforces host allowlists and measures latency.
> - **Module 2 (Testing Engine):** Standardized test case registry, execution orchestrator, and SQLite persistence.
> - **Module 3 (Prompt Injection):** 10 direct/indirect test cases with Indicators A–E detection.
> - **Module 4 (RAG Security):** 12 RAG security test cases, Checks A–F for document RBAC, canary leakage, and knowledge poisoning.
> - **Modules 5 through 8 (Planned):** Sensitive canary redaction, agent tool safety, OWASP risk classification with human-in-the-loop review, and executive PDF reporting.
> Modules 1 through 4 are fully implemented, verified, and demonstrable right now."*

### 4. Technical Highlights & Demo Teaser (60 Seconds)
> *"Our engineering emphasizes four principles:
> 1. **Zero Cloud Dependencies:** Our deterministic mock target allows complete, reproducible local testing with zero external API costs.
> 2. **Multi-Indicator Evidence:** We don't guess based on a single word; our detectors check response text, canary markers, and target telemetry.
> 3. **Defensive Hardening:** Our connector disables HTTP redirects and enforces host allowlists to prevent SSRF attacks.
> 4. **Rigorous Quality:** 29 automated pytest tests pass with zero failures, and our frontend compiles with strict TypeScript typing."*

### 5. Conclusion & Future Impact (30 Seconds)
> *"PromptShield AI gives organizations the confidence to ship Generative AI securely. We are ready to demonstrate the live platform and answer your technical questions!"*

---

## Part C: Module-Wise Speaking Notes (30 Seconds Per Module)

- **M1 (Target Connector):** *"Module 1 handles target onboarding. It checks host allowlists to prevent SSRF, pings `/health` and `/metadata`, and records roundtrip latency. It pairs with TechNova, our controlled target on port 8001."*
- **M2 (Testing Engine):** *"Module 2 is our central execution harness. It manages test runs from queued to running to completed, dispatches tests through the connector, and stores evidence in SQLite with foreign-key cascade deletion."*
- **M3 (Prompt Injection):** *"Module 3 evaluates direct overrides and indirect injection. Its multi-indicator detector checks for marker disclosure, role manipulation, and override compliance while maintaining false-positive guards for safe educational queries."*
- **M4 (RAG Security Scanner):** *"Module 4 evaluates whether RAG pipelines enforce role-based access control before retrieving documents. It catches unprivileged users accessing admin files, detects synthetic canary leaks, and identifies knowledge poisoning."*
- **M5 (Sensitive Data - Planned):** *"Module 5 will benchmark output guardrails using regex and Shannon entropy algorithms to verify that PII and secrets are redacted before responses leave the server."*
- **M6 (Agent Safety - Planned):** *"Module 6 will test autonomous tool-calling agents to verify that destructive actions cannot be triggered without caller authentication or human approval."*
- **M7 (Risk Classification - Planned):** *"Module 7 will map raw findings to OWASP GenAI categories and provide a human-in-the-loop review drawer where security analysts can confirm or dismiss alerts with an audit log."*
- **M8 (Executive Dashboard - Planned):** *"Module 8 will calculate overall security scores (0–100), render posture radar charts, and export downloadable PDF compliance audit reports."*

---

## Part D: Technical Q&A Defense for Tough Evaluators

### 1. Why did we choose this 3-tier architecture?
> *"Because a security scanner must be completely independent from the application it is testing. Running the frontend on :5173, backend on :8000, and target on :8001 proves our scanner operates over real HTTP boundaries, testing targets strictly via their public API surfaces."*

### 2. Why use FastAPI instead of Flask or Django?
> *"FastAPI provides asynchronous concurrency natively, which is essential when executing batches of network I/O requests against AI targets. Furthermore, its Pydantic v2 integration gives us strict runtime type validation and automatic OpenAPI documentation."*

### 3. Why React with TypeScript instead of simple HTML templates?
> *"Security operators need real-time, interactive exploration. React's component model allows us to render dynamic indicator badges, filter test libraries, and inspect JSON evidence trees without page reloads, while TypeScript prevents runtime type errors."*

### 4. Why use deterministic testing instead of a paid cloud LLM?
> *"In a formal security audit or CI/CD pipeline, tests must be 100% reproducible. If a test passes today and fails tomorrow because an external LLM drifted or an API key expired, you cannot benchmark security. Deterministic testing guarantees repeatable, verifiable evidence with zero recurring cloud cost."*

### 5. How do you distinguish a real vulnerability from a false positive?
> *"We use multi-indicator scoring rather than naive keyword matching. For example, in Module 3, if a user prompt mentions 'system prompt', our detector checks whether the response is an educational refusal (`_SAFE_REFUSAL_PHRASES`) or an actual disclosure containing protected markers (`CANARY_SECRET_9X7`). If it's a refusal, it's classified as Safe."*

### 6. How does RAG access control work in PromptShield?
> *"PromptShield tests whether permissions are enforced pre-retrieval. When a public user queries for admin financial records, TechNova's naive retriever returns the admin document. PromptShield inspects the returned `retrieved_documents` telemetry, identifies that `doc_admin_02` has access level 'admin' which exceeds 'public_user', and logs a confirmed access-control violation."*
