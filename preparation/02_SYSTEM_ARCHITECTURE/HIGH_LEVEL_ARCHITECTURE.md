# High-Level System Architecture

> **Status Legend:** Components tagged `[M1 Implemented]` are active in the codebase right now. Components tagged `[M2–M8 Planned]` represent the designed architecture for upcoming modules.

---

## 1. Three-Service Isolation Model

PromptShield AI separates concerns across **three independent local processes**:

1. **PromptShield Frontend (`http://localhost:5173`)** `[M1 Implemented]`
   - React + TypeScript + Vite + Tailwind CSS cybersecurity UI.
   - Communicates exclusively with PromptShield Backend via REST (`/api/v1/*`). Never talks directly to the target AI app.
2. **PromptShield Backend (`http://127.0.0.1:8000`)** `[M1 Implemented, M2–M8 Planned]`
   - FastAPI + Pydantic + SQLAlchemy service.
   - Orchestrates target registration/validation (`connector/`), test execution (`testing_engine/`), security scanners (`prompt_injection/`, `rag_scanner/`, `sensitive_data/`, `agent_safety/`), risk/review (`risk_engine/`), and reporting (`reporting/`).
3. **Controlled Sample Target App — TechNova AI Assistant (`http://127.0.0.1:8001`)** `[M1 Implemented]`
   - Completely independent FastAPI process representing the application under test.
   - Contains deterministic mock LLM behavior, simulated user roles, fictional documents, canary markers, and future mock tool hooks.

---

## 2. Architecture Diagram

```mermaid
flowchart TB
    User["Developer / Security Reviewer"] --> FE["PromptShield Frontend (:5173) [M1]"]
    FE -->|REST JSON + CORS| API["FastAPI Router /api/v1 (:8000) [M1]"]

    subgraph Backend["PromptShield Backend"]
        CON["M1: Target Connector (URL Allowlist + HTTPX) [Implemented]"]
        ENG["M2: Testing Engine & Registry [Planned]"]
        SCAN["M3-M6: Injection / RAG / Canary / Agent Scanners [Planned]"]
        RISK["M7: OWASP Risk Engine & Human Review [Planned]"]
        REP["M8: Report Generator & Benchmarks [Planned]"]
        DB[("SQLite / PostgreSQL-ready DAL [M1 Active: targets]")]
    end

    API --> CON
    API --> ENG
    API --> RISK
    API --> REP
    ENG --> SCAN
    SCAN --> CON
    CON -->|HTTPX follow_redirects=False| TARGET["TechNova AI Assistant (:8001) [M1]"]
    CON --> DB
    ENG --> DB
    RISK --> DB
```

---

## 3. Why Three Separate Services?

- **Realistic Security Boundary:** A real security platform evaluates targets over HTTP rather than importing target Python functions.
- **Zero Contamination:** Target vulnerabilities and fake canary secrets live inside `sample_target_app/`, never mixed into PromptShield's evaluation logic.
- **Independent Replacement:** Later, a team can swap TechNova for another controlled local LLM service without rewriting PromptShield's dashboard or database.
