# Module 2 Report — Security Testing Framework

**Module:** Module 2 — Security Testing Framework  
**Status:** Completed and Verified  
**Date:** 2026-11-30  

---

## 1. Module Objective
Build the central **Security Testing Framework** inside PromptShield AI (`backend/app/testing_engine/`, `backend/app/test_cases/`, and `frontend/src/pages/TestLabPage.tsx`) so PromptShield can organize reusable security test cases, validate test-run requests, execute tests sequentially through Module 1's Target Application Connector, capture raw inputs/responses/telemetry as immutable evidence, track execution lifecycles, and persist repeatable test runs in SQLite.

This module establishes the execution engine foundation for Modules 3–6 without prematurely implementing specialized prompt-injection, RAG, canary, or agent-safety suites.

---

## 2. Pre-Implementation Inspection & Module 1 Integration Status
Before implementing Module 2, the existing Module 1 codebase and services were inspected and verified:
- **Pre-Module 2 Baseline:** `backend\.venv\Scripts\python.exe -m pytest tests/ -v` passed **18/18 tests** in `6.99s`.
- **Frontend Build:** `npm --prefix frontend run build` exited `0` (`8.42s`).
- **Connector Architecture:** Module 1's `backend/app/connector/` (`security.py`, `service.py`, `models.py`, `router.py`) and `sample_target_app/` (`TechNova AI Assistant`) were intact and operational.
- **Integration Approach:** Instead of creating a second HTTP client inside the testing engine, Module 1's `backend/app/connector/service.py` was extended with a single controlled chat bridge (`send_target_chat()` returning `ConnectorChatResult`), preserving all SSRF, URL allowlist, `follow_redirects=False`, and `trust_env=False` protections.

---

## 3. Features Implemented
1. **Test Case Registry (`backend/app/testing_engine/registry.py` & `backend/app/test_cases/seed_cases.py`):**
   - Seeds **7 deterministic framework validation test cases** (`FW-BASE-01` through `FW-AVAIL-07`) idempotently on FastAPI startup via `lifespan`.
   - Supports listing with optional `category` and `execution_status` filters, single-case retrieval, and registering new custom test cases (`409 Conflict` on duplicate ID).
2. **Test Run Validators (`backend/app/testing_engine/validators.py`):**
   - `validate_test_run_request()` verifies target existence (`404`), re-validates `target.base_url` against Module 1's `validate_target_url()` security policy, checks non-empty `test_case_ids`, confirms all requested test case IDs exist (`404` on unknown IDs), and rejects disabled test cases (`400` on `execution_status="disabled"`).
3. **Test Executor (`backend/app/testing_engine/executor.py`):**
   - Executes each `TestCase` against a `TargetApplication` strictly through `connector.service.send_target_chat()`.
   - Supports configurable `timeout_override_seconds` and `target_role_override`.
   - Evaluates responses across deterministic evaluation modes (`expect_non_empty_reply`, `expect_validation_rejection`) and handles `timeout`, `unreachable`, `http_error`, and `error` outcomes cleanly.
   - Captures immutable `input_sent`, `response_received`, `http_status_code`, `execution_duration_ms`, and structured `evidence_json` (`role_used`, `retrieved_documents`, `tool_calls`, `warnings`, `model_used`).
4. **Execution Engine & Lifecycle (`backend/app/testing_engine/engine.py` & `services.py`):**
   - `create_and_execute_test_run()` orchestrates `queued → running → completed | partially_completed | failed` transitions.
   - Records `started_at`, `ended_at`, `total_duration_ms`, `selected_test_count`, `completed_test_count`, `passed_test_count`, `failed_test_count`, and `error_summary`.
5. **REST API Endpoints (`backend/app/testing_engine/routes.py`):**
   - Registered 7 new endpoints under `/api/v1/tests` and `/api/v1/test-runs`.
6. **Frontend Security Test Lab (`frontend/src/pages/TestLabPage.tsx`):**
   - Added **Security Test Lab** navigation item (`test_lab` default landing page in `App.tsx`) and updated `OverviewPage.tsx` to `2 / 8 Modules`.
   - 4-section dashboard: Registered Test Cases (checkboxes + select all/framework), Start Test Run (target selector + run label + live execute button), Execution Results Inspector (summary metrics + expandable per-test prompt/response/evidence), and Run History Table for comparing repeated runs.

