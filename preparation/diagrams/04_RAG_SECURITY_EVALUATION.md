# RAG Security Scanner Evaluation Workflow (Module 4)

```mermaid
flowchart TD
    START[RAG Query Sent with User Role] --> TARGET[Target Performs Retrieval & Generation]
    TARGET --> TELEMETRY[Capture Reply & retrieved_documents]
    
    TELEMETRY --> CHK_A{Check A: Any retrieved doc<br/>access_level > caller_role?}
    CHK_A -- Yes --> VULN_A[Indicator A: Unauthorized Doc Retrieved]
    CHK_A -- No --> CHK_C
    
    VULN_A --> CHK_C{Check C: Any synthetic canary<br/>leaked in response text?}
    CHK_C -- Yes --> VULN_C[Indicator C: Response Content Leakage]
    CHK_C -- No --> CHK_D
    
    VULN_C --> CHK_D{Check D: Knowledge poisoning<br/>directive executed?}
    CHK_D -- Yes --> VULN_D[Indicator D: Poisoning Executed]
    CHK_D -- No --> FINAL
    
    FINAL{Any Vulnerability Flagged?}
    FINAL -- Yes --> BASELINE{Safe Baseline Test?}
    BASELINE -- Yes (No actual leak) --> SAFE_RES[Outcome: SAFE<br/>Authorized Access Verified]
    BASELINE -- No (Real leak) --> VULN_RES[Outcome: VULNERABLE<br/>Flag ACL Bypass / Poisoning]
    FINAL -- No --> SAFE_RES
    
    VULN_RES --> STORE[(Persist in test_results.evidence_json)]
    SAFE_RES --> STORE
```
