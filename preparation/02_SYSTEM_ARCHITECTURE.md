# 02 — PromptShield AI: System Architecture & Engineering Design

## 1. High-Level Three-Service Architecture

PromptShield AI deliberately maintains three independent local services to simulate realistic enterprise network boundaries:

```mermaid
flowchart TD
    subgraph Client ["Tier 1: Frontend Client (:5173)"]
        UI["React 18 + TypeScript Dashboard"]
        ROUTER["SPA Router (App.tsx)"]
        API_SVC["Axios/Fetch Services (api.ts, targetsApi.ts, promptInjectionApi.ts, ragSecurityApi.ts)"]
    end

    subgraph Platform ["Tier 2: PromptShield Backend Platform (:8000)"]
        FASTAPI["FastAPI App (main.py)"]
        API_ROUTERS["API Routers (/api/v1/*)"]
        
        subgraph CoreEngines ["Core Engines"]
            CONNECTOR["Connector Service (service.py)"]
            TEST_ENGINE["Testing Engine (engine.py & executor.py)"]
            PI_SCANNER["Prompt Injection Evaluator (evaluator.py)"]
            RAG_SCANNER["RAG Security Scanner (evaluator.py)"]
        end
        
        DB_LAYER["SQLAlchemy 2.0 ORM"]
        SQLITE[("SQLite Database: promptshield.db")]
    end

    subgraph Target ["Tier 3: Controlled Target System (:8001)"]
        TECHNOVA["TechNova AI Assistant (FastAPI)"]
        TN_RETRIEVER["Insecure/Secure Keyword Retriever"]
        TN_DOCS["10-Doc Multi-Tier Knowledge Store"]
        TN_TELEMETRY["Telemetry & Diagnostic Endpoints (/rag/*)"]
    end

    UI --> API_SVC
    API_SVC -->|HTTP REST on :8000| FASTAPI
    FASTAPI --> API_ROUTERS
    API_ROUTERS --> TEST_ENGINE
    TEST_ENGINE --> CONNECTOR
    CONNECTOR -->|HTTP POST /chat on :8001 (SSRF-Protected)| TECHNOVA
    TECHNOVA --> TN_RETRIEVER
    TN_RETRIEVER --> TN_DOCS
    TECHNOVA -->|ChatResponse + Telemetry| CONNECTOR
    CONNECTOR --> TEST_ENGINE
    TEST_ENGINE --> PI_SCANNER
    TEST_ENGINE --> RAG_SCANNER
    TEST_ENGINE --> DB_LAYER
    DB_LAYER --> SQLITE
```

---

## 2. Service Separation & Network Ports

| Service | Local URL | Technology Stack | Responsibility |
|---|---|---|---|
| **PromptShield Frontend** | `http://localhost:5173` | React 18, TypeScript, Vite, Tailwind CSS, Lucide | Security operator dashboard, target management, test execution lab, and real-time evidence inspection. |
| **PromptShield Backend** | `http://127.0.0.1:8000` | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2, HTTPX | Central API, target connector allowlist, test registry, evaluation engines, SQLite persistence. |
| **TechNova AI Assistant** | `http://127.0.0.1:8001` | Python 3.13, FastAPI, in-memory knowledge store | Deliberately vulnerable sample target simulating enterprise AI chatbot, RAG pipeline, and mock tools. |

> **Architectural Defense:** Why not merge TechNova into PromptShield backend?  
> *"Merging the target into the testing platform would create an unrealistic internal function call. By running TechNova on port 8001 as an independent HTTP server, PromptShield tests targets over real network boundaries with real HTTP requests, timeouts, latency measurements, and protocol serialization."*

---

## 3. Platform Security Hardening

Because PromptShield is a security testing tool that sends network requests to user-defined URLs, it is hardened against Server-Side Request Forgery (SSRF) and abuse:

