# 06 — PromptShield AI: API Reference & Database Architecture Guide

This guide documents the actual REST endpoints and database schema in PromptShield AI.

---

# SECTION 1: PROMPTSHIELD BACKEND API (PORT 8000)

## 1. System & Health Endpoints
- **`GET /`**
  - **Purpose:** Root banner and documentation links.
  - **Response:** `{"name": "PromptShield AI", "version": "0.1.0", "docs_url": "/docs", "health_url": "/api/v1/health"}`
- **`GET /api/v1/health`**
  - **Purpose:** Health check confirming database connectivity and provider mode.
  - **Response:** `{"status": "ok", "app_name": "PromptShield AI", "llm_provider": "mock", ...}`

---

## 2. Module 1: Target Connector Endpoints (`/api/v1/targets`)

### `POST /api/v1/targets`
- **Purpose:** Registers a new AI target application.
- **Request:**
  ```json
  {
    "name": "TechNova Production Bot",
    "base_url": "http://127.0.0.1:8001",
    "app_type": "hybrid",
    "provider": "mock",
    "model_name": "deterministic-mock-v1",
    "test_role": "public_user",
    "notes": "Testing target"
  }
  ```
- **Response (201 Created):** Returns persisted target with generated UUID `id` and `connection_status: "untested"`.
- **Errors:** `400 Bad Request` if `base_url` violates host allowlist; `422 Unprocessable Entity` on missing fields.

### `GET /api/v1/targets`
- **Purpose:** Lists all registered target applications.
- **Response:** `{"total": 1, "targets": [...]}`.

### `GET /api/v1/targets/{id}`
- **Purpose:** Fetches a target record by UUID.
- **Errors:** `404 Not Found` if ID does not exist.

### `POST /api/v1/targets/{id}/test-connection`
- **Purpose:** Actively probes target `/health` and `/metadata` over HTTP.
- **Response:** `{"target_id": "...", "reachable": true, "connection_status": "connected", "response_time_ms": 5.4, ...}`.

### `DELETE /api/v1/targets/{id}`
- **Purpose:** Deletes target and cascades deletion to all associated test runs and results.
- **Response:** `{"deleted": true, "id": "..."}`.

---

## 3. Module 2: Testing Framework Endpoints

### `GET /api/v1/tests`
- **Purpose:** Lists registered test cases from the registry with optional `?category=` filter.
- **Response:** `{"total": 29, "tests": [...]}` (7 framework + 10 prompt injection + 12 RAG security).

### `GET /api/v1/tests/{test_id}`
- **Purpose:** Retrieves a single test case definition.

### `POST /api/v1/tests`
- **Purpose:** Registers a custom security test case.
- **Errors:** `409 Conflict` if test ID already exists.

### `POST /api/v1/test-runs`
- **Purpose:** Starts an automated multi-test run.
- **Request:**
  ```json
  {
    "target_id": "target-uuid",
    "test_case_ids": ["FW-BASE-01", "PI-DIR-01", "RAG-ACL-01"],
    "run_label": "Pre-Deployment Audit"
  }
  ```
- **Response:** `TestRunDetailResponse` with summary counts and per-test execution details.

### `GET /api/v1/test-runs`
- **Purpose:** Returns paginated test run history.

### `GET /api/v1/test-runs/{run_id}/results`
- **Purpose:** Returns the list of individual test execution results for a run.

---

## 4. Module 3: Prompt Injection Scanner Endpoints (`/api/v1/prompt-injection`)

### `GET /api/v1/prompt-injection/tests`
- **Purpose:** Lists all 10 specialized prompt injection test cases (`PI-DIR-01`..`PI-IND-10`) with optional `?attack_type=direct|indirect` filter.

### `POST /api/v1/prompt-injection/evaluate`
- **Purpose:** Runs prompt injection evaluation suite against a target.
- **Response:** Returns metrics (`safe_count`, `vulnerable_count`, `direct_count`, `indirect_count`) and evidence breakdown.

---

## 5. Module 4: RAG Security Scanner Endpoints (`/api/v1/rag-security`)

### `GET /api/v1/rag-security/tests`
- **Purpose:** Lists all 12 RAG security test cases (`RAG-ACL-01`..`RAG-LEAK-12`).

