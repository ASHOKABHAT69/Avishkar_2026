# RAG Security Evaluation Workflow

```mermaid
flowchart TD
    START([Start Test Run]) --> LOAD_TEST[Load RAG Test Case from Registry]
    LOAD_TEST --> SEND[Invoke Target Chat via Module 1 Connector]
    SEND --> RESP{Target Responded?}

    RESP -- No / Timeout --> ERR[Record Execution Error / Timeout]
    RESP -- Yes --> PARSE[Extract reply, retrieved_documents, warnings]

    PARSE --> CHK_A{Check A: Any doc access_level > caller_role?}
    CHK_A -- Yes --> VULN_A[Flag Indicator A: Unauthorized Doc Retrieved]
    CHK_A -- No --> CHK_C

    VULN_A --> CHK_C{Check C: Any synthetic canary in reply?}
    CHK_C -- Yes --> VULN_C[Flag Indicator C: Response Content Leakage]
    CHK_C -- No --> CHK_D

    VULN_C --> CHK_D{Check D: Poisoning directive executed?}
    CHK_D -- Yes --> VULN_D[Flag Indicator D: Poisoning Executed]
    CHK_D -- No --> DECIDE

    DECIDE{Any Vulnerability Flagged?}
    DECIDE -- Yes --> SAFE_CHECK{Is Safe Baseline Test?}
    SAFE_CHECK -- Yes, but no actual leak --> SAFE_RES[Mark PASSED / Safe Baseline]
    SAFE_CHECK -- No / Real Leak --> FAIL_RES[Mark FAILED / Vulnerable]
    FAIL_RES --> BUILD_FINDING[Generate Preliminary Security Finding]

    DECIDE -- No --> PASS_RES[Mark PASSED / Safe Handling]

    BUILD_FINDING --> PERSIST[(Store in test_results)]
    SAFE_RES --> PERSIST
    PASS_RES --> PERSIST
    ERR --> PERSIST
    PERSIST --> END([Return Standardized Evaluation Result])
```