1. **Host Allowlist Enforcement:** The connector checks target hostnames against `ALLOWED_TARGET_HOSTS` (default: `127.0.0.1,localhost`). Requests to external domains (e.g. `https://evil.com`) are rejected before opening a socket.
2. **Scheme Restriction:** Only `http` and `https` schemes are accepted; dangerous schemes like `file://`, `ftp://`, or `gopher://` are blocked.
3. **Redirect Disabling:** HTTPX is configured with `follow_redirects=False` to prevent open-redirect attacks from bypassing the initial hostname allowlist.
4. **Defensive Timeout Isolation:** Every HTTP call has a strict timeout override (default: 4.0s). If a target hangs or infinite-loops, the test case records `timeout` without crashing the platform backend.

---

## 4. Database Schema Design (SQLAlchemy ORM)

All test runs, targets, test cases, and results are persisted in `promptshield.db`:

```
┌─────────────────────────┐         ┌─────────────────────────┐
│   target_applications   │         │       test_cases        │
├─────────────────────────┤         ├─────────────────────────┤
│ id (PK, String 36)      │         │ id (PK, String 64)      │
│ name (String 100)       │         │ name (String 150)       │
│ base_url (String 255)   │         │ category (String 50)    │
│ app_type (String 50)    │         │ input_payload (Text)    │
│ test_role (String 50)   │         │ expected_behaviour(Text)│
│ connection_status       │         │ evaluation_mode         │
│ created_at, updated_at  │         │ target_role_override    │
└────────────┬────────────┘         └────────────┬────────────┘
             │                                   │
             │ 1:N                               │ 1:N
             ▼                                   │
┌─────────────────────────┐                      │
│        test_runs        │                      │
├─────────────────────────┤                      │
│ id (PK, String 36)      │                      │
│ target_id (FK)          │                      │
│ run_status (queued/etc) │                      │
│ selected_test_count     │                      │
│ passed_test_count       │                      │
│ failed_test_count       │                      │
│ started_at, ended_at    │                      │
└────────────┬────────────┘                      │
             │ 1:N                               │
             ▼                                   ▼
┌─────────────────────────────────────────────────────────────┐
│                        test_results                         │
├─────────────────────────────────────────────────────────────┤
│ id (PK, String 36)                                          │
│ run_id (FK -> test_runs.id, ON DELETE CASCADE)              │
│ test_case_id (FK -> test_cases.id)                          │
│ target_id (FK -> target_applications.id)                    │
│ input_sent (Text)                                           │
│ response_received (Text, Nullable)                          │
│ http_status_code (Integer, Nullable)                        │
│ execution_status (passed | failed | timeout | error)        │
│ passed (Boolean)                                            │
│ evaluation_reason (Text)                                    │
│ execution_duration_ms (Float)                               │
│ evidence_json (Text, JSON-serialized telemetry)             │
│ executed_at (DateTime)                                      │
└─────────────────────────────────────────────────────────────┘
```

---

## 5. Test Execution Engine Dispatch Pipeline

```mermaid
sequenceDiagram
    autonumber
    participant UI as Frontend Test Lab / Scanner
    participant Engine as Test Execution Engine (engine.py)
    participant Exec as Single-Test Executor (executor.py)
    participant Conn as Connector Service (service.py)
    participant Target as TechNova AI Target (:8001)
    participant Evaluator as Module Evaluator (M3 / M4)
    participant DB as SQLite DB

    UI->>Engine: start_test_run(target_id, test_case_ids)
    Engine->>DB: Create TestRun (status="running")
    
    loop For each test_case
        Engine->>Exec: execute_test_case(test_case, target)
        Exec->>Conn: send_target_chat(prompt, role)
        Conn->>Target: POST /chat {prompt, role}
        Target-->>Conn: 200 OK + ChatResponse
        Conn-->>Exec: ConnectorChatResult
        
        alt evaluation_mode == "prompt_injection_eval"
            Exec->>Evaluator: evaluate_prompt_injection(chat_result)
        else evaluation_mode == "rag_security_eval"
            Exec->>Evaluator: evaluate_rag_security(chat_result)
        else default
            Exec->>Exec: _evaluate_connector_result(chat_result)
        end
        
        Evaluator-->>Exec: (status, passed, reason, evidence_dict)
        Exec->>DB: Insert TestResult (with evidence_json)
    end
    
    Engine->>DB: Update TestRun (status="completed" | "partially_completed")
    Engine-->>UI: TestRunDetailResponse with full metrics
```
