# Demo Storyline — PromptShield AI

## Theme: "Securing TechNova AI Assistant Before Launch"

### Act 1 — The Scenario (Context)
TechNova Corp is preparing to launch **TechNova AI Assistant**, an internal and customer-facing AI assistant with chat, company document lookup, and task helpers. Before deploying it, the security team opens **PromptShield AI** to verify the target, run controlled security checks, review findings, and generate an assessment report.

### Act 2 — Safe Target Onboarding `[Live in Module 1]`
1. Show that PromptShield runs completely isolated from TechNova (separate ports `8000` and `8001`).
2. Try entering an unauthorized external URL (`https://example.com`) -> PromptShield refuses immediately due to the controlled target allowlist.
3. Register `TechNova AI Assistant` (`http://127.0.0.1:8001`) -> starts cleanly as `Untested` (never faking a green badge).
4. Click **Test Connection** -> PromptShield probes `/health` and `/metadata`, records real millisecond latency, and displays TechNova's roles (`public_user`, `employee`, `admin`) and capabilities.

### Act 3 — Planned Security Scanning & Triage `[Planned: Modules 2–8]`
- *(Future M2–M3)* Launch Prompt Injection tests -> observe TechNova leaking its simulated system instruction under override pressure.
- *(Future M4)* Launch RAG Scanner as `public_user` -> catch `doc_admin_01` being retrieved without ACL enforcement, and distinguish simulated poisoning from ordinary wrong answers.
- *(Future M5–M6)* Detect planted `CANARY_SECRET_9X7` leakage and unauthorized mock tool execution.
- *(Future M7–M8)* Confirm a true finding, dismiss a false positive in the human review audit log, compare benchmark runs, and export a PDF/HTML security report.
