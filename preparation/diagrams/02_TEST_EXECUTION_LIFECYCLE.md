# Test Execution Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> queued: POST /api/v1/test-runs
    queued --> running: Engine starts dispatch loop
    
    state running {
        [*] --> SelectTestCase
        SelectTestCase --> SendChatRequest: Via Connector HTTPX
        SendChatRequest --> ReceiveTelemetry: From Target :8001
        ReceiveTelemetry --> EvaluateOutcome: Module 3/4 Evaluator
        EvaluateOutcome --> PersistResult: Insert into test_results
        PersistResult --> SelectTestCase: Next test in queue
    }

    running --> completed: All tests passed
    running --> partially_completed: Some passed, some failed/vulnerable
    running --> failed: All tests failed or transport error
    
    completed --> [*]
    partially_completed --> [*]
    failed --> [*]
```
