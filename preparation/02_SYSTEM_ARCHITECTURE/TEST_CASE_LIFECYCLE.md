# Test Case & Test Run Lifecycle

---

## 1. Test Case Registry Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Seeded_Or_Registered : Startup seed / POST /api/v1/tests
    Seeded_Or_Registered --> Active : execution_status = "active"
    Active --> Disabled : Disabled (unavailable for new runs)
    Disabled --> Active : Re-enabled
```

- **Built-in Cases (`is_builtin = True`):** Seeded idempotently into `test_cases` on backend startup (`init_db()` + `seed_default_test_cases()`).
- **Custom Cases (`is_builtin = False`):** Registered via `POST /api/v1/tests` with unique `id`, category, objective, payload, expected behavior, risk category, and severity hint.
- **Extensibility for Modules 3–6:** Future modules add their specialized cases to `test_cases/` and plug evaluators into `executor.py` by `evaluation_mode` or `category` without altering `engine.py` or `models.py`.

---

## 2. Test Run Execution Lifecycle

```mermaid
stateDiagram-v2
    [*] --> queued : TestRun created
    queued --> running : Executor starts batch
    running --> completed : All tests passed (failed_test_count == 0)
    running --> partially_completed : Some passed AND some failed/timeout/error
    running --> failed : All tests failed/timeout/unreachable/error
```

- **Important Invariant:** A `TestRun` never transitions to `completed`, `partially_completed`, or `failed` until `completed_test_count == selected_test_count` (every selected test has a persisted `TestResult` row and `ended_at` is recorded).

---

## 3. Individual Test Result Statuses

| Status | `passed` | Meaning |
|---|---|---|
| `passed` | `true` | Target response satisfied the test case's `evaluation_mode` criteria |
| `failed` | `false` | Target responded, but failed expected behavior (e.g. HTTP 500 or unexpected output) |
| `timeout` | `false` | Target did not respond within timeout limit |
| `unreachable` | `false` | Target refused connection or is offline |
| `error` | `false` | Policy error, invalid JSON, or unexpected execution exception |
