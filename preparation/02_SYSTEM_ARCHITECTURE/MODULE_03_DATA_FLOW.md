# Module 3 Data Flow

```mermaid
flowchart TB
    TC["test_cases (10 seeded PI-* rows)"] --> TRUN["test_runs (1 row per evaluation)"]
    TRUN --> TRES["test_results (1 row per test case)"]
    TRES --> EV["evidence_json (Indicators A-E, markers, mitigation)"]
    EV --> API["GET /api/v1/prompt-injection/results"]
    API --> SUM["Summary Metrics (Safe / Vulnerable / Inconclusive / Error)"]
    API --> INSP["Frontend Evidence Inspector"]
```

Module 3 reuses Module 2's `test_cases`, `test_runs`, and `test_results` tables without adding redundant tables, keeping data lineage clean for Module 7 (Risk Classification & Human Review) and Module 8 (Reporting).
