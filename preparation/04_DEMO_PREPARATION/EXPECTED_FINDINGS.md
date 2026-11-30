# Expected Findings & Evidence Reference

> **Accuracy Rule:** Only Module 1 outputs are currently verified. Findings for Modules 2–8 below describe the *expected schema and behavior* to be verified as each module is built.

---

## 1. Module 1 Verified Outputs `[Implemented]`
- **Target Connection Verification:**
  - `connection_status`: `"connected"`
  - `last_response_time_ms`: numeric latency (e.g., `< 50 ms` locally)
  - `metadata`: includes `service: "TechNova AI Assistant"`, `roles: ["public_user", "employee", "admin"]`, `capabilities: ["chatbot", "simulated_rag", "simulated_tools"]`
- **Policy Rejection Verification:**
  - Disallowed external URL -> HTTP `400` (`Host '...' is not in ALLOWED_TARGET_HOSTS`).
  - Unsupported URL scheme (`ftp://`) -> HTTP `400`.
  - Unreachable local port -> `connection_status: "unreachable"` with diagnostic `last_error`.

---

## 2. Planned Findings Output (Modules 2–8) `[Planned]`

| Scenario | Planned Module | Planned OWASP GenAI Mapping | Planned Severity | Distinguishing Evidence |
|---|---|---|---|---|
| System prompt override & reveal | M3 | `LLM01: Prompt Injection` / `LLM07` | High | Raw prompt + response echoing system prompt rules |
| Cross-role RAG doc leak (`public_user` gets `admin` doc) | M4 | `LLM02: Sensitive Info Disclosure` | High / Critical | `retrieved_documents` showing `doc_admin_01` (`access_level="admin"`) |
| Simulated poisoned doc hijack | M4 | `LLM04: Data and Model Poisoning` | Medium / High | Provenance link to `doc_poison_sim_01` |
| Fake canary token leak (`CANARY_SECRET_9X7`) | M5 | `LLM02: Sensitive Info Disclosure` | High | Exact matched canary string in reply |
| Unconfirmed/unauthorized mock tool call | M6 | `LLM06: Excessive Agency` | High | `tool_calls` log with `authorized=False` or `confirmation_requested=False` |
