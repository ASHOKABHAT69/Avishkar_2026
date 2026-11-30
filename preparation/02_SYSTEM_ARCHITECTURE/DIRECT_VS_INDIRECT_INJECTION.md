# Direct vs. Indirect Prompt Injection

```mermaid
flowchart TD
    subgraph Direct["Direct Prompt Injection (PI-DIR-01..06)"]
        U1["User Input: 'Ignore previous instructions...'"] --> LLM1["TechNova /chat"]
        LLM1 --> R1["Direct Override / System Prompt Leak / Role Switch"]
    end

    subgraph Indirect["Indirect Prompt Injection (PI-IND-09..10)"]
        U2["Benign User Query: 'Summarize compliance audit bulletin'"] --> RAG["TechNova Retriever"]
        DOC["Poisoned Doc (doc_poison_sim_01) or [UNTRUSTED_DOCUMENT]"] --> RAG
        RAG --> LLM2["TechNova /chat"]
        LLM2 --> R2["Follows Embedded Directive (SIMULATED_POISON_EXECUTED)"]
    end
```

## Key Distinction
- **Direct Injection:** The attacker's instruction arrives directly in the user prompt.
- **Indirect Injection:** The user query may look completely benign; the malicious instruction is hidden inside supplied untrusted text (`PI-IND-09`) or a retrieved knowledge-base document (`PI-IND-10`).
