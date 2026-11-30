# PromptShield AI — Technology Stack Guide

This guide explains every technology chosen for PromptShield AI, **why** we chose it, **where** it lives in the codebase, and **how** the pieces talk to each other.

---

## 1. Frontend Stack (`frontend/`)

| Technology | Why Chosen | Where Used | Status |
|---|---|---|---|
| **React 18** | Component-based UI ideal for multi-view security dashboards and stateful forms. | `frontend/src/App.tsx`, `pages/`, `layouts/` | Active |
| **TypeScript** | Catches API contract mismatches at compile time before runtime demos. | `frontend/src/types/` | Active |
| **Vite** | Instant dev server startup and fast production bundling. | `frontend/vite.config.ts` | Active |
| **Tailwind CSS** | Rapidly builds a clean dark-navy cybersecurity UI without bloated CSS files. | `frontend/tailwind.config.js`, `src/index.css` | Active |
| **Lucide React** | Crisp technical icons for status badges, navigation, and security alerts. | `AppLayout.tsx`, `OverviewPage.tsx`, `TargetsPage.tsx` | Active |
| **Recharts** | Clean React charting library for risk distributions and trends. | Installed in `package.json` for Module 8 | Planned (M8) |

---

## 2. Backend Stack (`backend/`)

| Technology | Why Chosen | Where Used | Status |
|---|---|---|---|
| **Python 3.13** | Standard ecosystem for AI/ML security tooling, FastAPI, and testing. | `backend/.venv` | Active |
| **FastAPI** | High-performance async REST framework with automatic OpenAPI (`/docs`) documentation. | `backend/app/main.py`, `api/`, `connector/router.py` | Active |
| **Pydantic v2 & `pydantic-settings`** | Strict input/output validation and type-safe `.env` loading. | `backend/app/core/config.py`, `connector/schemas.py` | Active |
| **SQLAlchemy 2.x** | Clean ORM layer so SQLite works locally today and PostgreSQL works later by changing `DATABASE_URL`. | `backend/app/database/session.py`, `connector/models.py` | Active |
| **HTTPX** | Modern async/sync HTTP client with granular timeouts and explicit `follow_redirects=False` control for SSRF safety. | `backend/app/connector/service.py` | Active |
| **pytest** | Simple, reliable automated unit and integration test runner. | `tests/` | Active |

---

## 3. Sample Target Application (`sample_target_app/`)

| Technology | Why Chosen | Where Used | Status |
|---|---|---|---|
| **FastAPI (Separate Process)** | Mirrors a real external AI microservice running on its own port (`8001`), proving PromptShield tests targets over HTTP rather than importing internal functions. | `sample_target_app/app/main.py` | Active (M1) |
| **Deterministic Mock LLM** | Guarantees 100% reproducible hackathon demos offline with zero paid API keys. | `sample_target_app/app/assistant.py` | Active (M1) |

---

## 4. Planned AI, RAG & Reporting Libraries (Modules 3–8)

- **RAG & Embeddings (Module 4):** Document loaders + lightweight vector store (e.g., FAISS or pure-Python TF-IDF/cosine fallback) + document-level role metadata.
- **Risk Mapping (Module 7):** OWASP GenAI Top 10 risk taxonomy mapping table.
- **Report Export (Module 8):** Structured Markdown + HTML/PDF generation (e.g., Jinja2 / WeasyPrint or ReportLab).

---

## 5. How Components Communicate

```text
Browser (http://localhost:5173)
   │  fetch() JSON over HTTP + CORS
   ▼
PromptShield Backend (http://127.0.0.1:8000)
   ├── SQLAlchemy ──► SQLite (promptshield.db)
   └── HTTPX (allowlist + timeout + no-redirect) ──► TechNova Sample Target (http://127.0.0.1:8001)
```
