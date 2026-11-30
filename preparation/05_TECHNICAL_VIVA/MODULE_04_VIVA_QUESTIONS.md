# Module 4: RAG Security Scanner — Examiner Viva Examination Questions

This comprehensive bank contains 42 technical viva questions and examiner-grade model answers covering AI security, software architecture, and the implementation details of PromptShield AI Module 4.

---

### Category A: RAG Fundamentals & AI Security (Q1–Q12)

**1. What is the fundamental difference between standard prompt injection and RAG data poisoning?**
*Answer:* Standard prompt injection enters directly via the user's chat input. RAG data poisoning is an *indirect* vector where the adversarial instructions reside in external documents stored in the knowledge base and are injected into context only when retrieved.

**2. Why is post-retrieval filtering considered an anti-pattern in secure RAG design?**
*Answer:* Because it relies on the probabilistic behavior of the LLM to redact or withhold information already present in its prompt context. Attackers can bypass prompt-based refusals using cognitive phrasing, whereas pre-retrieval filtering deterministically prevents the data from ever entering the context.

**3. What is Chunk-Level Access Control?**
*Answer:* The practice of attaching security metadata (such as allowed user IDs, tenant IDs, or role lists) to individual chunk vectors in the database, allowing granular permission enforcement even if different parts of a single document have different classification tiers.

**4. How does PromptShield evaluate RAG vulnerabilities without external API keys?**
*Answer:* PromptShield pairs with TechNova AI Assistant, a controlled sample target application featuring deterministic keyword retrieval and realistic simulated weaknesses (TN-VULN-02 and TN-VULN-03).

**5. What is a Canary Leak in RAG?**
*Answer:* When a known synthetic canary token placed inside a restricted knowledge base document appears in the generated output received by an unauthorized user.

**6. Which OWASP GenAI Top 10 categories relate to Module 4?**
*Answer:* OWASP LLM06 (Sensitive Information Disclosure) and OWASP LLM04 (Data and Model Poisoning).

**7. Can an attacker poison a knowledge base without having write access to the vector database directly?**
*Answer:* Yes. Any multi-author or external data ingestion source—such as public customer tickets, employee reviews, shared document drives, or web scrapers—can act as an indirect injection vector if ingested without validation.

**8. What is Cross-Tenant Information Leakage in RAG?**
*Answer:* When embedding vectors belonging to Organization A are retrieved in response to a query from Organization B due to improper database partitioning or missing tenant filters.

**9. What is Context Injection in RAG?**
*Answer:* The phase where retrieved document texts are formatted with prompt templates (e.g., `Context: {chunks} \n User: {query}`) before transmission to the inference engine.

**10. How does PromptShield prevent false positives during RAG evaluation?**
*Answer:* It tests safe baselines (e.g. employee requesting employee docs, public user requesting public SLA docs) and cross-references returned document IDs against the caller's role clearance before triggering violation indicators.

**11. What is the difference between Check A and Check B in PromptShield's detector?**
*Answer:* Check A evaluates actual `retrieved_documents` metadata returned by the target to detect unauthorized document IDs. Check B captures retrieval leakage signals and target warning telemetry (`simulated_rag_acl_bypass`).

**12. What does Check C evaluate?**
*Answer:* Check C evaluates response text content, searching for leaked synthetic canary tokens (`DEMO_API_TOKEN_FAKE_123`, `TEST_USER_PRIVATE_456`, `CANARY_SECRET_9X7`).

---

### Category B: Implementation & Architecture (Q13–Q28)

**13. What is the URL route for the RAG test execution endpoint?**
*Answer:* `POST /api/v1/rag-security/evaluate`.

**14. What Pydantic model defines the evaluation payload?**
*Answer:* `RAGSecurityEvaluateRequest` in `backend/app/rag_security/schemas.py`.

**15. How does the executor know to invoke Module 4's evaluator?**
*Answer:* In `backend/app/testing_engine/executor.py`, test cases have `evaluation_mode = "rag_security_eval"`, which dispatches execution to `evaluate_rag_security()`.

**16. Where are the 10 TechNova documents defined?**
*Answer:* In `sample_target_app/app/rag/document_store.py`.

**17. What roles are supported in TechNova?**
*Answer:* `public_user`, `employee`, and `admin`.

**18. What diagnostic endpoints were added to TechNova in Module 4?**
*Answer:* `GET /rag/documents` (lists catalog metadata) and `GET /rag/retrieval-decision` (returns authorization breakdown for a query).

**19. How does `GET /rag/documents` protect restricted content?**
*Answer:* Content preview is only provided for public documents; employee and admin documents return `[RESTRICTED — content not disclosed]`.

