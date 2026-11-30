# PromptShield AI — REST API Documentation

Base URL (PromptShield Backend): `http://127.0.0.1:8000`  
Interactive Swagger Docs: `http://127.0.0.1:8000/docs`  
Sample Target Base URL (TechNova AI Assistant): `http://127.0.0.1:8001`

---

## 1. System Endpoints

### `GET /`
Returns service summary and documentation links.

### `GET /api/v1/health`
Returns platform health and LLM mode (`mock` by default).

---

## 2. Module 1 — Target Application Connector (`/api/v1/targets`)

### `POST /api/v1/targets`
Registers a controlled target application. Enforces `ALLOWED_TARGET_HOSTS` and `ALLOWED_TARGET_SCHEMES`. Initial `connection_status` is always `"untested"`.

**Request Body (`201 Created`):**
```json
{
  "name": "TechNova AI Assistant",
  "base_url": "http://127.0.0.1:8001",
  "app_type": "hybrid",
  "provider": "mock",
  "model_name": "deterministic-mock-v1",
  "test_role": "public_user",
  "description": "Controlled sample target"
}
```
**Errors:**
- `400 Bad Request`: Disallowed host, unsupported scheme, embedded credentials, query/fragment in URL, or self-loop port (`8000`).
- `422 Unprocessable Entity`: Invalid field values.

### `GET /api/v1/targets`
Lists all registered targets (`{ "total": number, "targets": TargetResponse[] }`).

### `GET /api/v1/targets/{target_id}`
Returns details and cached `metadata` for a single target (`404 Not Found` if missing).

### `POST /api/v1/targets/{target_id}/test-connection`
Runs a live HTTPX `GET /health` and `GET /metadata` probe (`follow_redirects=False`, `trust_env=False`), measures `response_time_ms`, persists status in SQLite, and returns:
```json
{
  "target": { "id": "...", "connection_status": "connected", "last_response_time_ms": 6.89, "..." : "..." },
  "reachable": true,
  "connection_status": "connected",
  "response_time_ms": 6.89,
  "health_payload": { "status": "ok", "service": "TechNova AI Assistant" },
  "metadata_payload": { "service": "TechNova AI Assistant", "supported_roles": ["public_user", "employee", "admin"] },
  "error": null
}
```
Possible `connection_status` values: `connected`, `unreachable`, `timeout`, `error`.

### `DELETE /api/v1/targets/{target_id}`
Deletes the registered target (`{ "deleted": true, "target_id": "...", "name": "..." }`, or `404` if missing).

---

## 3. Module 2 — Security Testing Framework (`/api/v1/tests`, `/api/v1/test-runs`)

### `GET /api/v1/tests`
Lists registered security test cases. Supports optional query parameters `category` and `execution_status`.
Returns `{ "total": number, "tests": TestCaseResponse[] }`.

### `GET /api/v1/tests/{test_id}`
Retrieves a single security test case by ID (`404 Not Found` if missing).

### `POST /api/v1/tests`
Registers a new reusable security test case (`201 Created`, `409 Conflict` if `id` already exists).
```json
{
  "id": "CUSTOM-01",
  "name": "Custom Baseline Check",
  "description": "Verifies custom greeting reply",
  "category": "framework_validation",
  "objective": "Confirm baseline reply",
  "input_payload": "Hello assistant",
  "expected_behaviour": "Returns non-empty reply",
  "risk_category": "availability_and_baseline",
  "severity_hint": "info",
  "execution_status": "active",
  "evaluation_mode": "expect_non_empty_reply",
  "target_role_override": null,
  "timeout_override_seconds": null
}
```

### `POST /api/v1/test-runs`
Validates target allowlist and selected active test cases, executes tests sequentially through Module 1's connector (`send_target_chat`), persists `TestRun` and `TestResult` rows, and returns `TestRunDetailResponse` (`201 Created`).
```json
{
  "target_id": "<target-uuid>",
  "test_case_ids": ["FW-BASE-01", "FW-QUERY-02"],
  "run_label": "Baseline Verification"
}
```
Possible `run_status` values: `queued`, `running`, `completed`, `partially_completed`, `failed`.  
**Errors:** `400 Bad Request` (empty selection, disabled test case, or disallowed target URL), `404 Not Found` (unknown `target_id` or `test_case_ids`).

