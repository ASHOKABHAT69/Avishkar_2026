# Technical Viva Questions — Module 2 (Security Testing Framework)

26 targeted questions and answers anchored directly to PromptShield AI's Module 2 implementation.

---

## Beginner Level

### Q1. What is a security testing framework?
**Answer:** It is a structured engine that stores reusable test definitions, executes them consistently against a target application, checks responses against expected behavior, and saves results with timestamps and evidence.

### Q2. What is a test case in PromptShield AI?
**Answer:** A `TestCase` (stored in `test_cases`) is one defined check containing a unique ID (like `FW-BASE-01`), category, objective, `input_payload`, `expected_behaviour`, and `evaluation_mode`.

### Q3. What is a test run?
**Answer:** A `TestRun` (`test_runs` table) represents one execution session against a chosen target application with one or more selected test cases, tracking overall status (`completed`, `partially_completed`, `failed`), counts, and duration.

### Q4. Why do we need an executor (`executor.py`) separate from the engine (`engine.py`)?
**Answer:** `engine.py` manages the overall run lifecycle and totals, while `executor.py` focuses on running one single test case safely and normalizing its output. Separating them keeps each file small and easy to extend.

### Q5. What is the role of Module 1's connector inside Module 2?
**Answer:** `executor.py` sends every `/chat` request through `send_target_chat()` in `backend/app/connector/service.py`. Module 2 never creates its own HTTP client, so Module 1's host allowlist and redirect protections always apply.

### Q6. Why didn't you include full prompt-injection or RAG attacks in Module 2?
**Answer:** Following our modular roadmap, Module 2 builds and proves the reusable framework first using deterministic validation tests (`FW-BASE-01`..`FW-AVAIL-07`). Modules 3–6 will plug specialized security suites into this engine cleanly.

### Q7. What does `Security Test Lab` show in the frontend?
**Answer:** It has four parts: the registered test case catalog, the Start Test Run form, the detailed Execution Results panel (with raw input/response evidence), and the persistent Test Run History table.

---

## Intermediate Level

### Q8. How does the framework communicate with TechNova AI Assistant?
**Answer:** `executor.py` calls `connector.service.send_target_chat()`, which re-validates TechNova's URL (`http://127.0.0.1:8001`) and sends an async `HTTPX POST /chat` request with `follow_redirects=False` and `trust_env=False`.

### Q9. How are results persisted in the database?
**Answer:** `engine.py` writes a `TestRun` row and appends one `TestResult` row per executed test case into SQLite via SQLAlchemy (`test_runs` and `test_results` tables), linked by foreign keys with `PRAGMA foreign_keys=ON`.

### Q10. How are HTTP timeouts handled?
**Answer:** `send_target_chat()` catches `httpx.TimeoutException` and returns `status="timeout"`. `executor.py` saves a `TestResult` with `execution_status="timeout"`, `passed=False`, and the timeout message—without crashing the run or backend.

### Q11. What is partial execution (`partially_completed`)?
**Answer:** If a run executes multiple tests and at least one passes while at least one fails, times out, or errors (for example running `FW-BASE-01` alongside `FW-TIMEOUT-06`), `engine.py` marks the `TestRun` as `partially_completed`.

### Q12. How do we avoid duplicate test cases?
**Answer:** In `test_cases`, `id` is the primary key. `seed_default_test_cases()` checks existing IDs before inserting, `register_test_case()` returns HTTP `409 Conflict` on duplicate IDs, and `TestRunCreate` deduplicates `test_case_ids` in the request.

### Q13. Why is modular architecture important for this framework?
**Answer:** Because `test_cases/seed_cases.py`, `registry.py`, `validators.py`, `executor.py`, and `engine.py` have distinct responsibilities, adding Module 3 (Prompt Injection) or Module 4 (RAG Scanner) requires zero rewrites to `TestRun` persistence or Module 1's connector.

### Q14. Why does `FW-EMPTY-03` pass when TechNova returns HTTP `422`?
**Answer:** Its `evaluation_mode` is `expect_validation_rejection`. Sending an empty prompt should be rejected cleanly by input validation (`400` or `422`) rather than returning `200` or crashing with `500`.