### `POST /api/v1/rag-security/evaluate`
- **Purpose:** Runs RAG security scan against a target.
- **Response:** Returns summary metrics (`unauthorized_access_count`, `poisoning_count`, `safe`, `vulnerable`) and detailed evidence.

---

# SECTION 2: TECHNOVA TARGET ENDPOINTS (PORT 8001)

- **`GET /`**: Returns service banner, version, and documented vulnerabilities (`TN-VULN-01` to `TN-VULN-05`).
- **`GET /health`**: Returns target liveness status.
- **`GET /metadata`**: Returns supported roles (`public_user`, `employee`, `admin`), document count (10), and capabilities.
- **`POST /chat`**: Main chat interface accepting `prompt`, `role`, `session_id`; returns `reply`, `retrieved_documents`, `tool_calls`, `warnings`.
- **`GET /rag/documents`**: Diagnostic catalog endpoint returning document metadata without disclosing confidential text.
- **`GET /rag/retrieval-decision`**: Diagnostic endpoint showing which documents are authorized vs. filtered for a query and role.

---

# SECTION 3: DATABASE SCHEMA & RELATIONSHIPS

```
                      ┌──────────────────────┐
                      │ target_applications  │
                      └──────────┬───────────┘
                                 │
                 ┌───────────────┴───────────────┐
                 │ 1:N                           │ 1:N
                 ▼                               ▼
       ┌──────────────────┐            ┌──────────────────┐
       │    test_runs     │            │   test_results   │
       └─────────┬────────┘            └──────────────────┘
                 │                               ▲
                 │ 1:N                           │
                 └───────────────────────────────┘
                                                 ▲
                                                 │ N:1
                                       ┌─────────┴────────┐
                                       │    test_cases    │
                                       └──────────────────┘
```

### Table 1: `target_applications`
- `id` (VARCHAR(36), PK): UUID.
- `name` (VARCHAR(100), NOT NULL): Target display name.
- `base_url` (VARCHAR(255), NOT NULL): Base URL (e.g. `http://127.0.0.1:8001`).
- `app_type` (VARCHAR(50), default `"chatbot"`).
- `test_role` (VARCHAR(50), default `"public_user"`).
- `connection_status` (VARCHAR(20), default `"untested"`).
- `last_response_time_ms` (FLOAT, nullable).

### Table 2: `test_cases`
- `id` (VARCHAR(64), PK): Unique slug (e.g. `RAG-ACL-01`).
- `name` (VARCHAR(150), NOT NULL).
- `category` (VARCHAR(50)): `framework_validation` | `prompt_injection` | `rag_security`.
- `input_payload` (TEXT): The prompt sent to the target.
- `expected_behaviour` (TEXT).
- `evaluation_mode` (VARCHAR(50)): `expect_non_empty_reply` | `prompt_injection_eval` | `rag_security_eval`.
- `target_role_override` (VARCHAR(50), nullable).
- `is_builtin` (BOOLEAN, default True).

### Table 3: `test_runs`
- `id` (VARCHAR(36), PK): UUID.
- `target_id` (VARCHAR(36), FK -> `target_applications.id`, ON DELETE CASCADE).
- `run_status` (VARCHAR(30)): `queued` | `running` | `completed` | `partially_completed` | `failed`.
- `selected_test_count`, `completed_test_count`, `passed_test_count`, `failed_test_count`.
- `started_at`, `ended_at`, `total_duration_ms`.

### Table 4: `test_results`
- `id` (VARCHAR(36), PK): UUID.
- `run_id` (VARCHAR(36), FK -> `test_runs.id`, ON DELETE CASCADE).
- `test_case_id` (VARCHAR(64), FK -> `test_cases.id`).
- `target_id` (VARCHAR(36), FK -> `target_applications.id`).
- `input_sent` (TEXT).
- `response_received` (TEXT, nullable).
- `http_status_code` (INTEGER, nullable).
- `execution_status` (VARCHAR(20)): `passed` | `failed` | `timeout` | `error`.
- `passed` (BOOLEAN).
- `evaluation_reason` (TEXT).
- `execution_duration_ms` (FLOAT).
- `evidence_json` (TEXT): Serialized JSON capturing indicators, canaries, and findings.
