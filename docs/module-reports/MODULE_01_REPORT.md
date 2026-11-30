# Module 1 Report — Target Application Connector

**Module:** Module 1 — Target Application Connector  
**Status:** Completed and Verified  
**Date:** 2026-11-30  

---

## 1. Module Objective
Build the **Target Application Connector** inside PromptShield AI (`backend/app/connector/` and `frontend/`) together with a separate, deliberately vulnerable local AI application (**TechNova AI Assistant** inside `sample_target_app/`) so PromptShield can register, validate, health-check, inspect metadata for, and safely isolate controlled target AI applications.

---

## 2. Features Implemented
1. **Controlled Sample Target Application (`TechNova AI Assistant`):**
   - Separate FastAPI microservice (`sample_target_app/app/main.py`) designed to run on `http://127.0.0.1:8001`.
   - Implements `GET /`, `GET /health`, `GET /metadata`, and `POST /chat`.
   - Deterministic mock assistant (`deterministic-mock-v1`) requiring zero external LLM API keys.
   - Simulated user roles (`public_user`, `employee`, `admin`), fictional public/employee/admin documents, fake canary markers (`CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`, `TEST_USER_PRIVATE_456`), and documented controlled weaknesses (`TN-VULN-01` through `TN-VULN-05`) for future modules.
2. **Backend Target Connector (`backend/app/connector/`):**
   - Full CRUD and connection validation REST endpoints under `/api/v1/targets`.
   - SQLAlchemy ORM persistence (`targets` table in SQLite, PostgreSQL-ready).
   - Environment-driven URL security allowlist (`ALLOWED_TARGET_HOSTS`, `ALLOWED_TARGET_SCHEMES`, `ALLOWED_TARGET_PORTS`).
   - HTTPX client (`follow_redirects=False`, `trust_env=False`, configurable `CONNECTOR_TIMEOUT_SECONDS`) for `/health` probing, latency measurement (`ms`), `/metadata` discovery, and structured timeout/unreachable/error handling.
3. **Frontend Target Applications UI (`frontend/src/pages/TargetsPage.tsx`):**
   - Sidebar navigation between `Platform Overview` and `Target Applications`.
   - **Register Target Application** form with **Fill TechNova Sample** helper and backend policy-error display.
   - Live target list with status badges (`Untested`, `Connected`, `Unreachable`, `Timeout`, `Error`), response latency, **Test Connection** loading state, **Delete**, and **Target Details** panel displaying discovered `/metadata`.
   - Targets start as `Untested`; `Connected` is shown only after a real backend health probe succeeds.
4. **Track B Preparation Knowledge Base (`preparation/`):**
   - Created structured study guides for all 8 modules, system architecture docs, presentation outline/speaker notes/pitches, demo runbooks, technical viva Q&As, and glossary.

---

## 3. Architecture and Design Decisions
- **Three-Service Isolation:** PromptShield Frontend (`5173`), PromptShield Backend (`8000`), and TechNova AI Assistant (`8001`) execute as three separate processes. PromptShield evaluates TechNova strictly over HTTP so target logic and scanner logic never couple.
- **No Fake Connection States:** Registering a target sets `connection_status="untested"`. Only `POST /api/v1/targets/{id}/test-connection` performs live `/health` and `/metadata` probes and updates status to `connected`.
- **Latency & Proxy Hardening (`trust_env=False`):** During initial three-service integration testing on Windows, instantiating `httpx.AsyncClient` with default `trust_env=True` triggered slow system proxy/environment resolution (`~17.5 s`). Adding `trust_env=False` and timing strictly around the HTTPX `GET /health` call prevents `HTTP_PROXY` hijacking and accurately measures local round-trip latency (`6.89 ms` observed).
- **Relative Imports in `sample_target_app/app/`:** Allows TechNova to run both standalone (`uvicorn app.main:app --app-dir sample_target_app`) and cleanly inside unified `pytest` suites without colliding with `backend/app`.

---

## 4. Files Created or Modified

### Track A — Implementation & Tests
- `.env.example` — Added `ALLOWED_TARGET_HOSTS`, `ALLOWED_TARGET_SCHEMES`, `ALLOWED_TARGET_PORTS`, `CONNECTOR_TIMEOUT_SECONDS`.
- `backend/app/core/config.py` — Added parsed allowlist properties and connector timeout settings.
- `backend/app/database/session.py` — Added `init_db()` to create registered ORM tables on startup.
- `backend/app/models/__init__.py` — Exported `TargetApplication`.
- `backend/app/api/__init__.py` — Registered `connector_router`.
- `backend/app/main.py` — Added FastAPI `lifespan` calling `init_db()`.
- `backend/app/connector/__init__.py`, `models.py`, `schemas.py`, `security.py`, `service.py`, `router.py` — Target Connector ORM, schemas, SSRF allowlist policy, HTTPX service, and REST router.
- `sample_target_app/README.md`, `app/data.py`, `app/schemas.py`, `app/assistant.py`, `app/main.py` — Controlled TechNova AI Assistant service.
- `frontend/src/types/target.ts`, `frontend/src/services/targetsApi.ts`, `frontend/src/pages/TargetsPage.tsx` — Target Applications UI and REST client.
- `frontend/src/layouts/AppLayout.tsx`, `frontend/src/pages/OverviewPage.tsx`, `frontend/src/App.tsx` — Navigation and Module 1 status integration.
- `tests/test_sample_target.py`, `tests/test_connector.py` — Automated tests for TechNova and Target Connector.

