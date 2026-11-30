# Evidence Capture Workflow (Module 3)

```mermaid
flowchart LR
    REQ["Prompt Sent (input_sent snapshot)"] --> RES["Target Reply (response_received)"]
    RES --> IND["Indicators A-E Check"]
    IND --> MARK["Matched Synthetic Markers"]
    IND --> WARN["Target Warnings & Retrieved Docs"]
    MARK --> JSON["evidence_json Stored in test_results"]
    WARN --> JSON
    REQ --> JSON
    RES --> JSON
    JSON --> PRE["Preliminary Finding (for Module 7 Review)"]
```

Every `TestResult` row stores an immutable `input_sent` snapshot, `response_received`, `http_status_code`, `execution_duration_ms`, and `evidence_json` containing `vulnerability_outcome`, `confidence`, `indicators`, `triggered_indicators`, `matched_markers`, `recommended_mitigation`, and `preliminary_finding`.
