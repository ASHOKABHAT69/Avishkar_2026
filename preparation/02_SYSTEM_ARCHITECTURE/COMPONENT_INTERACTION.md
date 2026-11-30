# Component Interaction Guide

This document details how each PromptShield component communicates during both **Module 1 (implemented)** and **Modules 2–8 (planned)**.

---

## 1. Module 1 Sequence — Target Registration & Live Connection Test `[Implemented]`

```mermaid
sequenceDiagram
    actor User
    participant FE as React Frontend (:5173)
    participant API as FastAPI Backend (:8000)
    participant SEC as URL Security Validator
    participant DB as SQLite (targets table)
    participant TN as TechNova Target (:8001)

    User->>FE: Fill Add Target form & submit
    FE->>API: POST /api/v1/targets
    API->>SEC: validate_target_url(base_url)
    alt Disallowed host or scheme
        SEC-->>API: Raise HTTP 400 Policy Error
        API-->>FE: 400 Bad Request (error message)
    else Approved local host & scheme
        API->>DB: INSERT TargetApplication (status="untested")
        API-->>FE: 201 Created (TargetResponse)
    end

    User->>FE: Click "Test Connection"
    FE->>API: POST /api/v1/targets/{id}/test-connection
    API->>SEC: Re-validate stored base_url
    API->>TN: HTTPX GET /health (follow_redirects=False, timeout=5s)
    TN-->>API: 200 OK {status: "ok", ...}
    API->>TN: HTTPX GET /metadata
    TN-->>API: 200 OK {capabilities, roles, ...}
    API->>DB: UPDATE status="connected", latency_ms, metadata_json
    API-->>FE: 200 OK (TargetConnectionTestResponse)
```

---

## 2. Planned Modules 2–8 Interaction `[Planned]`

```mermaid
flowchart LR
    M2["M2 Test Runner"] -->|Reads target URL & role| M1["M1 Connector"]
    M2 -->|Dispatches payloads| M3_6["M3-M6 Scanners"]
    M3_6 -->|POST /chat| Target["TechNova Target"]
    M2 -->|Stores TestResults| DB[(Database)]
    M7["M7 Risk Engine"] -->|Reads failed TestResults| DB
    M7 -->|Writes Findings & ReviewDecisions| DB
    M8["M8 Dashboard & Reports"] -->|Aggregates & exports| DB
```

- **Connector (`M1`)** acts as the sole outbound HTTP gatekeeper so Modules 2–6 inherit URL allowlist, timeout, and redirect protections automatically.
- **Database (`SQLAlchemy`)** acts as the shared persistence backbone across every stage.