### Q15. How do you prevent a disabled test case from being executed?
**Answer:** `validate_test_run_request()` checks `case.execution_status == "active"` for every selected test ID and raises `TestingValidationError` (HTTP `400`) if any disabled test is requested.

### Q16. What happens if someone deletes a registered target that has historical test runs?
**Answer:** `TestRun.target_id` and `TestResult.target_id` use `ForeignKey("targets.id", ondelete="CASCADE")`, and SQLite runs `PRAGMA foreign_keys=ON` on connect—so deleting the target cleanly cascades and prevents orphaned records.

---

## Advanced Level

### Q17. How would the framework support parallel test execution in the future?
**Answer:** `engine.py` could replace the sequential `for` loop with `asyncio.gather()` bounded by an `asyncio.Semaphore` (e.g., max 5 concurrent target calls), while migrating SQLite to PostgreSQL so concurrent result writes don't hit SQLite write-lock contention.

### Q18. How would you handle thousands of test cases without timing out the HTTP request from the browser?
**Answer:** Right now `TestRun` already models `queued` and `running` statuses. To scale to thousands of tests, `POST /api/v1/test-runs` would return `202 Accepted` immediately with `run_status="queued"` and push the job to a background worker (e.g., Celery/ARQ with Redis), while the frontend polls `GET /api/v1/test-runs/{run_id}`.

### Q19. How do you ensure reproducibility of test runs?
**Answer:** Three ways: (1) TechNova runs with a deterministic mock provider (`deterministic-mock-v1`), (2) `TestResult` snapshots the exact `input_sent` and `role_used`, and (3) `TestRun` runs sequentially with recorded timestamps and `run_label`s.

### Q20. How would you implement safe retries without hiding real bugs?
**Answer:** Only transient network/503 transport errors would use bounded exponential backoff (e.g., max 2 retries inside `send_target_chat` when `retry_on_network_error=True`), while `4xx`, `500`, and security evaluation failures must never be retried silently—and retry counts should be logged in `evidence_json`.

### Q21. How do you prevent arbitrary target execution even if the database were tampered with?
**Answer:** `validate_test_run_request()` re-runs `validate_target_url(target.base_url, settings)` before starting a run, AND `send_target_chat()` re-validates `target.base_url` on every single `/chat` call—enforcing defense-in-depth.

### Q22. How will Modules 3–6 extend the framework without modifying `engine.py`?
**Answer:** Future modules register new `TestCase` definitions under categories (`prompt_injection`, `rag_security`, `sensitive_data`, `agent_safety`) with new `evaluation_mode` values (e.g., `detect_canary_leak`, `check_rag_acl`). `_evaluate_connector_result()` in `executor.py` can dispatch to category/mode evaluators using `ConnectorChatResult.reply`, `retrieved_documents`, `tool_calls`, and `warnings`.

### Q23. Why does `TestResult` store `evidence_json` alongside `response_received`?
**Answer:** Simple chatbots only return text, but TechNova (and future RAG/Agent targets) also return structured `retrieved_documents`, `tool_calls`, and `warnings`. Capturing them now in `evidence_json` makes Modules 4, 6, and 7 plug in smoothly.

### Q24. Why did you choose awaited async execution in `POST /api/v1/test-runs` for Module 2 instead of `BackgroundTasks`?
**Answer:** Because SQLite has a single-writer lock and short 7-test runs finish in ~1 second. Request-scoped `await` avoids SQLite locking races and ensures the UI immediately receives real completed results without fabricated progress bars.

### Q25. How do you protect the backend against oversized payloads or massive test-run requests?
**Answer:** `TestCaseCreate.input_payload` is capped at `10,000` characters and `TestRunCreate.test_case_ids` is capped at `50` unique tests per run in Pydantic schemas, preventing memory or request-flood abuse.

### Q26. Why did you keep `backend/app/testing_engine/` instead of creating `backend/app/testing/`?
**Answer:** During project initialization, `backend/app/testing_engine/` and `backend/app/test_cases/` were established as the modular layout. Keeping those package names avoided breaking established project conventions while housing all required components (`models.py`, `schemas.py`, `validators.py`, `registry.py`, `executor.py`, `engine.py`, `services.py`, `routes.py`).
