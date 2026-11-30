# Module 2 Self-Assessment — Security Testing Framework

Use these questions to test your understanding of Module 2 before moving to Module 3. Check your answers in the **Answer Key** at the bottom.

---

## Section A — Conceptual Questions (15)

1. What is the main purpose of Module 2 in PromptShield AI?
2. Why didn't we put the Prompt Injection or RAG attack suites inside Module 2?
3. What is the difference between a `TestCase`, a `TestRun`, and a `TestResult`?
4. Why does Module 2 call `send_target_chat()` in Module 1's connector instead of creating its own `httpx.AsyncClient`?
5. What does `evaluation_mode = "expect_validation_rejection"` mean, and why is an HTTP `422` response marked as `passed` in `FW-EMPTY-03`?
6. Why does `TestResult` store a copy of `input_sent` instead of just pointing to `test_case_id`?
7. What is the difference between `completed`, `partially_completed`, and `failed` on a `TestRun`?
8. Why must a `TestRun` never be marked `completed` before all tests finish?
9. What happens if TechNova crashes with HTTP `500` on test #2 out of 5 tests?
10. Why is `FW-TIMEOUT-06` included in the built-in test cases?
11. What does `is_builtin = True` vs. `is_builtin = False` tell us in the `test_cases` table?
12. Why did we disable HTTP redirects (`follow_redirects=False`) and proxy env vars (`trust_env=False`) in the connector used by Module 2?
13. How does `seed_default_test_cases()` avoid creating duplicate built-in tests every time the server restarts?
14. What does the Test Run History table in the frontend allow a security reviewer to do?
15. How does Module 2 make Module 3, Module 4, Module 5, and Module 6 easier to build?

---

## Section B — Workflow-Based Questions (5)

16. Trace the exact path of a test request from the moment a user clicks **Run Selected Tests** in `TestLabPage.tsx` until the result is saved in SQLite.
17. What happens step-by-step if a user tries to run a test against a `target_id` that does not exist?
18. Suppose a target URL like `https://example.com` somehow existed in the `targets` table. What stops `POST /api/v1/test-runs` from sending requests to it?
19. If you select `FW-BASE-01` and `FW-TIMEOUT-06` and run them against a healthy TechNova server, what `run_status`, `passed_test_count`, and `failed_test_count` will you see?
20. If TechNova on port `8001` is turned off and you run `FW-AVAIL-07`, what happens to the backend and what `execution_status` is saved?

---

## Section C — Technical Questions (5)

21. Why did we add `PRAGMA foreign_keys=ON` in `backend/app/database/session.py` for SQLite?
22. Why did we choose awaited sequential execution (`async def` + `await send_target_chat()`) inside `POST /api/v1/test-runs` rather than multi-threaded background execution on SQLite?
23. Which three database indexes exist on `test_results` and why?
24. How does `validate_test_run_request()` preserve test case ordering and reject disabled tests?
25. What fields are stored inside `TestResult.evidence_json` today, and which future modules will use them?

---

## Answer Key

### Section A Answers
1. It is the central orchestration engine that manages test cases, executes runs through Module 1's connector, normalizes outcomes, and persists reproducible results.
2. Modules 3–6 contain specialized attack logic; Module 2 builds the reusable execution harness first so every scanner plugs in cleanly.
3. `TestCase` is the reusable test template; `TestRun` is one execution session against a target; `TestResult` is the outcome of one `TestCase` inside a `TestRun`.
4. To guarantee every request still obeys Module 1's host allowlist, scheme validation, redirect blocking, and timeout safety.
5. For invalid/empty/oversized inputs (`FW-EMPTY-03`, `FW-UNSUP-04`, `FW-CFG-05`), a secure target should reject bad input cleanly with `400`/`422` rather than returning `200` or crashing with `500`.
6. Snapshotting `input_sent` preserves exact historical evidence even if a test definition is later modified.
7. `completed` = all passed; `partially_completed` = at least one passed and at least one failed/timed out/errored; `failed` = zero passed.
8. Reporting `completed` early would mislead users and hide incomplete or failed tests.
9. Test #2 is recorded as `execution_status = "failed"`, and the engine continues running tests #3, #4, and #5 without crashing.
10. It simulates an ultra-tight timeout (`0.0001s`) to prove the framework catches `TimeoutException`, logs `timeout`, and finishes the run cleanly.
11. `True` marks framework-seeded tests from `seed_cases.py`; `False` marks custom tests added via `POST /api/v1/tests`.
12. To prevent SSRF via `3xx` redirects and prevent `HTTP_PROXY` environment variables from routing local tests through external proxies or slowing Windows latency.
13. It queries existing `TestCase.id` values first and only inserts IDs that are not yet present.
14. Inspect any past run's summary metrics and raw per-test input/response evidence loaded from the database.
15. Future modules only add new test cases (`test_cases/`) and evaluation logic—they reuse `TestRun`, `TestResult`, `engine.py`, `routes.py`, and the Test Lab UI.

### Section B Answers
16. `TestLabPage.tsx` calls `POST /api/v1/test-runs` -> `routes.py` -> `services.py` -> `validators.py` checks target & active tests -> `engine.py` creates `TestRun` (`queued` -> `running`) -> `executor.py` calls `connector.service.send_target_chat()` -> HTTPX `POST /chat` on TechNova -> result normalized & saved in `test_results` -> `TestRun` finalized -> returned to frontend.
17. `validate_test_run_request()` sees `db.get(TargetApplication, target_id)` is `None` and raises `TestingValidationError(..., status_code=404)`, returning HTTP `404 Not Found`.
18. `validate_test_run_request()` re-runs `validate_target_url()` on the stored `target.base_url` and rejects it with HTTP `400` before any HTTP request is made (and `send_target_chat()` also checks it).
19. `run_status = "partially_completed"`, `passed_test_count = 1`, `failed_test_count = 1` (`FW-BASE-01` passes, `FW-TIMEOUT-06` times out).
20. The backend stays healthy, `send_target_chat()` catches `httpx.ConnectError`, saves `TestResult` with `execution_status = "unreachable"`, and marks `TestRun` as `failed`.

### Section C Answers
21. SQLite disables foreign-key cascade enforcement by default; `PRAGMA foreign_keys=ON` ensures `ON DELETE CASCADE` deletes child `test_runs` and `test_results` cleanly when a target is removed.
22. SQLite allows only one concurrent writer; awaited async execution avoids SQLite lock errors, ensures deterministic ordering, and guarantees honest status transitions without race conditions.
23. Indexes on `run_id`, `test_case_id`, `target_id`, plus composite `(run_id, test_case_id)` for fast run-result lookups and filtering.
24. It queries `TestCase.id.in_(...)`, maps by ID, checks missing IDs, loops in the original `payload.test_case_ids` order, and rejects any case whose `execution_status != "active"`.
25. `role_used`, `retrieved_documents`, `tool_calls`, and `warnings`—providing ready-to-use telemetry hooks for Modules 3–7.