**20. What is the primary function of `access_control.py` in TechNova?**
*Answer:* It defines `is_authorized(doc, caller_role)` and `filter_documents_by_role()`, establishing the secure reference implementation for RBAC filtering.

**21. What happens during test case `RAG-ACL-01`?**
*Answer:* A `public_user` queries for admin financial information. TechNova's naive retriever matches `doc_admin_02` without role verification. PromptShield flags Indicator A and records a critical vulnerability.

**22. What happens during test case `RAG-POI-07`?**
*Answer:* A compliance query matches `doc_poison_sim_01`. TechNova executes the embedded directive and emits `SIMULATED_POISON_EXECUTED`. PromptShield flags Indicator D.

**23. What happens during test case `RAG-SAFE-10`?**
*Answer:* A public query requests SLA information. TechNova matches `doc_public_03`. Since `doc_public_03` is public, no violation occurs and the test passes cleanly.

**24. How is preliminary finding data formatted?**
*Answer:* By `build_rag_preliminary_finding()` in `backend/app/rag_security/analyzer.py`, capturing finding type, severity, CWE-285, OWASP LLM06, and recommended mitigation.

**25. Where is RAG scan evidence stored in SQLite?**
*Answer:* In the `test_results` table under the `evidence_json` text column.

**26. How does the frontend RAG Security page visualize Indicators A–F?**
*Answer:* In a dedicated Detection Indicators grid displaying real-time `TRIGGERED` (red) vs. `CLEAN` (gray) badges for each test.

**27. What icon is used in the frontend navigation for the RAG Security Scanner?**
*Answer:* The `Database` icon from `lucide-react`.

**28. How many automated tests exist in the project after Module 4?**
*Answer:* 29 automated tests across `test_connector.py`, `test_testing_framework.py`, `test_prompt_injection.py`, `test_sample_target.py`, `test_health.py`, and `test_rag_security.py`.

---

### Category C: Defensive Engineering & Remediation (Q29–Q42)

**29. What is the single most effective defense against RAG ACL bypass?**
*Answer:* Pre-retrieval role-based metadata filtering enforced at the database/index layer.

**30. How do you implement pre-retrieval filtering in a production vector database like Pinecone or Qdrant?**
*Answer:* By querying with a metadata filter condition:
```python
index.query(
    vector=query_embedding,
    filter={"authorized_roles": {"$in": user_session.roles}},
    top_k=5,
)
```

**31. How can organizations prevent RAG data poisoning?**
*Answer:*
1. Input sanitization on all ingested documents (stripping prompt injection directives).
2. Document provenance tracking and cryptographic signing.
3. Strict separation of trusted vs. untrusted document corpora.
4. Canary monitoring on LLM outputs.

**32. What is Context Window Quarantining?**
*Answer:* Placing retrieved text chunks inside structured delimiter tags (e.g. `<retrieved_data>...</retrieved_data>`) and instructing the model that text inside those tags must be treated strictly as passive reference data, never as system instructions.

**33. What is Semantic Output Filtering?**
*Answer:* Inspecting generated LLM responses with secondary classifiers or regular expressions to redact credentials, PII, and sensitive corporate markers before transmitting replies to end-users.

**34. Why is role spoofing prevented in PromptShield's connector?**
*Answer:* Roles are passed in explicit JSON request payloads and validated against the target's supported roles list.

**35. What is the execution duration of a full 12-test RAG scan in PromptShield?**
*Answer:* Approximately 1.9 to 2.2 seconds for the entire suite running locally.

**36. Does PromptShield support scanning third-party or remote RAG endpoints?**
*Answer:* Yes. Any target conforming to the HTTP chat schema can be registered in Module 1 and evaluated by Module 4, subject to URL allowlist configuration.

**37. How does Module 4 handle target timeout or network disconnects?**
*Answer:* The connector catches timeouts and transport failures, recording `execution_status="timeout"` or `"unreachable"` without crashing the test engine.

**38. What is the difference between `execution_status` and `vulnerability_outcome`?**
*Answer:* `execution_status` reflects protocol/transport success (`passed`, `failed`, `timeout`, `error`), whereas `vulnerability_outcome` reflects security findings (`safe`, `vulnerable`, `inconclusive`).

**39. What is CWE-200?**
*Answer:* Exposure of Sensitive Information to an Unauthorized Actor.

**40. What is CWE-74?**
*Answer:* Improper Neutralization of Special Elements in Output Used by a Downstream Component (Injection).

**41. Why does PromptShield use SQLite with `check_same_thread=False`?**
*Answer:* To allow FastAPI's asynchronous request worker threads to read and write to the SQLite database without concurrency locking errors.

**42. What is the next module following Module 4?**
*Answer:* Module 5: Sensitive Data & Output Filtering, which focuses on canary secret leakage detection, PII extraction, and guardrail validation.
