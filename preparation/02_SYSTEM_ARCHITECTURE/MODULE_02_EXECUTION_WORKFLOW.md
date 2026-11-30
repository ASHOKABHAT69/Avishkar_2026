# Module 2 Execution Workflow

This document explains how a test run flows end-to-end across all three PromptShield AI services during **Module 2 (Security Testing Framework)**.

---

## 1. End-to-End Execution Flow Diagram

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend Test Lab (:5173)
    participant API as Backend API /api/v1/test-runs (:8000)
    participant VAL as Validators & Allowlist
    participant ENG as Testing Engine & Registry
    participant EXE as Test Executor
    participant CON as M1 Connector (send_target_chat)
    participant TN as TechNova Sample Target (:8001)
    participant DB as SQLite Database

    User->>FE: Select target + test cases -> Click "Start Test Run"
    FE->>API: POST /api/v1/test-runs {target_id, test_case_ids}
    API->>VAL: Validate target exists, URL allowlisted, test IDs valid & active
    API->>DB: Create TestRun (run_status="queued")
    API->>ENG: run_test_suite(db, test_run, test_cases, target)
    ENG->>DB: Update TestRun (run_status="running", started_at)

    loop For each selected TestCase (sequential, isolated try/except)
        ENG->>EXE: execute_single_test(test_case, target)
        EXE->>CON: send_target_chat(target, prompt, role, timeout)
        CON->>CON: Re-validate target.base_url against ALLOWED_TARGET_HOSTS
        CON->>TN: HTTPX POST /chat (follow_redirects=False, trust_env=False)
        TN-->>CON: HTTP response (200 JSON / 422 / timeout / connect error)
        CON-->>EXE: Normalized ConnectorChatResult
        EXE->>EXE: Normalize & evaluate against expected_behaviour
        EXE-->>ENG: TestResult record
        ENG->>DB: Persist TestResult row
    end

    ENG->>DB: Finalize TestRun (completed / partially_completed / failed, counts, duration)
    API-->>FE: 201 Created (TestRunDetailResponse with results)
    FE-->>User: Render run summary, individual results & updated history
```

---

## 2. Synchronous vs. Asynchronous Execution Justification

PromptShield's backend uses **async I/O (`async def` + `httpx.AsyncClient`)** inside `POST /api/v1/test-runs` while executing tests **sequentially within the awaited request lifecycle**:

- **Why async HTTPX (`async def`)?** Prevents blocking FastAPI's event loop during network waits or timeouts against the target app.
- **Why awaited request-scoped execution for Module 2?**
  1. **Zero SQLite Lock Contention:** SQLite allows one writer at a time; background worker threads writing concurrently often trigger `database is locked` errors in prototypes.
  2. **Honest Status Guarantees:** The endpoint transitions `queued` -> `running` -> final state (`completed` / `partially_completed` / `failed`) and **never** returns `completed` before all tests finish.
  3. **Deterministic Repeatability:** Running tests sequentially in a known order avoids overloading local mock or Hugging Face targets and yields clean per-test latency measurements.
- **Future Scaling Path:** For thousands of tests in a production PostgreSQL deployment, `TestRun` already models `queued` and `running` states so a Celery/RQ worker queue can decouple execution without changing the database schema or frontend contract.