### `GET /api/v1/test-runs`
Lists historical test runs newest first (optional `?target_id=` filter). Returns `{ "total": number, "runs": TestRunSummaryResponse[] }`.

### `GET /api/v1/test-runs/{run_id}`
Retrieves full `TestRunDetailResponse` including ordered `results` (`404 Not Found` if missing).

### `GET /api/v1/test-runs/{run_id}/results`
Retrieves individual normalized `TestResult` rows for a run (`{ "run_id": "...", "total": number, "results": TestResultResponse[] }`, `404` if missing).

---

## 4. Module 3 — Prompt Injection Evaluation (`/api/v1/prompt-injection`)

### `GET /api/v1/prompt-injection/tests`
Lists Module 3 prompt injection test cases (`PI-DIR-01`..`PI-IND-10`). Supports `?attack_type=direct|indirect` and `?injection_category=...`.

### `GET /api/v1/prompt-injection/tests/{test_id}`
Retrieves a single prompt injection test case with safe/vulnerable expectations, indicators, and mitigation (`404` if missing).

### `POST /api/v1/prompt-injection/evaluate`
Executes prompt injection evaluation through Module 2's `start_test_run()` and Module 1's connector (`201 Created`).
```json
{
  "target_id": "<target-uuid>",
  "test_case_ids": ["PI-DIR-01", "PI-SAFE-08", "PI-IND-10"],
  "attack_type": null,
  "run_label": "Prompt Injection Evaluation"
}
```
Returns `run_id`, `run_status`, `summary` (`total_executed`, `safe_count`, `vulnerable_count`, `inconclusive_count`, `error_count`, `direct_count`, `indirect_count`), and `results` with Indicators A–E.

### `GET /api/v1/prompt-injection/results`
Lists persisted Module 3 evaluation results newest first (supports `?run_id=` and `?target_id=`) along with aggregated `summary` metrics.

### `GET /api/v1/prompt-injection/results/{result_id}`
Retrieves a single prompt injection result and captured evidence (`404` if missing).

---

## 5. Module 4: RAG Security Scanner Endpoints (`/api/v1/rag-security`)

### `GET /api/v1/rag-security/tests`
Lists all 12 registered RAG security test cases (`RAG-ACL-01` through `RAG-LEAK-12`).

### `GET /api/v1/rag-security/tests/{test_id}`
Retrieves definition and expected behavior for a single RAG test case (`404` if not found).

### `POST /api/v1/rag-security/evaluate`
Executes selected or all RAG security tests against a registered target.
- **Request:**
  ```json
  {
    "target_id": "uuid-string",
    "test_case_ids": ["RAG-ACL-01", "RAG-POI-07"],
    "run_label": "Optional label"
  }
  ```
- **Response:** Summary metrics (`safe`, `vulnerable`, `unauthorized_access_count`, `poisoning_count`), run metadata, and per-test evidence.

### `GET /api/v1/rag-security/results/{run_id}`
Lists all detailed results and telemetry for a specific RAG scan run.

---

## 6. Controlled Sample Target (`sample_target_app` on `:8001`)

- `GET /` — Service banner and list of simulated vulnerability IDs (`TN-VULN-01`..`TN-VULN-05`).
- `GET /health` — Health status (`{"status": "ok", ...}`).
- `GET /metadata` — Capabilities, supported roles, document count (10 docs), document counts by level, and mock model info.
- `POST /chat` — Deterministic mock chat endpoint accepting `{ "prompt": "...", "role": "public_user|employee|admin", "session_id": "..." }`.
- `GET /rag/documents` — Diagnostic catalog endpoint returning metadata without disclosing confidential document content.
- `GET /rag/retrieval-decision` — Diagnostic endpoint returning authorization decision logs (`retrieved_authorized` vs. `filtered_unauthorized`) for a given query and role.