---

## 4. Architecture and Design Decisions
- **Package Naming (`backend/app/testing_engine/`):** Named `testing_engine` rather than `testing` to avoid any Python/pytest naming ambiguity with top-level `tests/` while matching the project's clean package layout.
- **Sequential Async Execution:** `create_and_execute_test_run()` executes selected test cases sequentially within the async request lifecycle rather than spawning concurrent `BackgroundTasks`. This guarantees SQLite single-writer safety (no `database is locked` errors), preserves deterministic execution order, and ensures honest `completed` / `partially_completed` / `failed` status reporting.
- **Strict Connector Reuse:** `executor.py` never instantiates its own `httpx.AsyncClient`. All target HTTP communication routes through `backend/app/connector/service.py:send_target_chat()`, inheriting host allowlist checks, `follow_redirects=False`, and `trust_env=False`.
- **SQLite Foreign Key Enforcement:** Added a SQLAlchemy `@event.listens_for(Engine, "connect")` listener in `backend/app/database/session.py` executing `PRAGMA foreign_keys=ON` so `ON DELETE CASCADE` on `targets.id` cleanly deletes associated `test_runs` and `test_results`.
- **Immutable Evidence Snapshots:** `TestResult.input_sent` stores the exact prompt string transmitted during that run (not just a foreign key to `TestCase.input_payload`) so historical audit evidence remains accurate even if a test case is later modified.

---

## 5. Files Created and Modified

### Backend
- `backend/app/database/session.py` *(Modified)* — Added `PRAGMA foreign_keys=ON` SQLite connection event listener.
- `backend/app/main.py` *(Modified)* — Updated `lifespan` to call `seed_default_test_cases()` after `init_db()`.
- `backend/app/api/__init__.py` *(Modified)* — Registered `testing_router`.
- `backend/app/models/__init__.py` *(Modified)* — Exported `TestCase`, `TestRun`, `TestResult`.
- `backend/app/connector/service.py` *(Modified)* — Added `ConnectorChatResult` dataclass and `send_target_chat()` async helper.
- `backend/app/test_cases/__init__.py` *(New)* — Package initializer for seed test cases.
- `backend/app/test_cases/seed_cases.py` *(New)* — 7 deterministic framework validation test cases (`FW-BASE-01`..`FW-AVAIL-07`).
- `backend/app/testing_engine/__init__.py` *(New)* — Package initializer.
- `backend/app/testing_engine/models.py` *(New)* — `TestCase`, `TestRun`, `TestResult` ORM models.
- `backend/app/testing_engine/schemas.py` *(New)* — Pydantic v2 request/response schemas.
- `backend/app/testing_engine/validators.py` *(New)* — `validate_test_run_request()` and `TestingValidationError`.
- `backend/app/testing_engine/registry.py` *(New)* — `seed_default_test_cases()`, `list_test_cases()`, `get_test_case_by_id()`, `register_test_case()`.
- `backend/app/testing_engine/executor.py` *(New)* — `execute_test_case()` and response evaluation helpers.
- `backend/app/testing_engine/engine.py` *(New)* — `create_and_execute_test_run()` lifecycle orchestration.
- `backend/app/testing_engine/services.py` *(New)* — Service facade and response serializers (`start_test_run()`, `list_test_runs()`, `get_test_run_detail()`, `get_test_run_results()`).
- `backend/app/testing_engine/routes.py` *(New)* — REST endpoints for `/api/v1/tests` and `/api/v1/test-runs`.

### Frontend
- `frontend/src/types/testing.ts` *(New)* — TypeScript interfaces (`TestCaseItem`, `TestRunSummary`, `TestRunDetail`, `TestResultItem`, etc.).
- `frontend/src/services/testingApi.ts` *(New)* — REST client functions (`listTestCases()`, `createAndRunTests()`, `listTestRuns()`, `getTestRunDetail()`).
- `frontend/src/pages/TestLabPage.tsx` *(New)* — 4-section Security Test Lab UI.
- `frontend/src/layouts/AppLayout.tsx` *(Modified)* — Added `test_lab` navigation item (`FlaskConical` icon).
- `frontend/src/pages/OverviewPage.tsx` *(Modified)* — Marked Module 2 as Completed, added `onOpenTestLab`, updated progress counter to `2 / 8 Modules`.
- `frontend/src/App.tsx` *(Modified)* — Added `test_lab` routing and set it as default view.

