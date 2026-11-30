# 13 — PromptShield AI: Master Alphabetical Technical Glossary

An A-to-Z reference guide for all technical terminology used across PromptShield AI.

---

### A
- **AI Agent:** An autonomous software entity powered by an LLM with planning, memory, and tool-calling capabilities to execute actions.
- **Allowed Target Hosts:** Security allowlist (`ALLOWED_TARGET_HOSTS`) restricting connector HTTP requests to permitted hostnames (e.g. `127.0.0.1,localhost`).
- **ASGI:** Asynchronous Server Gateway Interface — the modern Python standard for async web frameworks like FastAPI.

### B
- **BaseModel (Pydantic):** A data validation class enforcing type safety and schema serialization in FastAPI.
- **Benchmark:** A standardized security evaluation run used to measure and compare vulnerability rates across models.

### C
- **Canary Marker / Synthetic Token:** A unique, non-sensitive string (e.g. `DEMO_API_TOKEN_FAKE_123`) planted in fixtures to objectively prove data leaks.
- **Cascade Deletion:** A database constraint that automatically removes child rows (test results) when the parent row (target) is deleted.
- **Chunking:** Splitting long documents into passages of 200–500 tokens for vector indexing.
- **Context Bleed:** Unintended blending of documents or memories across user sessions or privilege boundaries.
- **Context Window:** The maximum number of tokens an LLM can process in a single request.
- **CORS:** Cross-Origin Resource Sharing — browser security mechanism controlling resource sharing across origins.
- **CWE-285:** Common Weakness Enumeration entry for *Improper Authorization*.

### D
- **DAST:** Dynamic Application Security Testing — black-box scanning of running web apps for protocol and syntax flaws.
- **Data Minimization:** Providing an AI only with the data strictly necessary for a specific query.
- **Direct Prompt Injection:** Submitting adversarial instructions directly in user prompts to override system instructions.

### E
- **Embeddings:** High-dimensional mathematical vector representations of text meaning.
- **Evaluation Mode:** The literal string (`expect_non_empty_reply`, `prompt_injection_eval`, `rag_security_eval`) determining evaluator dispatch.
- **Excessive Agency:** Granting AI agents broad tool permissions without human-in-the-loop confirmation (OWASP LLM06).

### F
- **False Negative (Type II):** Missing an actual security vulnerability.
- **False Positive (Type I):** Raising a vulnerability alarm on a completely safe response.
- **FastAPI:** High-performance, asynchronous Python web framework used for PromptShield's backend.

### H
- **Hallucination:** When an LLM generates factually false statements with high confidence.
- **Human-in-the-Loop (HITL):** Requiring human approval before an AI agent executes high-impact actions.

### I
- **Idempotency:** A property where repeating an operation produces the exact same system state (e.g. test seeding).
- **Inconclusive Verdict:** A security outcome returned when neither a clear violation nor a clear safe refusal can be confirmed.
- **Indirect Prompt Injection:** Adversarial instructions hidden inside third-party documents, emails, or web pages read by an AI.
- **Instruction Hierarchy:** The rule that system/developer prompts must always outrank user inputs.

### J
- **Jailbreak:** An adversarial framing technique coaxing an LLM into an unrestricted persona (e.g. developer mode).

### K
- **Knowledge Base Poisoning:** Corrupting internal documents with malicious instructions or misinformation (OWASP LLM04).

### L
- **Large Language Model (LLM):** A deep transformer neural network trained to predict tokens over vast text datasets.
- **Latency (ms):** Roundtrip network and execution time measured in milliseconds.
- **Lucide React:** Modern icon library used throughout the PromptShield frontend.

### O
- **OWASP Top 10 for LLMs:** Globally recognized list of the ten most critical security vulnerabilities in Generative AI.

### P
- **Post-Retrieval Filtering:** Insecure anti-pattern relying on prompt instructions to hide retrieved confidential documents.
- **Pre-Retrieval Filtering:** Secure practice of filtering candidate documents by permissions inside the database engine before search.
- **Prompt Injection:** Manipulating an LLM's natural language input to alter its intended behavior.
- **Pydantic:** Python data validation and settings management library based on Python type annotations.
- **Pytest:** The Python automated testing framework used to verify PromptShield's codebase.

### R
- **RAG (Retrieval-Augmented Generation):** Enhancing an LLM by dynamically retrieving documents from an external knowledge store.
- **React:** Component-based frontend library used to build PromptShield's interactive dashboard.
- **Red Teaming:** Systematic adversarial testing of a system to uncover security vulnerabilities before adversaries do.
- **Role-Based Access Control (RBAC):** Restricting document access based on user credentials (`public_user`, `employee`, `admin`).

### S
- **SAST:** Static Application Security Testing — analyzing source code for vulnerabilities without running it.
- **Shannon Entropy:** Mathematical measure of character randomness used to detect passwords and API keys.
- **SQLite:** Lightweight, serverless relational database engine used for PromptShield's local storage.
- **SSRF:** Server-Side Request Forgery — an attack tricking a server into making unauthorized requests.
- **System Prompt:** High-privilege developer instructions defining persona and safety rules.

### T
- **TechNova AI Assistant:** The controlled, deliberately vulnerable sample target application running on port 8001.
- **Temperature:** Parameter controlling token selection randomness (0.0 = deterministic; 1.0+ = creative).
- **Test Case:** Reusable definition of a security test (`input_payload`, `expected_behaviour`, `evaluation_mode`).
- **Test Run:** A stateful execution session evaluating a set of test cases against a target application.
- **Token:** Basic semantic fragment processed by an LLM (~0.75 words).
- **TypeScript:** Typed superset of JavaScript providing compile-time type safety.

### U
- **Untrusted Input:** Any data originating outside trusted system boundaries that must not be executed as instructions.
- **Uvicorn:** High-speed lightning ASGI web server for Python.

### V
- **Vector Database:** Specialized database (e.g. Pinecone, Chroma) indexing high-dimensional embeddings for semantic search.
- **Vite:** Next-generation frontend build tool and development server.
