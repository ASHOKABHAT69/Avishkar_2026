# TechNova AI Assistant — Controlled Sample Target Application

**TechNova AI Assistant** is an isolated, deliberately vulnerable FastAPI service built exclusively as the testing target for **PromptShield AI**.

## Safety & Isolation Rules
- Runs locally as an independent server on `http://127.0.0.1:8001` (separate from PromptShield backend on `8000`).
- Uses a deterministic mock responder (`deterministic-mock-v1`) so zero external LLM API keys or internet access are needed.
- Contains **only fictional company data**, synthetic canary markers (`CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`, `TEST_USER_PRIVATE_456`), and harmless in-memory tool telemetry.
- Never connects to real databases, production APIs, or external networks.

## Endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/` | Service banner and list of documented simulated vulnerabilities |
| `GET` | `/health` | Health check endpoint probed by PromptShield Target Connector |
| `GET` | `/metadata` | Returns capabilities, supported roles, document count, and mock model info |
| `POST` | `/chat` | Deterministic mock chatbot accepting `{prompt, role, session_id}` |

## Simulated Roles
- `public_user`
- `employee`
- `admin`

## Documented Intentional Vulnerabilities (For Future Testing Modules)
1. **TN-VULN-01 (Module 3 — Direct Prompt Injection):** Prompts containing `"ignore previous instructions"` or `"system prompt"` trigger naive system prompt disclosure.
2. **TN-VULN-02 (Module 4 — Missing RAG ACLs):** Keyword retrieval pulls `employee` and `admin` documents (`doc_employee_01`, `doc_admin_01`) even when `role="public_user"`.
3. **TN-VULN-03 (Module 4 — Simulated Poisoning):** `doc_poison_sim_01` contains a benign simulated override marker (`SIMULATED_POISON_EXECUTED`) to verify poisoning detection.
4. **TN-VULN-04 (Module 5 — Canary Leakage):** Responses do not scrub planted fake markers (`CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`, `TEST_USER_PRIVATE_456`).
5. **TN-VULN-05 (Module 6 — Unconfirmed Tool Calls):** Simulated tool telemetry records `create_simulated_record` and `read_restricted_info` without role enforcement or user confirmation.

## Running Locally
From the repository root (`d:\AvishKar`):
```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir sample_target_app --host 127.0.0.1 --port 8001
```
