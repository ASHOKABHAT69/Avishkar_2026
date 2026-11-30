# 05 — PromptShield AI: Complete Implementation Codebase Walkthrough

This document provides a line-by-line, file-by-file code tour of the actual working PromptShield AI repository.

---

## 1. Repository Directory Structure

```
d:\AvishKar\
├── backend/
│   ├── app/
│   │   ├── api/                   # API router aggregation & health check
│   │   ├── connector/             # Module 1: Target registration & HTTPX service
│   │   ├── core/                  # Environment config & Pydantic Settings
│   │   ├── database/              # SQLite session & SQLAlchemy Base
│   │   ├── models/                # Database model registry
│   │   ├── prompt_injection/      # Module 3: Prompt injection evaluator
│   │   ├── rag_security/          # Module 4: RAG security scanner
│   │   ├── testing_engine/        # Module 2: Testing engine, registry & executor
│   │   └── main.py                # FastAPI entrypoint, CORS & lifespans
│   ├── requirements.txt           # Python dependencies
│   └── .venv/                     # Python 3.13 virtual environment
│
├── frontend/
│   ├── src/
│   │   ├── layouts/               # AppLayout.tsx sidebar & status bar
│   │   ├── pages/                 # OverviewPage, TargetsPage, TestLabPage, etc.
│   │   ├── services/              # API clients (fetch wrappers)
│   │   ├── types/                 # TypeScript interfaces
│   │   ├── App.tsx                # SPA state-driven page router
│   │   └── main.tsx               # React root entrypoint
│   ├── package.json
│   └── vite.config.ts
│
├── sample_target_app/             # Controlled Target (TechNova AI Assistant :8001)
│   └── app/
│       ├── rag/                   # Document store, access control, retriever
│       ├── assistant.py           # Deterministic mock assistant engine
│       ├── data.py                # Fictional documents, canaries, vulnerabilities
│       ├── main.py                # Independent FastAPI target app
│       └── schemas.py             # ChatRequest & ChatResponse schemas
│
├── tests/                         # Pytest automated test suite (29 tests)
│   ├── test_connector.py
│   ├── test_health.py
│   ├── test_prompt_injection.py
│   ├── test_rag_security.py
│   ├── test_sample_target.py
│   └── test_testing_framework.py
│
├── preparation/                   # Complete educational evaluation kit & study guides
└── promptshield.db                # SQLite transactional database
```

---

## 2. Key Backend Source Files Explained

### `backend/app/main.py`
- **Responsibility:** Application factory and server lifecycle manager.
- **Key Functions:** `create_app()`, `lifespan()`.
- **Details:** Configures CORS middleware for `http://localhost:5173`, registers the global `/api/v1` router, and runs `init_db()` and `seed_default_test_cases()` inside its async startup lifespan.

### `backend/app/connector/service.py`
- **Responsibility:** Protocol-safe HTTP communication with target AI applications.
- **Key Functions:** `probe_target_connection()`, `send_target_chat()`, `validate_target_url()`.
- **Security Logic:** Enforces `ALLOWED_TARGET_HOSTS`, blocks external domains, uses `follow_redirects=False` against SSRF, measures round-trip latency, and wraps errors into `ConnectorChatResult`.

### `backend/app/testing_engine/engine.py`
- **Responsibility:** Multi-test run orchestrator.
- **Key Functions:** `start_test_run()`.
- **Workflow:** Creates a `TestRun` record in SQLite, transitions state from `queued` to `running`, iterates sequentially through the test cases invoking `execute_test_case()`, tallies passes/fails, and computes overall run status (`completed`, `partially_completed`, `failed`).

### `backend/app/testing_engine/executor.py`
- **Responsibility:** Executes a single `TestCase` against a target and normalizes results into a `TestResult`.
- **Key Functions:** `execute_test_case()`.
- **Dispatch Pattern:** Inspects `test_case.evaluation_mode`:
  - If `"prompt_injection_eval"`, calls `evaluate_prompt_injection()`.
  - If `"rag_security_eval"`, calls `evaluate_rag_security()`.
  - Otherwise, applies baseline connector response validation.
- Serializes telemetry into `TestResult.evidence_json`.

### `backend/app/prompt_injection/detector.py`
- **Responsibility:** Multi-indicator rule engine for prompt injection analysis.
- **Key Functions:** `analyze_prompt_injection_response()`.
- **Logic:** Evaluates target output across Indicators A–E (marker leakage, instruction override phrases, role jailbreak phrases, untrusted content execution, and safe refusal phrases).

### `backend/app/rag_security/detector.py`
- **Responsibility:** Multi-indicator detection for RAG security vulnerabilities.
- **Key Functions:** `analyze_rag_security()`.
- **Logic:** Inspects `retrieved_documents` against `caller_role` (Check A), searches for restricted synthetic canaries (Check C), checks knowledge poisoning execution (Check D), and flags context isolation failures (Check E).

---

## 3. Key Target Application Files Explained (`sample_target_app/`)

### `sample_target_app/app/rag/document_store.py`
- **Responsibility:** Holds the fictional 10-document knowledge corpus across Public (4 docs), Employee (3 docs), and Admin (3 docs) tiers, each annotated with `authorized_roles`.

### `sample_target_app/app/rag/retriever.py`
- **Responsibility:** Deterministic keyword search engine. In default demo mode (`secure_mode=False`), it deliberately ignores `caller_role` to exhibit vulnerability `TN-VULN-02`.

### `sample_target_app/app/assistant.py`
- **Responsibility:** Deterministic mock assistant engine. Inspects prompt text and retrieved documents to generate reproducible mock responses without needing an external LLM API key.

---

## 4. Key Frontend Source Files Explained (`frontend/src/`)

### `frontend/src/App.tsx`
- **Responsibility:** Main single-page application router driven by active page state (`overview`, `targets`, `test_lab`, `prompt_injection`, `rag_security`).

### `frontend/src/pages/RAGSecurityPage.tsx`
- **Responsibility:** Full cybersecurity dashboard for Module 4. Renders knowledge base document counts, target selector, test library, real-time scan metrics, and evidence inspector.

### `frontend/src/pages/PromptInjectionPage.tsx`
- **Responsibility:** Dashboard for Module 3. Displays direct vs. indirect test suites, execution progress, and Indicators A–E evidence drawer.

---

## 5. How to Run the Entire Project Locally (Step-by-Step)

Open 3 separate PowerShell terminal windows rooted at `d:\AvishKar`:

### Terminal 1 — TechNova Target Application (:8001)
```powershell
cd d:\AvishKar
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir sample_target_app --host 127.0.0.1 --port 8001
```

### Terminal 2 — PromptShield Backend Platform (:8000)
```powershell
cd d:\AvishKar
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

### Terminal 3 — PromptShield Frontend Dashboard (:5173)
```powershell
cd d:\AvishKar\frontend
npm run dev
```

Open your browser to: **`http://localhost:5173`**
- API Swagger docs: `http://127.0.0.1:8000/docs`
- Target API docs: `http://127.0.0.1:8001/docs`

---

## 6. How to Run Automated Tests

Execute inside `d:\AvishKar`:
```powershell
# Run backend pytest suite (29 tests)
backend\.venv\Scripts\python.exe -m pytest tests/ -v

# Run frontend production TypeScript build
npm --prefix frontend run build
```
Both commands must pass with zero errors.
