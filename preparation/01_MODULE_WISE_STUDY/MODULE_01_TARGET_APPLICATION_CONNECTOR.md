# Module 1 Study Guide — Target Application Connector

**Implementation Status:** Implemented in Module 1 (with live FastAPI backend, SQLite persistence, TechNova AI Assistant sample target, and React Target Applications UI).

---

## 1. What the Module Is
The **Target Application Connector** (`backend/app/connector/`) is the gateway component of PromptShield AI that registers, validates, health-checks, measures, and stores metadata about controlled AI target applications before any security test runs.

## 2. Why It Is Required
Before testing an AI application, PromptShield must know **where** the target lives, **what type** of AI system it is (chatbot, RAG, agent, hybrid), **which simulated role** to test with, and **whether it is actually reachable and safe to contact**. Without a dedicated connector, later testing modules would duplicate HTTP logic and risk contacting unintended external servers.

## 3. What Problem It Solves
1. Prevents SSRF (Server-Side Request Forgery) or accidental scanning of external/production systems by enforcing an environment-driven host and scheme allowlist.
2. Separates the security scanner from the target AI app over clean REST boundaries.
3. Persists connection history, latency, and target capabilities so teams know a target is healthy before launching test suites.

## 4. How It Works in Simple Terms
Think of Module 1 like a **hospital pre-checkup desk** before running diagnostic scans:
1. You write down the patient's details (register **TechNova AI Assistant** at `http://127.0.0.1:8001`).
2. Security checks the ID badge (verifies the URL is an approved local testing address, not an external website).
3. The desk checks the pulse (`GET /health` and `GET /metadata`), records how fast it responded (in milliseconds), and marks the target **Connected** only after a real check succeeds.

## 5. Technical Working
- **URL Security Validator (`backend/app/connector/security.py`):** Parses the URL with `urllib.parse.urlparse`, rejects embedded credentials, rejects unsupported schemes (only `ALLOWED_TARGET_SCHEMES`), restricts hostnames to `ALLOWED_TARGET_HOSTS` (`127.0.0.1,localhost` by default), blocks PromptShield's own backend port (`8000`) to prevent self-looping, and normalizes trailing slashes.
- **HTTPX Connector Service (`backend/app/connector/service.py`):** Uses `httpx.AsyncClient(timeout=CONNECTOR_TIMEOUT_SECONDS, follow_redirects=False, trust_env=False)` so redirects and system proxy variables cannot bypass the allowlist or distort latency. Probes `GET /health` (measures round-trip latency via `time.perf_counter()`), then `GET /metadata` to discover roles and capabilities.
- **SQLAlchemy Persistence (`backend/app/connector/models.py`):** Stores targets in the `targets` SQLite table with status (`untested`, `connected`, `error`, `timeout`, `unreachable`), `last_response_time_ms`, `last_checked_at`, `last_error`, and `metadata_json`.

## 6. Inputs and Outputs
- **Inputs:** Target `name`, `base_url`, `app_type`, `provider`, `model_name`, `test_role`, `description`.
- **Outputs:** Validated target record (`TargetResponse`), live connection check result (`TargetConnectionTestResponse`) including `connection_status`, `response_time_ms`, discovered `metadata`, and clear error messages when unreachable, timed out, or blocked by policy.

## 7. Internal Workflow (Step by Step)
1. User submits the **Add Target** form in the React UI (or calls `POST /api/v1/targets`).
2. Pydantic validates field types; `validate_target_url()` enforces scheme and host allowlists.
3. Database stores the target with initial `connection_status = "untested"`.
4. User clicks **Test Connection** (`POST /api/v1/targets/{target_id}/test-connection`).
5. Backend re-validates URL policy, calls `GET {base_url}/health` via HTTPX (`follow_redirects=False`), measures latency, and fetches `GET {base_url}/metadata`.
6. Backend saves updated status, latency, timestamp, and metadata in SQLite and returns the result to the frontend.

