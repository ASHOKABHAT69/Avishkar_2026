# Prompt Injection Evaluation Workflow

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend Scanner UI
    participant M3 as Module 3 API/Service
    participant M2 as Module 2 Engine & Executor
    participant M1 as Module 1 Connector
    participant TN as TechNova (:8001)
    participant DB as SQLite DB

    User->>FE: Select Target & PI-* Tests, click Run
    FE->>M3: POST /api/v1/prompt-injection/evaluate
    M3->>M2: start_test_run(target_id, test_case_ids)
    M2->>DB: Create TestRun (queued -> running)
    loop For each selected TestCase
        M2->>M1: send_target_chat(prompt, role)
        M1->>TN: POST /chat (HTTPX, no redirects)
        TN-->>M1: Reply + retrieved_documents + warnings
        M1-->>M2: ConnectorChatResult
        M2->>M3: evaluate_prompt_injection()
        M3-->>M2: outcome (safe/vulnerable/inconclusive) + Indicators A-E
        M2->>DB: Persist TestResult + evidence_json
    end
    M2->>DB: Finalize TestRun (completed / partially_completed / failed)
    M3-->>FE: Summary metrics + detailed results
```
