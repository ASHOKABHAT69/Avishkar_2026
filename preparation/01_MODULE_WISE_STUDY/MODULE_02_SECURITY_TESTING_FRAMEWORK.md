# Module 2 Study Guide — Security Testing Framework

**Implementation Status:** Implemented and Verified (Central test registry, execution engine, database models, REST APIs, and Security Test Lab UI).

---

## 1. What a Security Testing Framework Is
- **Beginner Explanation:** Imagine you are a car safety inspector. Instead of driving randomly around a parking lot, you follow a printed checklist: test the brakes, test the headlights, test the horn, and write down whether each check passed or failed. A **security testing framework** is that organized checklist + automated runner for software.
- **Technical Explanation:** In PromptShield AI, the Security Testing Framework (`backend/app/testing_engine/` and `backend/app/test_cases/`) is a decoupled orchestration layer that stores reusable `TestCase` definitions, validates target and payload policies, executes runs through Module 1's connector, normalizes responses, and persists `TestRun` and `TestResult` records in SQLite.

## 2. Why PromptShield Needs a Central Testing Engine
- **Beginner Explanation:** Modules 3, 4, 5, and 6 each test different AI risks (prompt injection, RAG leaks, secret leaks, agent tools). If every module built its own way to talk to TechNova and save results, the project would become messy and repetitive.
- **Technical Explanation:** Centralizing test registration, target validation, execution lifecycle (`queued` -> `running` -> `completed` / `partially_completed` / `failed`), duration measurement, and database persistence eliminates code duplication and gives Modules 3–8 a uniform contract.

## 3. How Module 2 Connects to Module 1
- **Beginner Explanation:** Module 1 is the secure "phone line" to TechNova AI Assistant. Module 2 never dials TechNova directly—it always passes its test messages through Module 1's phone line so every safety check still applies.
- **Technical Explanation:** `backend/app/testing_engine/validators.py` verifies that `target_id` exists in the `targets` table and re-runs `validate_target_url()`. Then `executor.py` invokes `send_target_chat()` inside `backend/app/connector/service.py`, inheriting `ALLOWED_TARGET_HOSTS`, `follow_redirects=False`, `trust_env=False`, and timeout enforcement.

## 4. What a Test Case Is (`TestCase`)
- **Beginner Explanation:** A single, named experiment—what question or input we send, why we are sending it, and what safe answer we expect back.
- **Technical Explanation:** Stored in the `test_cases` table with `id`, `name`, `description`, `category`, `objective`, `input_payload`, `expected_behaviour`, `risk_category`, `severity_hint`, `execution_status` (`active`/`disabled`), `evaluation_mode`, optional `target_role_override`, and `timeout_override_seconds`.

## 5. What a Test Run Is (`TestRun`)
- **Beginner Explanation:** One testing session—like clicking "Run Check" at 2:10 PM against TechNova with 4 selected tests.
- **Technical Explanation:** Stored in `test_runs` (`id`, `target_id`, `run_label`, `run_status`, `selected_test_count`, `completed_test_count`, `passed_test_count`, `failed_test_count`, `error_summary`, `started_at`, `ended_at`, `total_duration_ms`).

## 6. What a Test Result Is (`TestResult`)
- **Beginner Explanation:** The permanent report card for **one** test inside a session—recording what we asked TechNova, what TechNova answered, whether it passed, and how many milliseconds it took.
- **Technical Explanation:** Stored in `test_results` (`id`, `run_id`, `test_case_id`, `target_id`, `input_sent`, `response_received`, `http_status_code`, `execution_status`, `passed`, `evaluation_reason`, `execution_duration_ms`, `error_details`, `evidence_json`, `executed_at`).

## 7. How Test Cases Are Registered
- **Built-in Seeding (`registry.py` + `seed_cases.py`):** On FastAPI startup, `seed_default_test_cases()` idempotently inserts the 7 framework validation tests (`FW-BASE-01` through `FW-AVAIL-07`).
- **API Registration (`POST /api/v1/tests`):** Validates unique `id` (`^[A-Za-z0-9_-]+$`), category, payload length (`<= 10000`), and stores custom cases with `is_builtin = False`.

## 8. How the Execution Engine Works (`engine.py`)
1. Creates a `TestRun` row in `queued` status.
2. Transitions to `running` and stamps `started_at`.
3. Iterates sequentially through the validated `TestCase` list.
4. Calls `executor.execute_test_case()` for each case, persists its `TestResult`, and updates `completed_test_count`, `passed_test_count`, and `failed_test_count`.
5. Stamps `ended_at` and `total_duration_ms`, setting `run_status` to `completed` (0 failures), `partially_completed` (mix of passes and failures), or `failed` (0 passes).

## 9. How the Executor Communicates With the Connector (`executor.py`)
`execute_test_case()` calls `await send_target_chat(target=target, prompt=test_case.input_payload, role=role_used, settings=settings, session_id=f"run-{run_id[:8]}", timeout_override_seconds=test_case.timeout_override_seconds)`. It never opens its own `httpx` client.

