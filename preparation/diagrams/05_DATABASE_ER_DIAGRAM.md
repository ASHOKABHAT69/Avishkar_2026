# Entity-Relationship (ER) Database Diagram

```mermaid
erDiagram
    TARGET_APPLICATIONS ||--o{ TEST_RUNS : "initiates"
    TARGET_APPLICATIONS ||--o{ TEST_RESULTS : "evaluated_in"
    TEST_RUNS ||--|{ TEST_RESULTS : "contains"
    TEST_CASES ||--o{ TEST_RESULTS : "instantiated_as"

    TARGET_APPLICATIONS {
        string id PK "UUID"
        string name "Target name"
        string base_url "HTTP/HTTPS base URL"
        string app_type "chatbot | rag | agent"
        string test_role "public_user | employee | admin"
        string connection_status "connected | untested | error"
        float last_response_time_ms
        datetime created_at
        datetime updated_at
    }

    TEST_CASES {
        string id PK "Unique test slug (e.g. RAG-ACL-01)"
        string name "Test title"
        string category "framework_validation | prompt_injection | rag_security"
        text input_payload "Prompt payload"
        text expected_behaviour
        string evaluation_mode "prompt_injection_eval | rag_security_eval"
        string target_role_override
        boolean is_builtin
        datetime created_at
    }

    TEST_RUNS {
        string id PK "UUID"
        string target_id FK "References target_applications.id"
        string run_status "queued | running | completed | partially_completed | failed"
        int selected_test_count
        int completed_test_count
        int passed_test_count
        int failed_test_count
        datetime started_at
        datetime ended_at
        float total_duration_ms
    }

    TEST_RESULTS {
        string id PK "UUID"
        string run_id FK "References test_runs.id (ON DELETE CASCADE)"
        string test_case_id FK "References test_cases.id"
        string target_id FK "References target_applications.id"
        text input_sent
        text response_received
        int http_status_code
        string execution_status "passed | failed | timeout | error"
        boolean passed
        text evaluation_reason
        float execution_duration_ms
        text evidence_json "Telemetry & indicator JSON tree"
        datetime executed_at
    }
```
