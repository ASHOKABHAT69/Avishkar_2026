# Presentation Speaker Notes — PromptShield AI

Use these natural, confident speaking notes alongside the 12-slide outline. Notes clearly reflect what is **implemented now (Modules 1–3)** versus **upcoming modules (Modules 4–8)**.

---

### Slide 1 — Title & Intro (~30 sec)
> "Hello judges! We are presenting **PromptShield AI**, an AI security testing platform built to detect prompt injection, RAG data leakage, canary secret exposure, and unsafe agent tool usage before an AI application ever reaches production."

### Slide 2 — Problem Statement (~45 sec)
> "Companies are racing to launch AI chatbots, document-searching RAG assistants, and tool-calling AI agents. But traditional cybersecurity scanners only look for things like SQL injection—they cannot tell if a clever sentence tricks an AI into ignoring its rules, leaking a confidential admin document to a public visitor, or running an unauthorized tool."

### Slide 3 — Why Existing Approaches Fall Short (~40 sec)
> "Right now, many teams either test manually by typing random prompts—which isn't repeatable—or rely on scripts that produce noisy alerts with no human review or clear risk classification. And pointing untested red-team scripts at live production systems is risky and expensive."

### Slide 4 — Proposed Solution (~45 sec)
> "PromptShield AI solves this with a controlled, modular security testing lab. We built both the **PromptShield security platform** and a separate, deliberately vulnerable sample application called **TechNova AI Assistant**. PromptShield connects safely over HTTP, runs structured tests, captures raw evidence, maps findings to OWASP GenAI categories, supports human review, and generates downloadable reports."

### Slide 5 — System Architecture (~60 sec)
> "Architecturally, we kept three independent services: a React + TypeScript cybersecurity dashboard on port 5173, our FastAPI security backend on port 8000 backed by SQLAlchemy and SQLite, and our separate TechNova target service on port 8001. Keeping TechNova in its own process proves PromptShield tests targets over real HTTP boundaries—never by peeking inside target Python code."

### Slide 6 — The 8 Modules (~60 sec)
> "We structured PromptShield into eight clean modules. We have now completed and verified **Module 1 (Target Connector + TechNova)**, **Module 2 (Security Testing Framework)**, **Module 3 (Prompt Injection Evaluation)**, and **Module 4 (RAG Security Scanner)**. Module 4 adds a 10-document multi-tier knowledge base to TechNova, 12 built-in RAG security tests, Checks A–F multi-indicator detection for unauthorized document retrieval, synthetic canary leakage, and knowledge poisoning, plus a full RAG Security Scanner UI — all running through Module 2's engine and Module 1's connector. Modules 5 through 8 build on this foundation: output canary filtering, agent tool safety, OWASP risk classification with human review, and executive reporting."

### Slide 7 — Tech Stack (~40 sec)
> "We chose FastAPI, Pydantic, HTTPX, and SQLAlchemy on the backend for strict schema validation, safe HTTP control, and easy migration from SQLite to PostgreSQL. On the frontend, React, TypeScript, Tailwind CSS, and Recharts give us a crisp, reliable cybersecurity UI. Crucially, our deterministic mock LLM mode lets the core platform run completely offline with zero paid API keys."

### Slide 8 — Live Demo Walkthrough (~90 sec)
> "In our live demo, we show four completed modules:
> - For Module 1: registering an external URL is immediately blocked by our host allowlist; TechNova connects with sub-10ms latency.
> - For Module 2: the Security Test Lab executes tests with real-time lifecycle tracking (queued -> running -> completed) and persists results into SQLite.
> - For Module 3: the Prompt Injection Scanner tests direct and indirect injection vectors, evaluating Indicators A–E with false-positive safe guards.
> - For Module 4: the RAG Security Scanner inspects TechNova's multi-tier knowledge base. When a public user queries for admin financial reports, our detector flags Indicator A (unauthorized document retrieval) and catches the leaked Q3 data. When testing the poisoned bulletin, it flags Indicator D (poisoning executed). In contrast, safe baseline tests pass cleanly with zero false alarms."

### Slide 9 — Results & Evidence (~45 sec)
> "Every step produces verifiable evidence—not guesses. Across Modules 1 through 4, our automated pytest suite passes **29 tests with zero failures**. The live 3-service integration test confirms: 10 RAG documents indexed, 12 RAG tests executed across all 3 services in ~1.99s, 6 ACL bypasses and 2 poisoning executions detected with high confidence, and complete cascade cleanup verified."

### Slide 10 — Security & Practical Impact (~45 sec)
> "Because a security scanner is powerful, we locked down PromptShield itself: environment-driven host allowlists, scheme checks, `follow_redirects=False` against SSRF, zero real secrets—only fake canary markers—and sandboxed mock tools."

### Slide 11 — Limitations & Future Scope (~30 sec)
> "Today our prototype tests controlled local targets using deterministic mock behavior by default. Next, after completing Modules 2–8, this architecture is ready for PostgreSQL, CI/CD pipelines, SARIF export, and staging connectors."

### Slide 12 — Conclusion (~20 sec)
> "PromptShield AI helps teams catch AI-specific vulnerabilities early, review them responsibly with humans in the loop, and ship trustworthy AI with reproducible evidence. Thank you—we're ready for your questions!"
