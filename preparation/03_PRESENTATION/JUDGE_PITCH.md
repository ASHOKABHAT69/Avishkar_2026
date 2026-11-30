# Judge Pitch — 60-Second & 3-Minute Scripts

---

## 60-Second Elevator Pitch

> "Organizations are deploying LLM chatbots, RAG document assistants, and AI agents faster than security teams can evaluate them. Traditional scanners catch SQL injection, not prompt injection, leaked system prompts, cross-role RAG document exposure, or unauthorized agent tool calls.
>
> **PromptShield AI** is a controlled AI security testing platform built to solve this before deployment. We separate three clean services: a React cybersecurity dashboard, a FastAPI testing and risk-classification backend, and an isolated, deliberately vulnerable sample app called **TechNova AI Assistant**.
>
> PromptShield connects safely via strict host allowlists, runs repeatable prompt-injection, RAG, canary-leakage, and mock-agent tests without needing paid API keys, maps failures to OWASP GenAI categories, keeps humans in the loop to confirm or dismiss false positives, and exports reproducible HTML/PDF security reports. Right now Module 1 and TechNova are live and verified, and we're ready to show how the connector validates targets safely."

---

## 3-Minute Detailed Pitch

> "Hi everyone—we're building **PromptShield AI**, an AI Security Testing Platform focused on pre-deployment vulnerability detection and risk governance for LLM applications.
>
> **The Problem:** Modern AI apps don't just generate text—they retrieve private company documents via RAG and execute functions as AI agents. That creates four major blind spots for traditional AppSec tools: first, direct and indirect prompt injection; second, system prompt and sensitive data leakage; third, RAG access-control bypasses and poisoned documents; and fourth, agents invoking privileged tools without confirmation. On top of that, teams lack a repeatable way to collect evidence, separate real bugs from false positives, and generate audit-ready reports.
>
> **Our Solution & Architecture:** Instead of building another chatbot, we built a dedicated security assessment platform around three isolated components:
> 1. A **React + TypeScript + Tailwind** dark cybersecurity dashboard.
> 2. A **FastAPI + SQLAlchemy** platform backend housing our connector, testing framework, specialized scanners, OWASP GenAI risk engine, human review audit trail, and report generator.
> 3. **TechNova AI Assistant**, our standalone, deliberately vulnerable local target application with simulated roles (`public_user`, `employee`, `admin`), fictional documents, fake canary tokens, and mock agent tools.
>
> **What Makes Our Engineering Stand Out:**
> - **Safe by design:** Target connections pass through an environment-driven host allowlist, scheme checks, timeout limits, and `follow_redirects=False` so PromptShield can never be abused as an SSRF proxy against external sites.
> - **Offline & reproducible:** A deterministic mock LLM provider ensures our entire demonstration works reliably without external API keys or real credentials.
> - **Human-in-the-loop governance:** Automated findings never bypass human judgment—reviewers can confirm, reclassify, or dismiss false positives while preserving the original automated classification in an audit log.
>
> **Current Status (Modules 1–4 Live):** Today our Target Application Connector, TechNova target, Security Testing Framework, Prompt Injection Evaluation Scanner, and RAG Security Scanner (document-level RBAC, cross-role leakage, canary tokens, and knowledge poisoning with Checks A–F) are implemented and verified end-to-end with 29 automated tests and live three-service integration tests. Thank you!"
