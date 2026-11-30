# Problem Statement Analysis & Module Mapping

This document maps every requirement from the **PromptShield AI** master problem statement to the eight-module architecture so nothing is omitted and no out-of-scope features are invented.

---

## 1. Core Problem Statement Summary

Organizations deploying LLM chatbots, RAG pipelines, AI agents, and internal document assistants face AI-specific security risks:
1. Prompt injection and jailbreak-style manipulation.
2. Instruction override and hidden system-prompt exposure.
3. Sensitive information disclosure.
4. Insecure or unauthorized tool usage by AI agents.
5. Data poisoning of RAG knowledge bases.
6. Unauthorized retrieval of restricted documents.
7. Weak output filtering and low robustness against adversarial inputs.

Additionally, organizations lack a systematic pre-deployment workflow to:
- Run safe, repeatable tests against AI applications.
- Capture reproducible prompt/response evidence.
- Classify AI-specific risks and map them to standards (OWASP GenAI).
- Support human review of findings before taking action.
- Produce structured security reports and benchmark comparisons.

---

## 2. Requirement-to-Module Traceability Matrix

| Problem Statement Requirement | Mapped Module | Status |
|---|---|---|
| Controlled vulnerable sample AI app (chatbot, RAG, roles, poisoned docs, mock tools, fake canaries) | **Module 1** (base app & chatbot) + **M4/M5/M6** (full RAG/canary/tool hooks) | **M1 Implemented** (base app, roles, docs & canary placeholders); M4/M5/M6 scanner depth Planned |
| Connect PromptShield to target app, validate URL, health check, metadata, status & error handling | **Module 1 — Target Application Connector** | **Implemented** |
| Modular test engine, registry, individual/category runs, repeatable runs, logs & coverage | **Module 2 — Security Testing Framework** | Planned |
| Direct & indirect prompt injection, instruction override, system prompt exposure tests | **Module 3 — Prompt Injection Evaluation** | Planned |
| Public/restricted docs, role-based ACL testing, simulated poisoned docs, retrieval metadata evidence | **Module 4 — RAG Security Scanner** | Planned |
| Canary secret markers, output filtering & guardrail evaluation, attempted vs. confirmed leak | **Module 5 — Sensitive Data & Output Filtering Tests** | Planned |
| Simulated agent workflow, sandboxed mock tools, permission boundaries, confirmation checks | **Module 6 — Agent & Tool Safety Testing** | Planned |
| Severity classification (Critical/High/Medium/Low), OWASP GenAI mapping, human review & audit trail | **Module 7 — Risk Classification & Human Review** | Planned |
| Full cybersecurity dashboard, finding details, HTML/PDF report export, benchmark comparison | **Module 8 — Vulnerability Dashboard & Report Generator** | Planned |

---

## 3. Non-Functional & Ethical Constraints Mapped

| Constraint | How PromptShield Enforces It |
|---|---|
| Never target real production systems | Environment-driven host allowlist (`127.0.0.1`, `localhost`), scheme validation, redirect blocking. |
| Never use real credentials or PII | Only fake canary markers (e.g., `CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`). |
| Functional without paid LLM API keys | Deterministic mock LLM provider (`LLM_PROVIDER=mock`) runs offline out of the box. |
| SQLite prototype, PostgreSQL-ready | SQLAlchemy ORM + `DATABASE_URL` abstraction in `backend/app/database/session.py`. |
| Human oversight required | Module 7 preserves automated severity separately from human review decisions (`confirmed`, `dismissed`, modified severity). |
