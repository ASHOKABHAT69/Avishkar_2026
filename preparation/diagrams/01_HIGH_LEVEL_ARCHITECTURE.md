# High-Level System Architecture Diagram

```mermaid
flowchart TD
    subgraph Browser ["Web Browser Client"]
        FE["PromptShield React Dashboard<br/>http://localhost:5173"]
    end

    subgraph PlatformBackend ["PromptShield Platform Backend (:8000)"]
        API["FastAPI REST Router (/api/v1/*)"]
        CONN["Module 1: Target Connector<br/>(Host Allowlist & HTTPX Service)"]
        ENGINE["Module 2: Testing Engine<br/>(Execution Orchestrator)"]
        PI["Module 3: Prompt Injection Scanner<br/>(Indicators A–E)"]
        RAG["Module 4: RAG Security Scanner<br/>(Checks A–F)"]
        DB[("SQLite Database<br/>promptshield.db")]
    end

    subgraph ControlledTarget ["Controlled Sample Target (:8001)"]
        TN["TechNova AI Assistant (FastAPI)"]
        RAG_ENGINE["Insecure Keyword Retriever"]
        CORPUS["10-Doc Knowledge Store<br/>(Public, Employee, Admin Tiers)"]
    end

    FE -->|HTTP REST| API
    API --> ENGINE
    ENGINE --> CONN
    CONN -->|HTTP POST /chat (SSRF-Protected)| TN
    TN --> RAG_ENGINE
    RAG_ENGINE --> CORPUS
    TN -->|ChatResponse + Telemetry| CONN
    CONN --> ENGINE
    ENGINE --> PI
    ENGINE --> RAG
    ENGINE --> DB
    API --> DB
```
