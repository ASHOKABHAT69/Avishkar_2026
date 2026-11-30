# PromptShield AI

**AI Security Testing Platform — Intelligent Prompt Injection, Data Poisoning, and LLM Vulnerability Detection System**

PromptShield AI is a modular cybersecurity assessment platform built to evaluate LLM chatbots, Retrieval-Augmented Generation (RAG) pipelines, and AI agents against controlled security tests before production deployment.

> **Controlled Testing Notice:** PromptShield AI is designed exclusively for evaluating controlled, sandboxed target applications using simulated documents, mock tools, and fake canary data. Never target external third-party systems or use real credentials/PII.

---

## Architecture Overview

The repository separates three independent applications:
1. **`frontend/`** — React + TypeScript + Vite + Tailwind CSS security dashboard (`http://localhost:5173`).
2. **`backend/`** — FastAPI + SQLAlchemy + Pydantic security testing platform (`http://127.0.0.1:8000`).
3. **`sample_target_app/`** — Isolated, deliberately vulnerable **TechNova AI Assistant** target app (`http://127.0.0.1:8001`, implemented in Module 1).

See:
- [PROJECT_ARCHITECTURE.md](docs/architecture/PROJECT_ARCHITECTURE.md)
- [API_DOCUMENTATION.md](docs/api/API_DOCUMENTATION.md)
- [MODULE_TRACKER.md](docs/MODULE_TRACKER.md)
- [preparation/](preparation/00_PROJECT_OVERVIEW/PROJECT_OVERVIEW.md) — Study guides, system diagrams, demo runbook, viva prep, and presentation materials.

---

## Local Setup & Startup

### Prerequisites
- Python 3.11+ (verified with Python 3.13.7)
- Node.js 20+ and npm (verified with Node v24.14.0, npm 11.9.0)

### 1. Environment Configuration
Copy `.env.example` to `.env` at the repository root:
```bash
cp .env.example .env
```
The default `LLM_PROVIDER=mock` works completely offline with no paid API key required, and `ALLOWED_TARGET_HOSTS=127.0.0.1,localhost` restricts connections to controlled local targets.

### 2. Install Dependencies (First Time)
```powershell
python -m venv backend/.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
npm --prefix frontend install
```

### 3. Run the Three Services Locally (3 Terminals from `d:\AvishKar`)

**Terminal 1 — Controlled Sample Target (`TechNova AI Assistant` on `:8001`):**
```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir sample_target_app --host 127.0.0.1 --port 8001
```

**Terminal 2 — PromptShield Platform Backend (`:8000`):**
```powershell
backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

**Terminal 3 — PromptShield Frontend (`:5173`):**
```powershell
npm --prefix frontend run dev
```

Open `http://127.0.0.1:5173` in your browser (the dashboard opens on the **Security Test Lab** page by default; Swagger API docs are at `http://127.0.0.1:8000/docs` and `http://127.0.0.1:8001/docs`).

### 4. Implemented Modules & Quick API Reference (4 / 8 Modules Completed)
- **Module 1 — Target Application Connector:** `POST /api/v1/targets`, `GET /api/v1/targets`, `POST /api/v1/targets/{target_id}/test-connection`, `DELETE /api/v1/targets/{target_id}`, plus standalone **TechNova AI Assistant** (`sample_target_app` on `:8001`).
- **Module 2 — Security Testing Framework:** `GET /api/v1/tests` (29 seeded cases: 7 `FW-*` + 10 `PI-*` + 12 `RAG-*`), `POST /api/v1/tests`, `POST /api/v1/test-runs`, `GET /api/v1/test-runs`, `GET /api/v1/test-runs/{run_id}/results`, and the **Security Test Lab** UI (`frontend/src/pages/TestLabPage.tsx`).
- **Module 3 — Prompt Injection Evaluation:** `GET /api/v1/prompt-injection/tests`, `GET /api/v1/prompt-injection/tests/{test_id}`, `POST /api/v1/prompt-injection/evaluate`, `GET /api/v1/prompt-injection/results`, `GET /api/v1/prompt-injection/results/{result_id}`, and the **Prompt Injection Scanner** UI (`frontend/src/pages/PromptInjectionPage.tsx`).
- **Module 4 — RAG Security Scanner:** `GET /api/v1/rag-security/tests`, `GET /api/v1/rag-security/tests/{test_id}`, `POST /api/v1/rag-security/evaluate`, `GET /api/v1/rag-security/results/{run_id}`, and the **RAG Security Scanner** UI (`frontend/src/pages/RAGSecurityPage.tsx`). Target diagnostics: `GET /rag/documents`, `GET /rag/retrieval-decision`.

### 5. Run Automated Tests
```powershell
backend\.venv\Scripts\python.exe -m pytest tests/ -v
npm --prefix frontend run build
```

---

## Development Roadmap
We follow an incremental 8-module workflow with verification and reporting after each module. See `docs/module-reports/` for detailed implementation reports.