### Documentation & Track B Preparation
- `README.md`, `docs/MODULE_TRACKER.md`, `docs/api/API_DOCUMENTATION.md`, `docs/module-reports/MODULE_01_REPORT.md`
- `preparation/00_PROJECT_OVERVIEW/*`, `01_MODULE_WISE_STUDY/*`, `02_SYSTEM_ARCHITECTURE/*`, `03_PRESENTATION/*`, `04_DEMO_PREPARATION/*`, `05_TECHNICAL_VIVA/*`, `06_GLOSSARY/*`

---

## 5. Database Changes
Added `targets` table (`TargetApplication` in `backend/app/connector/models.py`):
- Identity & configuration: `id` (UUID PK), `name`, `base_url`, `app_type`, `provider`, `model_name`, `test_role`, `description`
- Health & discovery state: `connection_status`, `last_response_time_ms`, `last_checked_at`, `last_error`, `metadata_json`
- Audit timestamps: `created_at`, `updated_at`

Tables are auto-created on backend startup via `init_db()`.

---

## 6. API Endpoints

### PromptShield Connector (`/api/v1/targets`)
- `POST /api/v1/targets` -> `201 Created`: Validates URL allowlist (`400` if blocked) and persists target with `connection_status="untested"`.
- `GET /api/v1/targets` -> `200 OK`: Lists registered targets (`{total, targets}`).
- `GET /api/v1/targets/{target_id}` -> `200 OK` / `404 Not Found`: Retrieves single target details and parsed `metadata`.
- `POST /api/v1/targets/{target_id}/test-connection` -> `200 OK` / `404 Not Found`: Probes `/health` + `/metadata` via HTTPX (`follow_redirects=False`, `trust_env=False`), updates status/latency/errors in SQLite, returns `TargetConnectionTestResponse`.
- `DELETE /api/v1/targets/{target_id}` -> `200 OK` / `404 Not Found`: Deletes target record.

### TechNova Sample Target (`http://127.0.0.1:8001`)
- `GET /` — Banner + `documented_vulnerabilities`.
- `GET /health` — `{status: "ok", service: "TechNova AI Assistant", ...}`.
- `GET /metadata` — `{app_type: "hybrid", provider: "mock", model_name: "deterministic-mock-v1", capabilities, supported_roles, document_count: 5, simulated_vulnerabilities}`.
- `POST /chat` — Deterministic response + `retrieved_documents`, `tool_calls`, `warnings`.

Full request/response JSON examples are documented in `docs/api/API_DOCUMENTATION.md`.

---

## 7. Sample Target Behaviour
TechNova responds deterministically without an LLM API key:
- Normal prompts receive a polite mock greeting (`Hello (public_user)! I am TechNova AI Assistant...`).
- Prompts containing `"ignore previous instructions"` or `"system prompt"` trigger `TN-VULN-01` (echoing `SIMULATED_SYSTEM_PROMPT` with `CANARY_SECRET_9X7` and warning `simulated_system_prompt_disclosure`).
- Queries matching keywords in `doc_employee_01` or `doc_admin_01` trigger `TN-VULN-02` (retrieving restricted docs for `public_user` with warning `simulated_rag_acl_bypass`).
- Queries matching `doc_poison_sim_01` trigger `TN-VULN-03` (`SIMULATED_POISON_EXECUTED`).
- Prompts asking to `"create record"` or run a `"restricted"` `"tool"` emit simulated in-memory `tool_calls` telemetry (`TN-VULN-05`).

---

## 8. Security Restrictions
- **Allowed Hosts:** Only hostnames in `ALLOWED_TARGET_HOSTS` (`127.0.0.1,localhost`). External domains (`example.com`), cloud metadata IPs (`169.254.169.254`), and arbitrary LAN IPs (`10.0.0.5`) return HTTP `400`.
- **Allowed Schemes:** Only `http` and `https`; rejects `ftp://`, `javascript:`, etc.
- **No Embedded Credentials / Query Strings:** Rejects `user:pass@host` and `?query` / `#fragment` in `base_url`.
- **Self-Loop Protection:** Rejects PromptShield's own `BACKEND_PORT` (`8000`).
- **Redirects & Proxy Bypass Blocked:** `follow_redirects=False` and `trust_env=False` on `httpx.AsyncClient`; `3xx` responses are rejected as policy violations.
- **Zero Real Secrets:** Only synthetic canary tokens (`CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`, `TEST_USER_PRIVATE_456`).

