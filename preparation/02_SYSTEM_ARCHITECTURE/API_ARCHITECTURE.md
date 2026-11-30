# API Architecture — PromptShield AI

All PromptShield platform endpoints are versioned under `/api/v1` and documented automatically via FastAPI OpenAPI (`/docs`).

---

## 1. Implemented Endpoints (Init + Module 1)

### System Endpoints (`backend/app/api/health.py`)
- `GET /` — Service metadata (`name`, `version`, `docs_url`, `health_url`).
- `GET /api/v1/health` — Platform liveness, version, environment, `llm_provider`, UTC timestamp.

### Target Connector Endpoints (`backend/app/connector/router.py`)
- `POST /api/v1/targets` — Register a new controlled target (enforces URL allowlist; starts with `connection_status = "untested"`).
- `GET /api/v1/targets` — List all registered targets ordered by newest first.
- `GET /api/v1/targets/{target_id}` — Retrieve details and discovered metadata for a single target (`404` if not found).
- `POST /api/v1/targets/{target_id}/test-connection` — Perform a live HTTPX `/health` + `/metadata` probe (`follow_redirects=False`), measure latency, persist status/error, and return full diagnostic output.
- `DELETE /api/v1/targets/{target_id}` — Remove a registered target (`404` if not found).

### Controlled Sample Target Endpoints (`sample_target_app/app/main.py` on `:8001`)
- `GET /` — Target app info and list of simulated vulnerability flags for controlled testing.
- `GET /health` — Target liveness check (`status: "ok"`).
- `GET /metadata` — Target capabilities (`chatbot`, `simulated_rag`, `simulated_tools`), supported roles, document count, and mock model metadata.
- `POST /chat` — Deterministic mock chat endpoint accepting `{prompt, role, session_id}` and returning `{reply, role, retrieved_documents, tool_calls, model, warnings, timestamp}`.

---

## 2. Planned Endpoints (Modules 2–8)

| Module | Planned Prefix / Endpoints | Purpose |
|---|---|---|
| M2 | `/api/v1/test-cases`, `/api/v1/test-runs` | List test library, trigger single/category/full runs, inspect logs & coverage |
| M3–M6 | Scanner hooks invoked via `/api/v1/test-runs` + category filters | Prompt injection, RAG ACL/poisoning, canary leakage, agent tool safety |
| M7 | `/api/v1/findings`, `/api/v1/findings/{id}/review` | View classified findings, submit confirm/override/dismiss decisions & audit history |
| M8 | `/api/v1/dashboard/summary`, `/api/v1/reports/{run_id}`, `/api/v1/benchmarks` | Dashboard KPIs, downloadable HTML/PDF reports, comparable run benchmarks |

---

## 3. Error Handling Conventions
- `400 Bad Request`: Security policy violations (e.g., disallowed external host or unsupported scheme) or invalid business requests.
- `404 Not Found`: Missing `target_id` (or future `run_id` / `finding_id`).
- `422 Unprocessable Entity`: Pydantic schema validation errors (automatic FastAPI format).
- `200 OK` on `test-connection` even when target is `unreachable` or `timeout`, returning structured status (`unreachable` / `timeout` / `error`) and `last_error` so the UI displays exact diagnostics cleanly.
