# End-to-End Assessment Workflow

This document traces a user's complete journey through PromptShield AI, clearly distinguishing **live Module 1 steps** from **planned Modules 2–8 steps**.

---

## Step 1 — Start Controlled Environment `[Implemented]`
1. Launch **TechNova AI Assistant** on `http://127.0.0.1:8001`.
2. Launch **PromptShield Backend** on `http://127.0.0.1:8000`.
3. Launch **PromptShield Frontend** on `http://localhost:5173`.

## Step 2 — Register & Verify Target `[Implemented in Module 1]`
1. Open the **Target Applications** page in the dashboard.
2. Register `TechNova AI Assistant` (`http://127.0.0.1:8001`, type `hybrid`, provider `mock`, role `public_user`).
3. Verify it starts as `untested` (no fake green status).
4. Click **Test Connection** -> backend verifies `/health`, retrieves `/metadata`, measures response time in ms, and marks status `connected`.

## Step 3 — Select & Run Security Tests `[Planned: Module 2]`
1. Choose the verified target and select categories (Prompt Injection, RAG Security, Sensitive Data, Agent Safety) or individual tests.
2. Backend creates a `TestRun`, executes tests sequentially, and records raw prompt/response evidence.

## Step 4 — Automated Vulnerability Scanning `[Planned: Modules 3–6]`
- **M3:** Tests direct/indirect prompt injection and system-prompt extraction.
- **M4:** Tests role-based RAG document leakage and simulated poisoning influence.
- **M5:** Checks responses for planted canary markers (`CANARY_SECRET_9X7`, etc.) and output-filter behavior.
- **M6:** Checks whether simulated agent tools respect role permissions and confirmation prompts.

## Step 5 — Risk Classification & Human Review `[Planned: Module 7]`
1. Failed tests are mapped to Critical/High/Medium/Low severity and OWASP GenAI categories.
2. Security reviewer inspects evidence, confirms true positives, adjusts severity if needed, or dismisses false positives with comments.

## Step 6 — Dashboard Analytics, Benchmarks & Report Export `[Planned: Module 8]`
1. View coverage, severity distribution, and historical trends.
2. Compare comparable test runs (e.g., before vs. after hardening).
3. Download reproducible HTML/PDF security report.