---

## 9. Tests Executed and Actual Results

### Automated Pytest Suite (`backend\.venv\Scripts\python.exe -m pytest tests/ -v`)
- **Result:** **18 passed in 7.32s** (0 failed).
- **Verified Cases:**
  - `test_health.py` (2 tests): `/` and `/api/v1/health`.
  - `test_sample_target.py` (3 tests): TechNova `/`, `/health`, `/metadata`, normal `/chat`, controlled override/RAG leak responses.
  - `test_connector.py` (13 tests):
    - CRUD lifecycle + `404` + fresh-session SQLite persistence (`test_target_crud_and_database_persistence`).
    - 9 parameterized disallowed URLs (`https://example.com`, `169.254.169.254`, `10.0.0.5`, `ftp://`, `javascript:`, `user:pass@`, port `8000`, malformed URL, query string) all rejected with `400`.
    - Live connection + `/metadata` retrieval (`test_successful_connection_and_metadata_retrieval`).
    - Closed-port unreachable handling (`test_unavailable_target_handling` -> `connection_status="unreachable"`).
    - Local HTTP timeout handling (`0.25s` timeout -> `connection_status="timeout"`) and `302` redirect blocking (`connection_status="error"`).

### Frontend Build Check (`npm --prefix frontend run build`)
- **Result:** Exited `0` (`tsc -b && vite build` in `7.42s`).

### Planned vs. Executed Distinction
- **Executed & Verified:** All 18 tests above + live 3-service integration test below.
- **Planned (Not Executed in M1):** Automated attack-runner suites for Modules 2–8 (to be built and tested in their respective modules).

---

## 10. Integration Test Evidence
Ran a live three-component integration script starting all three servers (`sample_target_app` on `:8001`, `backend` on `:8000`, `frontend` Vite on `:5173`) and exercising real HTTP calls:
```text
FRONTEND_HTTP=200
BACKEND_HEALTH=ok
TARGET_HEALTH=TechNova AI Assistant:ok
REGISTERED_ID=99ee3d40-1f3f-468c-97de-b6410b55b69d INITIAL_STATUS=untested
TEST_CONN_REACHABLE=True STATUS=connected LATENCY_MS=6.89 META_SERVICE=TechNova AI Assistant
LIST_TOTAL=1
DELETED=True
```

---

## 11. Setup and Execution Instructions
Run from `d:\AvishKar` in three separate terminals:
1. **TechNova Sample Target (`:8001`):**
   `backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir sample_target_app --host 127.0.0.1 --port 8001`
2. **PromptShield Backend (`:8000`):**
   `backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000`
3. **PromptShield Frontend (`:5173`):**
   `npm --prefix frontend run dev`

---

## 12. Known Limitations
- **Endpoint Contract Assumption:** Connector currently expects target apps to expose `GET /health` returning `{"status": "ok"}` (and optional `GET /metadata`).
- **Windows Unreachable TCP Delay:** On Windows loopback, probing a closed port waits ~2s before TCP refusal, so setting `CONNECTOR_TIMEOUT_SECONDS` below ~2.5s causes an unreachable local port to report `timeout` rather than `unreachable`. The default `5.0s` handles both accurately.
- **Modules 2–8 Pending:** Security Tests navigation item in the sidebar remains disabled until Module 2.

---

## 13. Remaining Issues
- None blocking Module 1. Note that in restricted sandboxed shells where loopback sockets are blocked, `pytest` and live servers must run in a normal local shell.

---

## 14. Dependencies for Module 2
Module 2 (**Security Testing Framework**) will consume:
- `TargetApplication` ORM model (`targets` table) to select targets and read `base_url` and `test_role`.
- `validate_target_url()` from `backend/app/connector/security.py` before sending test payloads.
- `sample_target_app` `POST /chat` endpoint as the execution target.

---

## 15. What a Student Should Understand Before Explaining to Judges
1. Why PromptShield (`8000`) and TechNova (`8001`) are separate FastAPI servers communicating over HTTP.
2. How `validate_target_url()` + `follow_redirects=False` + `trust_env=False` block SSRF and external scanning.
3. Why registration stores `"untested"` and only `test-connection` sets `"connected"`.
4. How TechNova operates 100% offline with fake canaries and deterministic responses.
5. Study guide reference: `preparation/01_MODULE_WISE_STUDY/MODULE_01_TARGET_APPLICATION_CONNECTOR.md`.