## 8. Relationship With Other Modules
- **Feeds Module 2 (Testing Engine):** Module 2 reads `TargetApplication` records from SQLite and uses the validated `base_url` and `test_role` to dispatch security test payloads.
- **Supports Modules 3–6:** Retrieved `/metadata` reveals whether the target supports `chatbot`, `simulated_rag`, or `simulated_tools`, guiding which tests apply.
- **Feeds Modules 7 & 8:** Findings and reports reference the `affected_target` name, URL, and model metadata stored here.

## 9. Technologies and Libraries Involved
- **FastAPI** (REST endpoints in `backend/app/connector/router.py` and `sample_target_app/app/main.py`)
- **HTTPX** (async HTTP client with strict timeout and `follow_redirects=False`)
- **Pydantic v2** (strict request/response schemas)
- **SQLAlchemy 2.x + SQLite** (`targets` table)
- **React + TypeScript + Tailwind CSS** (`frontend/src/pages/TargetsPage.tsx`)

## 10. Important Technical Terminology
- **Allowlist:** Explicit list of permitted hosts (`127.0.0.1`, `localhost`) rather than trying to guess and block bad hosts.
- **SSRF (Server-Side Request Forgery):** Attack where a server is tricked into making HTTP requests to internal or unintended external endpoints.
- **Latency / Response Time (ms):** Milliseconds elapsed for `/health` check completion.
- **Deterministic Mock Provider:** A local rule-based AI simulator returning repeatable responses with no API key.

## 11. Practical Example Using TechNova AI Assistant
1. Start TechNova AI Assistant on `http://127.0.0.1:8001`.
2. In PromptShield UI -> **Target Applications**, click **Fill TechNova Sample** and submit **Add Target**.
3. Status starts as `untested`.
4. Click **Test Connection**: PromptShield calls `http://127.0.0.1:8001/health` and `/metadata`, updates status to `connected`, displays latency (e.g., `~4–15 ms`), and displays TechNova's supported roles (`public_user`, `employee`, `admin`) and simulated capability flags.
5. Trying to register `https://google.com` or `http://169.254.169.254/latest/meta-data/` returns HTTP `400 Bad Request` with an allowlist rejection message.

## 12. What the User Sees in the Dashboard
- Navigation tab **Target Applications** in the sidebar.
- Add Target form with validation errors if an invalid/external URL is entered.
- Target list cards/table showing status badges (`Untested`, `Connected`, `Unreachable`, `Timeout`, `Error`), response time, test role, and discovered metadata tags.
- **Test Connection** loading state and **Delete** button.

## 13. Evidence Produced
- Persisted `targets` row with `last_checked_at` UTC timestamp, `last_response_time_ms`, `connection_status`, and JSON snapshot of `GET /metadata`.
- Explicit rejection error log/message when disallowed URLs, redirects, or unreachable ports are tested.

## 14. How to Demonstrate During the Hackathon
1. Show all three terminals running (`sample_target_app` on 8001, `backend` on 8000, `frontend` on 5173).
2. Try adding an external URL (`https://example.com`) to prove the security allowlist blocks it live.
3. Add `TechNova AI Assistant` (`http://127.0.0.1:8001`), point out it starts as `Untested`, then click **Test Connection** to show real latency + discovered metadata.
4. Briefly stop TechNova (or test an unused local port) to demonstrate clean `Unreachable` error handling.

## 15. Potential Technical Questions Judges May Ask
- *Why run TechNova as a separate FastAPI server instead of importing it inside `backend/`?* To prove PromptShield works against any compatible HTTP target over real network boundaries without code coupling.
- *How do you prevent someone from using PromptShield to scan external websites?* Host allowlist (`ALLOWED_TARGET_HOSTS`), scheme allowlist, port check, and `follow_redirects=False`.
- *Why not mark a target `connected` on registration?* Because registration only validates syntax and policy; only a real `/health` check proves connectivity.

## 16. Limitations and Future Improvements
- Currently targets REST JSON endpoints matching `/health`, `/metadata`, and `/chat`.
- Future improvement: adapter plugins for OpenAI-compatible `/v1/chat/completions`, LangServe, or custom header/token auth templates (still allowlist-restricted).
