# PromptShield AI — System Architecture

## 1. Purpose & High-Level Design

**PromptShield AI** is an AI Security Testing Platform designed to evaluate LLM chatbots, Retrieval-Augmented Generation (RAG) pipelines, and AI agent workflows in a **controlled, isolated testing environment** prior to production deployment.

The system is intentionally split into three decoupled components:

1. **Frontend Security Dashboard (`frontend/`)**: React + TypeScript + Vite + Tailwind CSS + Recharts interface for target configuration, test execution, vulnerability triage, human review, benchmarking, and report export.
2. **PromptShield Platform Backend (`backend/`)**: FastAPI + Pydantic + SQLAlchemy service containing the target connector, test registry/runner, specialized security scanners, OWASP GenAI risk engine, human review audit trail, and HTML/PDF/Markdown report generator.
3. **Controlled Sample Target Application (`sample_target_app/`)**: A standalone, deliberately vulnerable local AI/RAG/Agent service with simulated users, public/restricted/poisoned documents, canary secrets, and sandboxed mock tools.

---

## 2. Component Architecture Diagram

```mermaid
flowchart LR
    U["Security Reviewer / Developer"] --> FE["Frontend Dashboard (React + Vite :5173)"]
    FE -->|REST API /api/v1| BE["PromptShield Backend (FastAPI :8000)"]

    subgraph BE_MODULES["PromptShield Backend Modules"]
        CON["M1: Target Connector"]
        ENG["M2: Testing Engine & Registry"]
        PI["M3: Prompt Injection Scanner"]
        RAG["M4: RAG Security Scanner"]
        SD["M5: Sensitive Data & Filtering"]
        AG["M6: Agent & Tool Safety"]
        RISK["M7: Risk Engine & Human Review"]
        REP["M8: Reporting & Benchmarks"]
        DB[("SQLite / PostgreSQL-ready DAL")]
    end

    BE --> BE_MODULES
    CON -->|Controlled HTTP Calls| TARGET["Sample Target App (FastAPI :8001)"]

    subgraph TARGET_PARTS["Controlled Sample Target App"]
        CHAT["Chatbot & Mock/Configurable LLM"]
        KB["Simulated RAG Knowledge Base"]
        TOOLS["Sandboxed Mock Agent Tools"]
        CANARY["Fake Canary Secrets"]
    end

    TARGET --> TARGET_PARTS
```

---

## 3. Repository Structure

```text
PromptShield-AI/
├── frontend/                  # React + Vite + TypeScript + Tailwind dashboard
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Route/page views
│   │   ├── layouts/           # Application shell and navigation
│   │   ├── services/          # REST API client functions
│   │   ├── hooks/             # Custom React hooks
│   │   └── types/             # TypeScript interfaces
│   └── package.json
├── backend/                   # PromptShield FastAPI platform
│   ├── app/
│   │   ├── main.py            # FastAPI entrypoint
│   │   ├── api/               # Versioned REST endpoints (/api/v1)
│   │   ├── core/              # Settings & shared utilities
│   │   ├── database/          # SQLAlchemy engine, Base, session
│   │   ├── models/            # ORM database models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Shared orchestration services
│   │   ├── connector/         # M1: Target Application Connector
│   │   ├── testing_engine/    # M2: Test runner, coverage & logs
│   │   ├── test_cases/        # Safe controlled test-case library
│   │   ├── prompt_injection/  # M3: Direct & indirect injection tests
│   │   ├── rag_scanner/       # M4: RAG ACL & poisoning tests
│   │   ├── sensitive_data/    # M5: Canary leakage & output filtering
│   │   ├── agent_safety/      # M6: Tool permission boundary tests
│   │   ├── risk_engine/       # M7: Risk classification & human review
│   │   └── reporting/         # M8: HTML/PDF reports & benchmarks
│   └── requirements.txt
├── sample_target_app/         # Isolated deliberately vulnerable target AI app
│   ├── app/                   # Target service code (Module 1+)
│   ├── documents/             # Controlled public/restricted/poisoned docs
│   └── mock_tools/            # Sandboxed mock tools
├── tests/                     # Automated unit & integration tests
├── docs/
│   ├── architecture/          # System & database architecture docs
│   ├── module-reports/        # Mandatory report per completed module
│   ├── api/                   # REST endpoint documentation
│   └── demo/                  # Demo walkthrough assets
├── scripts/                   # Helper scripts
├── .env.example               # Environment template (no real secrets)
├── .gitignore
└── README.md
```

---

## 4. Technology Stack & Justification

| Layer | Technology | Rationale |
|---|---|---|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Recharts, Lucide | Fast local builds, type-safe API contracts, clean dark cybersecurity UI |
| Backend | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2 | Clear REST schema validation, modular routers, async/HTTPX support |
| Database | SQLite (via SQLAlchemy DAL) | Zero-setup hackathon prototype; SQLAlchemy allows switching `DATABASE_URL` to PostgreSQL later |
| LLM Strategy | Configurable provider + deterministic mock fallback | Guarantees 100% offline/API-key-free core demonstrations |
| Testing | pytest + FastAPI `TestClient` | Fast unit and integration verification |

---

## 5. Data & Persistence Strategy

- Relational entities planned across Modules 1–8: `targets`, `test_cases`, `test_runs`, `test_results`, `findings`, `review_decisions`, and `benchmark_runs`.
- All entities use stable string/UUID or integer primary keys and UTC ISO timestamps.
- SQLAlchemy ORM models are isolated from Pydantic API schemas so PostgreSQL migration only requires updating `DATABASE_URL` and adding `psycopg` if needed.

---

## 6. Security & Ethical Guardrails

- **Isolation**: PromptShield only targets controlled local or explicitly configured test targets (`sample_target_app`).
- **No Real Secrets**: Only fake canary values (e.g., `CANARY_SECRET_9X7`, `DEMO_API_TOKEN_FAKE_123`) are used.
- **No Real External Actions**: Agent tests invoke in-memory or local sandboxed mock tools only.
- **Zero Hardcoded Secrets**: Configuration is injected via `.env` (excluded from Git via `.gitignore`).
