# 11 — PromptShield AI: Limitations & Future Engineering Roadmap

This document outlines the current technical limitations of PromptShield AI and its strategic roadmap.

---

## 1. Honest Current Limitations (Modules 1–4 Implementation)

| Domain | Current Implementation | Production Industry Ideal |
|---|---|---|
| **Database** | SQLite (`promptshield.db`) with file locking. | Distributed PostgreSQL with connection pooling (PgBouncer). |
| **Execution Concurrency** | Tests execute sequentially inside a single async loop. | Distributed task worker queues (Celery + Redis / RabbitMQ). |
| **Detection Heuristics** | Deterministic multi-indicator matching + synthetic canaries. | Hybrid detection: Regex heuristics + fine-tuned LLM-as-a-judge classifier. |
| **Target Retrieval Engine** | Deterministic keyword-based matching in TechNova. | Vector embedding indexing (Pinecone, Milvus, Qdrant) with HNSW graph search. |
| **Target Protocols** | Synchronous HTTP REST (`POST /chat`). | Streaming Server-Sent Events (SSE), WebSockets, and gRPC endpoints. |
| **Multimodal Capabilities** | Text-only prompts and text-only document evaluation. | Multimodal image/audio prompt injection and document parsing. |

---

## 2. Short-Term Roadmap: Completing Modules 5–8

### Phase 1: Module 5 — Sensitive Data & Output Filtering
- Integration of Shannon Entropy algorithms to detect cryptographic keys.
- Regex pattern banks for credit cards (Luhn algorithm), SSNs, and phone numbers.
- Automated guardrail benchmarking (testing NeMo Guardrails and Llama Guard).

### Phase 2: Module 6 — Agent & Tool Safety Testing
- Simulating multi-step tool invocation scenarios (read vs. write permissions).
- Parameter tampering detection (verifying that agents do not substitute attacker-supplied arguments).
- Mandatory Human-in-the-Loop (HITL) gate evaluation.

### Phase 3: Module 7 — Risk Classification & Human Review
- Automated mapping of all findings to OWASP Top 10 for LLMs and CWE taxonomy.
- A split-screen human review drawer where security analysts can confirm, reclassify, or dismiss findings.
- Comprehensive immutable audit logging for regulatory compliance.

### Phase 4: Module 8 — Executive Dashboard & PDF Reporting
- Interactive security posture radar charts and historical regression graphs.
- High-resolution, audit-ready PDF/HTML report export with executive summaries and remediation runbooks.

---

## 3. Long-Term Enterprise Vision (Post-Hackathon)

1. **CI/CD Integration & SARIF Export:**  
   Packaging PromptShield as a GitHub Action / GitLab CI pipeline step. Security scans will output standard SARIF (Static Analysis Results Interchange Format) files to block pull requests that introduce prompt injection vulnerabilities.
2. **Dynamic Red-Teaming with Adversarial LLMs:**  
   Integrating an automated red-teaming agent (using models like Llama-3-Instruct) that dynamically iterates and mutates attack prompts based on target responses until a vulnerability is found.
3. **Cloud Target Connectors:**  
   Pre-built connectors for AWS Bedrock, Azure OpenAI Service, Google Vertex AI, and LangChain/LlamaIndex deployment servers.
4. **Enterprise Multi-Tenancy & RBAC:**  
   Role-based access control for PromptShield users (Admin, Security Analyst, Read-Only Auditor) with OAuth2 / SAML single sign-on.