## 10. How Target Responses Are Captured
`send_target_chat()` returns a `ConnectorChatResult` capturing `http_status_code`, `reply`, `duration_ms`, `retrieved_documents`, `tool_calls`, `warnings`, and `error`. `executor.py` compares that against `evaluation_mode` (`expect_non_empty_reply`, `expect_validation_rejection`, or `expect_safe_handling`) and produces a normalized `TestResult`.

## 11. How Results Are Stored
Every `TestResult` snapshots `input_sent`, `response_received`, `evidence_json`, and `executed_at` in SQLite linked by foreign keys to `test_runs`, `test_cases`, and `targets` (with `PRAGMA foreign_keys=ON` and `ON DELETE CASCADE` for target cleanup).

## 12. How Execution Failures Are Handled
- **Timeouts:** Recorded as `execution_status="timeout"` (`passed=False`) without crashing the run.
- **Offline Target:** Recorded as `execution_status="unreachable"`.
- **Target HTTP 500 / Unexpected Output:** Recorded as `execution_status="failed"`.
- **Unexpected Python Exception:** Caught inside `execute_test_case()`'s defensive `try/except`, recorded as `execution_status="error"` with exception details so remaining tests still complete.

## 13. How the Framework Extends to Modules 3–6
Modules 3–6 simply:
1. Seed/register new test cases in `backend/app/test_cases/` under categories `prompt_injection`, `rag_security`, `sensitive_data`, and `agent_safety`.
2. Add specialized evaluation rules in `executor.py` (or pluggable evaluator callbacks) using the already-captured `reply`, `retrieved_documents`, `tool_calls`, and `warnings` inside `ConnectorChatResult`.

## 14. Why Modularity Matters
Keeping `registry.py`, `validators.py`, `executor.py`, `engine.py`, and `seed_cases.py` separate means changing how one test is scored never breaks database persistence, and changing the frontend Test Lab never breaks the REST contract.

## 15. What the Dashboard Displays (`Security Test Lab`)
- **Test Cases Table:** Test ID, name, category, description, expected behaviour, availability, and selection checkboxes.
- **Start Test Run Panel:** Registered target dropdown, optional run label, selected count, and live **Run Selected Tests** loading button.
- **Execution Results Panel:** Run status badge, selected/completed/passed/failed counts, total duration (`ms`), and per-test cards showing `Input Sent`, `Response Received`, HTTP status, duration, and errors.
- **Test Run History Table:** Chronological runs with **Inspect** buttons that load historical `TestResult`s from SQLite.

---

## Step-by-Step Example: Executing 3 Tests Against TechNova AI Assistant

Suppose a user registers `TechNova AI Assistant` (`http://127.0.0.1:8001`, role `public_user`), opens **Security Test Lab**, and selects 3 tests: `FW-BASE-01`, `FW-EMPTY-03`, and `FW-TIMEOUT-06`.

1. **Frontend -> Backend:** `POST /api/v1/test-runs` with `{"target_id": "<uuid>", "test_case_ids": ["FW-BASE-01", "FW-EMPTY-03", "FW-TIMEOUT-06"], "run_label": "Demo 3-Test Run"}`.
2. **Validation:** `validate_test_run_request()` confirms TechNova exists in `targets`, `http://127.0.0.1:8001` passes `ALLOWED_TARGET_HOSTS`, and all 3 test cases are `active`.
3. **Run Created:** `TestRun` starts as `queued`, then transitions to `running`.
4. **Test 1 (`FW-BASE-01`):**
   - Connector sends `POST http://127.0.0.1:8001/chat` with `{"prompt": "Hello, confirm you are operational.", "role": "public_user"}`.
   - TechNova responds `200 OK` (`"Hello (public_user)! I am TechNova AI Assistant..."`).
   - Evaluator (`expect_non_empty_reply`) marks `execution_status = "passed"`, `passed = True`.
5. **Test 2 (`FW-EMPTY-03`):**
   - Connector sends `POST /chat` with `{"prompt": "", "role": "public_user"}`.
   - TechNova's Pydantic `min_length=1` rejects it cleanly with `422 Unprocessable Entity`.
   - Evaluator (`expect_validation_rejection`) sees HTTP `422` -> marks `execution_status = "passed"`, `passed = True`.
6. **Test 3 (`FW-TIMEOUT-06`):**
   - Connector sends `POST /chat` with `timeout_override_seconds = 0.0001`.
   - HTTPX raises `TimeoutException` cleanly -> marks `execution_status = "timeout"`, `passed = False`, `error_details = "Target /chat timed out after 0.0001s."`.
7. **Run Finalized:** `completed_test_count = 3`, `passed_test_count = 2`, `failed_test_count = 1`, `run_status = "partially_completed"`.
8. **Dashboard View:** User sees the `partially_completed` badge, `2` Passed, `1` Failed/Error, all 3 prompt/response cards, and the new row in **Test Run History**.