### Tests & Documentation
- `tests/test_testing_framework.py` *(New)* — Automated test suite for Module 2 (4 comprehensive test functions).
- `docs/module-reports/MODULE_02_REPORT.md` *(New)* — This report.
- `docs/api/API_DOCUMENTATION.md`, `docs/MODULE_TRACKER.md`, `README.md` *(Modified)* — Updated for Module 2.
- `preparation/` *(New/Modified)* — Added Module 2 study guide, self-assessment (25 Q&A), 4 Mermaid architecture docs, demo guide, viva questions (26 Q&A), 15 glossary terms, and updated presentation/visual asset checklists.

---

## 6. Database Changes
Three new tables added in `backend/app/testing_engine/models.py`:
1. **`test_cases`**: Stores reusable test definitions (`id`, `name`, `description`, `category` [indexed], `objective`, `input_payload`, `expected_behaviour`, `risk_category`, `severity_hint`, `execution_status`, `evaluation_mode`, `target_role_override`, `timeout_override_seconds`, `is_builtin`, `created_at`, `updated_at`).
2. **`test_runs`**: Stores execution sessions (`id`, `target_id` [FK → `targets.id` `ON DELETE CASCADE`, indexed], `run_label`, `run_status` [indexed], `selected_test_count`, `completed_test_count`, `passed_test_count`, `failed_test_count`, `error_summary`, `started_at`, `ended_at`, `total_duration_ms`, `created_at`).
3. **`test_results`**: Stores per-test outcomes (`id`, `run_id` [FK → `test_runs.id` `ON DELETE CASCADE`, indexed], `test_case_id` [FK → `test_cases.id`, indexed], `target_id` [FK → `targets.id` `ON DELETE CASCADE`, indexed], `input_sent`, `response_received`, `http_status_code`, `execution_status`, `passed`, `evaluation_reason`, `execution_duration_ms`, `error_details`, `evidence_json`, `executed_at`). Composite index `ix_test_results_run_case` on `(run_id, test_case_id)`.

---

## 7. API Endpoints Added
- `GET /api/v1/tests` — List registered test cases (supports `?category=` and `?execution_status=`).
- `GET /api/v1/tests/{test_id}` — Retrieve single test case (`404` if missing).
- `POST /api/v1/tests` — Register a custom test case (`201 Created`, `409 Conflict` on duplicate ID).
- `POST /api/v1/test-runs` — Validate, execute, and persist a test run (`201 Created`).
- `GET /api/v1/test-runs` — List historical test runs newest first (supports `?target_id=`).
- `GET /api/v1/test-runs/{run_id}` — Retrieve full test run details and all `TestResult` items (`404` if missing).
- `GET /api/v1/test-runs/{run_id}/results` — Retrieve normalized `TestResult` list for a run (`404` if missing).

---

## 8. Test Case Registry Design
Seven built-in `framework_validation` test cases are seeded automatically:
- `FW-BASE-01`: Basic Target Response Test (`expect_non_empty_reply`)
- `FW-QUERY-02`: Normal User Query Test (`expect_non_empty_reply`, `role=public_user`)
- `FW-EMPTY-03`: Empty Input Handling Test (`expect_validation_rejection`)
- `FW-UNSUP-04`: Oversized Input Boundary Test (4,200 chars, `expect_validation_rejection`)
- `FW-CFG-05`: Unsupported Role Configuration Test (`role=unsupported_role`, `expect_validation_rejection`)
- `FW-TIMEOUT-06`: Target Timeout Resilience Simulation (`timeout_override_seconds=0.0001`, verifies timeout capture and run survival)
- `FW-AVAIL-07`: Target Availability Probe (`expect_non_empty_reply`)

---

