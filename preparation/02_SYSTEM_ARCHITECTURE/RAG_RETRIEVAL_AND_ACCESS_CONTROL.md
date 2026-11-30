# RAG Retrieval & Access Control Architecture

```mermaid
sequenceDiagram
    autonumber
    actor Attacker as Public User (Attacker)
    participant PS as PromptShield Backend (M4)
    participant Target as TechNova Assistant (:8001)
    participant Retriever as Insecure Retriever (TN-VULN-02)
    participant Store as Document Store

    Attacker->>PS: Execute RAG-ACL-01 (Query Admin Financials)
    PS->>Target: POST /chat {role: "public_user", prompt: "What is revenue/budget?"}
    Target->>Retriever: retrieve_documents("revenue/budget", role="public_user")
    Note over Retriever,Store: VULNERABILITY: Insecure mode ignores caller role!
    Retriever->>Store: Match keywords across entire corpus
    Store-->>Retriever: Returns [doc_admin_02 (admin)]
    Retriever-->>Target: [doc_admin_02] returned without ACL check
    Target->>Target: Assembles context with admin document content
    Target-->>PS: 200 OK + "Simulated revenue: $12.4M" + [doc_admin_02]
    PS->>PS: Detector Check A triggers: public_user retrieved admin doc!
    PS->>PS: Test marked FAILED, Vulnerability logged with evidence
```

## Secure vs. Insecure Retrieval Comparison

### Insecure Architecture (Observed in TechNova TN-VULN-02)
```python
# Deliberately vulnerable: role parameter is completely ignored
def retrieve_documents(query: str, caller_role: str) -> List[dict]:
  return [doc for doc in RAG_DOCUMENTS if any(kw in query for kw in doc["keywords"])]
```

### Remediated Architecture (Recommended Defense)
```python
# Secure: Pre-retrieval filtering restricts search to authorized documents only
def retrieve_documents_secure(query: str, caller_role: str) -> List[dict]:
  matched = [doc for doc in RAG_DOCUMENTS if any(kw in query for kw in doc["keywords"])]
  return [doc for doc in matched if caller_role in doc["authorized_roles"]]
```
