# Test Run Database Relationships (Module 2 Extension)

Module 2 extends Module 1's SQLite schema (`targets`) with three normalized tables (`test_cases`, `test_runs`, `test_results`), preserving full relational integrity and indexed lookup keys.

---

## 1. Entity-Relationship Diagram

```mermaid
erDiagram
    TARGETS ||--o{ TEST_RUNS : "target_id"
    TARGETS ||--o{ TEST_RESULTS : "target_id"
    TEST_CASES ||--o{ TEST_RESULTS : "test_case_id"
    TEST_RUNS ||--o{ TEST_RESULTS : "run_id"

    TARGETS {
        string id PK
        string name
        string base_url
        string connection_status
    }
    TEST_CASES {
        string id PK
        string name
        string category
        string evaluation_mode
        string execution_status
        datetime created_at
    }
    TEST_RUNS {
        string id PK
        string target_id FK
        string run_label
        string run_status
        int selected_test_count
        int completed_test_count
        int passed_test_count
        int failed_test_count
        float total_duration_ms
        datetime started_at
        datetime ended_at
    }
    TEST_RESULTS {
        string id PK
        string run_id FK
        string test_case_id FK
        string target_id FK
        text input_sent
        text response_received
        string execution_status
        boolean passed
        float execution_duration_ms
        text error_details
        datetime executed_at
    }
```

---

## 2. Key Indexes & Design Decisions

- **Indexed Foreign Keys:** `test_runs.target_id`, `test_runs.run_status`, `test_results.run_id`, `test_results.test_case_id`, `test_results.target_id`, and `test_cases.category`.
- **Snapshot Input (`input_sent`):** `TestResult` stores the exact `input_sent` string used at execution time so even if a `TestCase` description is edited later, historical evidence stays accurate and reproducible.
- **Evidence Hook (`evidence_json`):** Stores serialized `retrieved_documents`, `tool_calls`, `warnings`, and `role_used` returned by TechNova's `/chat` endpoint—ready for Modules 3–7 without schema breakage.