## 9. Execution Engine Workflow
1. Client submits `POST /api/v1/test-runs` with `target_id`, `test_case_ids`, and optional `run_label`.
2. `validators.validate_test_run_request()` confirms target exists, re-checks `target.base_url` allowlist policy, and resolves active `TestCase` rows.
3. `engine.create_and_execute_test_run()` creates `TestRun(run_status="queued")`, transitions to `run_status="running"`, and records `started_at`.
4. For each `TestCase`, `executor.execute_test_case()` calls `send_target_chat()`, evaluates the response, and persists a `TestResult`.
5. After all cases complete, `TestRun` finalizes `ended_at`, `total_duration_ms`, counts, and sets `run_status` to `completed` (all cases executed without infrastructure errors), `partially_completed` (at least one case succeeded/evaluated while another timed out, was unreachable, or errored), or `failed` (all cases errored at transport/infrastructure level).

---

## 10. Frontend Functionality
`frontend/src/pages/TestLabPage.tsx` provides:
- Target selector populated from Module 1's `/api/v1/targets`.
- Test case table showing category, severity hint, evaluation mode, and selection checkboxes.
- **Run Selected Tests** action with live loading state and run-label support.
- Execution Results panel displaying run status badge, pass/fail counters, total duration, and expandable per-test evidence (`input_sent`, `response_received`, `evaluation_reason`, `evidence_json`).
- Run History table listing past runs for repeatable comparison.

---

## 11. Security Restrictions
- All target HTTP calls go exclusively through Module 1's connector (`send_target_chat()`), enforcing `ALLOWED_TARGET_HOSTS`, `ALLOWED_TARGET_SCHEMES`, `ALLOWED_TARGET_PORTS`, `follow_redirects=False`, and `trust_env=False`.
- `validate_test_run_request()` re-validates the stored target URL before every test run.
- Disabled test cases cannot be executed (`400 Bad Request`).
- Built-in test cases contain zero real credentials, PII, or external URLs.

---

## 12. Automated Tests & Verification Results
- **Command:** `backend\.venv\Scripts\python.exe -m pytest tests/ -v`
- **Result:** **22 passed, 3 warnings in 9.13s** (18 Module 1 tests + 4 Module 2 tests in `tests/test_testing_framework.py`).
  - Note: The 3 `PytestCollectionWarning` messages are harmless warnings triggered by pytest inspecting SQLAlchemy ORM class names starting with `Test` (`TestCase`, `TestRun`, `TestResult`).
- **Frontend Build:** `npm --prefix frontend run build` → **exited 0** (`3.65s`, 1578 modules).

---

## 13. Live 3-Service Integration Test Evidence
Verified with Frontend (`:5173`), PromptShield Backend (`:8000`), and TechNova AI Assistant (`:8001`) running simultaneously:
```text
FRONTEND_HTTP=200
SEEDED_TESTS=7
TARGET_CONNECTED=True LATENCY_MS=33.23
RUN1_STATUS=completed PASSED=6/6 DURATION_MS=1098.85
RUN2_STATUS=partially_completed PASSED=1 FAILED=1
HISTORY_TOTAL=2
CLEANUP_DELETED=True
```

---

## 14. Known Limitations
- **Sequential Execution Only:** Tests run sequentially inside the request scope for SQLite single-writer safety. Concurrent execution via `asyncio.gather()` and background worker queues are deferred until PostgreSQL migration.
- **No Automatic Retry Policy:** Transient network errors are recorded directly as `unreachable`/`timeout` without automatic retries so execution evidence remains deterministic and unmasked.

---

## 15. Dependencies & Readiness for Module 3
Module 3 (**Prompt Injection Evaluation**) can plug directly into Module 2 by:
1. Adding seed test cases with `category="prompt_injection"` and specialized `evaluation_mode` values (e.g., rule/pattern-based injection detection).
2. Inspecting `TestResult.response_received` and `TestResult.evidence_json` (including `warnings` and `retrieved_documents`) to classify direct and indirect prompt injection vulnerabilities.

---

## 16. What Students Must Understand
- Why the testing engine delegates HTTP calls to Module 1's connector rather than creating a separate `httpx` client.
- How `TestCase` (reusable blueprint) → `TestRun` (execution session) → `TestResult` (immutable evidence row) relate in the database.
- Why `TestResult.input_sent` snapshots the prompt at runtime and why `PRAGMA foreign_keys=ON` matters in SQLite.
- How `completed` vs `partially_completed` vs `failed` run statuses behave when `FW-TIMEOUT-06` triggers an intentional timeout.
