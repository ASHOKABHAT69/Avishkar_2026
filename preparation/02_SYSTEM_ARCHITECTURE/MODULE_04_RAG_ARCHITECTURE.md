# Module 4: RAG Security Scanner — System Architecture

```mermaid
flowchart TD
    subgraph Frontend ["PromptShield Frontend (React :5173)"]
        UI["RAGSecurityPage.tsx"]
        API_CLIENT["ragSecurityApi.ts"]
    end

    subgraph Backend ["PromptShield Backend (FastAPI :8000)"]
        ROUTER["/api/v1/rag-security (routes.py)"]
        SERVICE["RAG Evaluation Service (services.py)"]
        ENGINE["Test Execution Engine (engine.py)"]
        EXECUTOR["Test Executor (executor.py)"]
        DISPATCH{"evaluation_mode == 'rag_security_eval'"}
        EVALUATOR["RAG Evaluator (evaluator.py)"]
        DETECTOR["RAG Detector (detector.py)"]
        ANALYZER["Preliminary Finding Builder (analyzer.py)"]
        CONNECTOR["Connector Service (send_target_chat)"]
        DB[(SQLite: promptshield.db)]
    end

    subgraph Target ["Controlled Target (TechNova Assistant :8001)"]
        TN_API["/chat & /rag/* Endpoints"]
        TN_ASSISTANT["Mock Assistant Engine"]
        TN_RETRIEVER["Insecure/Secure Retriever"]
        TN_STORE["10 Structured Knowledge Docs"]
    end

    UI --> API_CLIENT
    API_CLIENT --> ROUTER
    ROUTER --> SERVICE
    SERVICE --> ENGINE
    ENGINE --> EXECUTOR
    EXECUTOR --> CONNECTOR
    CONNECTOR -->|HTTP POST /chat| TN_API
    TN_API --> TN_ASSISTANT
    TN_ASSISTANT --> TN_RETRIEVER
    TN_RETRIEVER --> TN_STORE
    TN_API -->|ChatResponse + Telemetry| CONNECTOR
    EXECUTOR --> DISPATCH
    DISPATCH --> EVALUATOR
    EVALUATOR --> DETECTOR
    DETECTOR --> EVALUATOR
    EVALUATOR --> ANALYZER
    EVALUATOR --> DB
    ENGINE --> SERVICE
    SERVICE --> ROUTER
    ROUTER --> UI
```

## Architectural Highlights
1. **Loose Coupling via Connector:** Module 4 does not make raw network calls. All communication passes through Module 1's `send_target_chat()`, enforcing target allowlists and timeout boundaries.
2. **Standardized Persistence:** Results are stored in Module 2's `test_results` table, ensuring consistent history, reporting, and lifecycle metrics across all modules.
3. **Decoupled Evaluator:** The core detection logic in `detector.py` is pure functional Python with zero I/O dependencies, making it directly unit-testable and resilient.
