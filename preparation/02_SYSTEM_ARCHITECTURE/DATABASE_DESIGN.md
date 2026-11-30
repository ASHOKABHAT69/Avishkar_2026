# Database Design — PromptShield AI

PromptShield uses **SQLAlchemy 2.x** with **SQLite** (`sqlite:///./promptshield.db`) for zero-setup hackathon development, structured so switching to **PostgreSQL** later only requires updating `DATABASE_URL` in `.env`.

---

## 1. Currently Implemented Table (Module 1)

### `targets` (`backend/app/connector/models.py` -> `TargetApplication`)

| Column | Type | Purpose |
|---|---|---|
| `id` | `String(36)` PK | UUID identifier for each registered target |
| `name` | `String(120)` | Human-readable target name (e.g., `TechNova AI Assistant`) |
| `base_url` | `String(255)` | Validated normalized base URL (e.g., `http://127.0.0.1:8001`) |
| `app_type` | `String(50)` | `chatbot`, `rag`, `agent`, or `hybrid` |
| `provider` | `String(50)` | `mock`, `huggingface`, `openai_compatible`, or `custom_http` |
| `model_name` | `String(120)` | Configured model identifier (`deterministic-mock-v1`) |
| `test_role` | `String(50)` | Simulated role (`public_user`, `employee`, `admin`) |
| `description` | `Text` (nullable) | Optional notes about the target app |
| `connection_status` | `String(30)` | `untested`, `connected`, `unreachable`, `timeout`, `error` |
| `last_response_time_ms` | `Float` (nullable) | Measured `/health` latency in milliseconds |
| `last_checked_at` | `DateTime(tz)` (nullable) | UTC timestamp of last connection check |
| `last_error` | `Text` (nullable) | Diagnostic message from failed/blocked check |
| `metadata_json` | `Text` (nullable) | Raw JSON string from target `GET /metadata` |
| `created_at` | `DateTime(tz)` | UTC creation timestamp |
| `updated_at` | `DateTime(tz)` | UTC last-modified timestamp |

---

## 2. Planned Tables (Modules 2–8)

```mermaid
erDiagram
    TARGETS ||--o{ TEST_RUNS : "evaluated by"
    TEST_RUNS ||--o{ TEST_RESULTS : "contains"
    TEST_CASES ||--o{ TEST_RESULTS : "executed in"
    TEST_RESULTS ||--o| FINDINGS : "produces"
    FINDINGS ||--o{ REVIEW_DECISIONS : "audited by"
    TEST_RUNS ||--o{ BENCHMARK_RUNS : "compared in"

    TARGETS {
        string id PK
        string name
        string base_url
        string connection_status
    }
    TEST_RUNS {
        string id PK
        string target_id FK
        string status
        float coverage_pct
    }
    TEST_RESULTS {
        string id PK
        string test_run_id FK
        string test_case_id FK
        boolean passed
        text evidence
    }
    FINDINGS {
        string id PK
        string result_id FK
        string automated_severity
        string owasp_category
        string review_status
    }
    REVIEW_DECISIONS {
        string id PK
        string finding_id FK
        string reviewer
        string decision
    }
```

- `test_cases` (M2): Registry metadata for all safe security tests.
- `test_runs` (M2): Execution batch metadata, totals, coverage, timestamps.
- `test_results` (M2–M6): Per-test prompt, model response, expected vs. actual behavior, pass/fail, evidence.
- `findings` (M7): Automated severity, OWASP GenAI mapping, confidence, explanation, review status.
- `review_decisions` (M7): Immutable audit log of human reviewer overrides/confirmations/dismissals.
- `benchmark_runs` (M8): Comparable test-suite snapshots across configurations.
