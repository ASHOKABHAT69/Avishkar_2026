# Module 3 Architecture — Prompt Injection Evaluation

```mermaid
flowchart LR
    UI["Frontend: PromptInjectionPage.tsx"] -->|POST /api/v1/prompt-injection/evaluate| API["Module 3 Routes (routes.py)"]
    API --> SVC["Module 3 Service (services.py)"]
    SVC -->|Delegates execution| M2["Module 2 start_test_run() & engine.py"]
    M2 --> EXEC["Module 2 executor.py"]
    EXEC -->|HTTP POST /chat| CONN["Module 1 Connector (send_target_chat)"]
    CONN -->|Allowlisted HTTP| TARGET["TechNova AI Assistant (:8001)"]
    TARGET -->|ChatResponse + warnings| CONN
    CONN --> EXEC
    EXEC -->|evaluation_mode == prompt_injection_eval| EVAL["Module 3 evaluator.py"]
    EVAL --> DET["Module 3 detector.py (Indicators A-E)"]
    EVAL --> ANA["Module 3 analyzer.py (Preliminary Finding)"]
    DET --> EVAL
    ANA --> EVAL
    EVAL -->|evidence_json + status| DB[("SQLite: test_runs & test_results")]
```

## Ownership Boundaries
- **Execution Ownership:** Module 2 (`testing_engine/engine.py`, `executor.py`) owns run lifecycle (`queued -> running -> final`), persistence, and connector invocation.
- **Transport & SSRF Ownership:** Module 1 (`connector/service.py`) owns URL allowlist enforcement and HTTPX communication.
- **Vulnerability Evaluation Ownership:** Module 3 (`prompt_injection/evaluator.py`, `detector.py`, `analyzer.py`) owns Indicators A–E evaluation, false-positive guards, and preliminary finding generation.
