# Module 4: RAG Security Scanner — End-to-End Data Flow

```mermaid
flowchart LR
    subgraph Client ["Frontend Client"]
        ACTION["Click 'Execute RAG Security Scan'"]
        VIEW["Evidence & Indicator Inspector"]
    end

    subgraph API ["FastAPI Backend"]
        EVAL_ENDPOINT["POST /api/v1/rag-security/evaluate"]
        ENGINE_RUN["start_test_run()"]
        DETECTOR["analyze_rag_security()"]
        PERSIST_STEP["Commit to SQLite DB"]
    end

    subgraph Target ["TechNova AI Target"]
        TARGET_CHAT["POST /chat"]
        RETRIEVER["Deterministic Keyword Retriever"]
        STORE["Knowledge Base (10 Docs)"]
    end

    ACTION --> EVAL_ENDPOINT
    EVAL_ENDPOINT --> ENGINE_RUN
    ENGINE_RUN --> TARGET_CHAT
    TARGET_CHAT --> RETRIEVER
    RETRIEVER --> STORE
    STORE --> RETRIEVER
    RETRIEVER --> TARGET_CHAT
    TARGET_CHAT --> ENGINE_RUN
    ENGINE_RUN --> DETECTOR
    DETECTOR --> PERSIST_STEP
    PERSIST_STEP --> EVAL_ENDPOINT
    EVAL_ENDPOINT --> VIEW
```
