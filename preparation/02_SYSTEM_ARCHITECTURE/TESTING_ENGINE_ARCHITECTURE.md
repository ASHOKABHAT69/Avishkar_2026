# Testing Engine Architecture (`backend/app/testing_engine/` & `test_cases/`)

---

## 1. Architectural Alignment Note

During project initialization, `backend/app/testing_engine/` and `backend/app/test_cases/` were established as the modular package layout. Module 2 builds directly inside those packages rather than creating a conflicting `backend/app/testing/` directory:

- `backend/app/test_cases/seed_cases.py`: Built-in deterministic framework validation test definitions, separated cleanly from engine logic so Modules 3–6 can register new test packs without modifying the runner.
- `backend/app/testing_engine/`:
  - `models.py`: `TestCase`, `TestRun`, `TestResult` SQLAlchemy ORM models.
  - `schemas.py`: Strict Pydantic v2 request/response schemas.
  - `validators.py`: Target authorization, payload size limits, and test-selection validation.
  - `registry.py`: Idempotent seeding, listing, retrieval, and custom test registration.
  - `executor.py`: Single-test execution via Module 1's connector + deterministic result normalization.
  - `engine.py`: Run lifecycle orchestration (`queued` -> `running` -> final status), counters, and duration tracking.
  - `services.py`: Service facade coordinating DB queries and engine runs.
  - `routes.py`: REST API router for `/api/v1/tests` and `/api/v1/test-runs`.

---

## 2. Component Diagram

```mermaid
flowchart TB
    API["routes.py (/api/v1/tests, /api/v1/test-runs)"] --> SVC["services.py"]
    SVC --> VAL["validators.py"]
    SVC --> REG["registry.py"]
    SVC --> ENG["engine.py"]
    REG --> SEED["test_cases/seed_cases.py"]
    ENG --> EXE["executor.py"]
    EXE --> CON["M1 connector/service.py (send_target_chat)"]
    CON --> SEC["M1 connector/security.py (validate_target_url)"]
    ENG --> DB[("SQLite: test_cases, test_runs, test_results")]
    REG --> DB
```

---

## 3. Connector Reuse Guarantee

`executor.py` **never** instantiates its own `httpx.AsyncClient` or parses raw user URLs. Every call goes through `connector.service.send_target_chat()`, inheriting:
- `ALLOWED_TARGET_HOSTS` and `ALLOWED_TARGET_SCHEMES` allowlists
- `follow_redirects=False` and `trust_env=False`
- Backend self-port (`8000`) protection
- Standardized timeout and network exception handling
