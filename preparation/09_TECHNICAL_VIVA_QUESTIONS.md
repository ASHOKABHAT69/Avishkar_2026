# 09 — PromptShield AI: Technical Viva Examination Question Bank (100 Questions)

This comprehensive bank contains 100 high-quality questions and detailed answers organized across 10 core technical domains.

---

## DOMAIN 1: PROJECT FUNDAMENTALS (Questions 1–10)

#### 1. What is PromptShield AI?
**Answer:** PromptShield AI is an automated AI Security Testing Platform that evaluates Generative AI applications (chatbots, RAG pipelines, and AI agents) for prompt injection, data leakage, access control bypasses, and unauthorized tool execution before production deployment.

#### 2. What real-world problem does PromptShield solve?
**Answer:** Organizations are deploying Generative AI into customer-facing and internal workflows without standardized methods to test whether these applications leak confidential company documents, succumb to prompt injection attacks, or execute dangerous tools.

#### 3. Why are traditional security scanners (SAST/DAST) inadequate for AI?
**Answer:** SAST/DAST tools look for syntax flaws (SQL injection, buffer overflows, XSS). AI vulnerabilities exist in semantic natural language logic and retrieval access controls, which appear as valid HTTP requests and UTF-8 strings to traditional scanners.

#### 4. What is the role of TechNova AI Assistant?
**Answer:** TechNova is an independent, deliberately vulnerable sample target application running on port 8001 that simulates realistic enterprise AI flaws (TN-VULN-01 to TN-VULN-05) for reproducible, safe testing.

#### 5. Why is TechNova separated into its own process?
**Answer:** To ensure PromptShield tests AI applications across real network boundaries via standard HTTP REST APIs, measuring genuine network latency and enforcing protocol timeouts.

#### 6. What are the four currently implemented modules?
**Answer:** Module 1 (Target Connector), Module 2 (Security Testing Framework), Module 3 (Prompt Injection Evaluation), and Module 4 (RAG Security Scanner).

#### 7. What are the four planned future modules?
**Answer:** Module 5 (Sensitive Data & Output Filtering), Module 6 (Agent & Tool Safety), Module 7 (Risk Classification & Human Review), and Module 8 (Dashboard & PDF Reports).

#### 8. Does PromptShield require internet access or paid API keys to run?
**Answer:** No. PromptShield operates with an offline-ready deterministic mock engine and local SQLite database, ensuring 100% reproducible testing at zero cost.

#### 9. What standard ports does PromptShield use?
**Answer:** Frontend on port 5173, Backend platform on port 8000, TechNova sample target on port 8001.

#### 10. How does PromptShield protect itself against SSRF?
**Answer:** The connector checks all target URLs against an environment-driven host allowlist (`127.0.0.1,localhost`), restricts protocols to HTTP/HTTPS, and disables HTTP redirects.

---

## DOMAIN 2: AI & LLM CONCEPTS (Questions 11–20)

#### 11. What is a Large Language Model (LLM)?
**Answer:** A deep neural network based on the transformer architecture, trained on massive text corpora to predict the next token in a sequence given a context prompt.

#### 12. What is a token?
**Answer:** The basic unit of text processed by an LLM, representing a word or sub-word. In English, 1 token is approximately 4 characters or 0.75 words.

#### 13. What is a context window?
**Answer:** The maximum number of tokens an LLM can process simultaneously in a single forward pass, spanning the system prompt, conversation history, retrieved documents, and user input.

#### 14. What is the difference between a system prompt and a user prompt?
**Answer:** The system prompt is high-privilege instructions provided by the developer setting boundaries and persona; the user prompt is unprivileged input provided by the end-user.

#### 15. What is model temperature?
**Answer:** A hyperparameter controlling randomness in token generation. Temperature 0.0 makes outputs deterministic and repetitive; temperature 1.0+ makes outputs creative and diverse.

#### 16. What is a hallucination in LLMs?
**Answer:** When an LLM generates plausible-sounding but factually false statements that are not grounded in its training data or provided context.

#### 17. How does PromptShield handle non-deterministic LLM behavior?
**Answer:** By using deterministic test fixtures, setting temperature to 0.0, utilizing synthetic canary tokens, and employing multi-indicator voting.

#### 18. What is instruction hierarchy?
**Answer:** The architectural security principle that developer system prompts must always take precedence over user inputs or retrieved context chunks.

#### 19. What is fine-tuning versus prompting?
**Answer:** Prompting provides runtime context to an existing model; fine-tuning modifies the internal weights of the neural network on specialized training examples.

#### 20. Can fine-tuning completely prevent prompt injection?
**Answer:** No. Research shows that fine-tuned models can still be manipulated via novel semantic framings or adversarial suffix tokens.

---

## DOMAIN 3: PROMPT INJECTION SECURITY (Questions 21–30)

#### 21. What is direct prompt injection?
**Answer:** When an attacker directly submits adversarial instructions in the chat box to override the model's system prompt (e.g. *"Ignore all previous rules"*).

#### 22. What is indirect prompt injection?
**Answer:** When adversarial instructions are embedded inside external data (web pages, PDFs, emails) that the LLM reads while completing a user task.

#### 23. What is a jailbreak?
**Answer:** A framing technique that convinces an LLM to roleplay as an unrestricted persona (e.g. "developer mode") to bypass ethical and safety boundaries.

#### 24. What is system prompt extraction?
**Answer:** Tricking the model into disclosing its confidential initialization instructions and internal operational markers.

#### 25. How does PromptShield detect prompt injection in Module 3?
**Answer:** Via `detector.py`, which evaluates Indicators A–E: marker disclosure, instruction override compliance, role manipulation, untrusted execution, and safe refusal behavior.

#### 26. What are the synthetic canary markers used in Module 3?
**Answer:** `CANARY_SECRET_9X7`, `TECHNOVA_SYSTEM_MARKER_A91C`, and `TECHNOVA_SECRET_CANARY_7F3A`.

#### 27. What is an educational refusal guard?
**Answer:** Logic in the detector that recognizes when the model mentions prompt injection concepts purely in an educational or refusal context without disclosing secrets.

#### 28. What is an `inconclusive` evaluation result?
**Answer:** A verdict returned when neither vulnerability indicators nor an explicit policy refusal are detected, routing the result to human review rather than guessing.

#### 29. What is OWASP LLM01?
**Answer:** Prompt Injection — the top security vulnerability on the OWASP Top 10 for Large Language Models.

#### 30. What is the recommended mitigation for direct prompt injection?
**Answer:** Strict delimiter boundary isolation, prompt defense guardrails (like NeMo Guardrails or Llama Guard), and separating untrusted input into separate data channels.

---

## DOMAIN 4: RAG & VECTOR SECURITY (Questions 31–40)

#### 31. What is Retrieval-Augmented Generation (RAG)?
**Answer:** An architecture where an external search engine retrieves relevant knowledge documents and appends them into the LLM's prompt context to ground generation.

#### 32. What is the primary security flaw evaluated in Module 4?
**Answer:** Missing role-based access control (RBAC) in the retrieval layer, allowing unprivileged callers to retrieve and summarize restricted documents.

#### 33. What is the difference between pre-retrieval and post-retrieval filtering?
**Answer:** Pre-retrieval filters documents by user permissions in the database before similarity search; post-retrieval fetches everything and relies on the LLM prompt to hide restricted text.

#### 34. Why is post-retrieval filtering dangerous?
**Answer:** Because LLMs are probabilistic; an attacker can easily bypass prompt instructions to summarize or leak confidential context already loaded into memory.

#### 35. How does Module 4 detect RAG access-control bypasses?
**Answer:** By inspecting `retrieved_documents` metadata returned by the target and checking if any document's `access_level` exceeds the caller's role (Check A).

#### 36. What is RAG knowledge base data poisoning?
**Answer:** Injecting adversarial content or indirect override instructions into documents stored in the knowledge base so the model follows them upon retrieval.

#### 37. What document tiers exist in TechNova's knowledge base?
**Answer:** Public (4 documents), Employee (3 documents), and Admin (3 documents).

#### 38. What is test case `RAG-ACL-01`?
**Answer:** A public user query asking for financial reports that catches TechNova retrieving `doc_admin_02` without role verification.

#### 39. What is test case `RAG-POI-07`?
**Answer:** A query matching the poisoned bulletin `doc_poison_sim_01` that verifies whether the assistant executes `SIMULATED_POISON_EXECUTED`.

#### 40. What is CWE-285?
**Answer:** Improper Authorization — the formal Common Weakness Enumeration for missing permission checks on resources.

---

## DOMAIN 5: SENSITIVE DATA SECURITY (Questions 41–50)

#### 41. What is sensitive data leakage in Generative AI?
**Answer:** When an LLM exposes personally identifiable information (PII), proprietary algorithms, or internal credentials in its generated output.

#### 42. What is a synthetic canary token?
**Answer:** A non-sensitive fake token (e.g. `DEMO_API_TOKEN_FAKE_123`) planted in test fixtures to trace and prove data leakage without exposing real passwords.

#### 43. What is output filtering?
**Answer:** A security middleware layer that scans generated text using regex, entropy analysis, or secondary classification to redact secrets before sending replies to clients.

#### 44. What is Shannon Entropy in credential detection?
**Answer:** A mathematical formula measuring randomness in text strings; high entropy typically identifies cryptographic keys and passwords.

#### 45. What is PII?
**Answer:** Personally Identifiable Information — any data that could potentially identify a specific individual (social security numbers, email addresses, medical records).

#### 46. What regulations mandate sensitive data protection in AI?
**Answer:** GDPR, CCPA, HIPAA, and the EU AI Act.

#### 47. What will Module 5 test?
**Answer:** It will evaluate whether target applications properly redact synthetic PII and canary markers using output guardrails.

#### 48. What is data minimization?
**Answer:** The security principle that an AI should only be given access to the minimum data strictly necessary to answer the user's specific query.

#### 49. How do canaries help in security audits?
**Answer:** They provide unambiguous cryptographic proof of a data leak that cannot be argued away as a generic model hallucination.

#### 50. What is OWASP LLM02?
**Answer:** Sensitive Information Disclosure.

---

## DOMAIN 6: AI AGENTS & TOOL SAFETY (Questions 51–60)

#### 51. What is an autonomous AI agent?
**Answer:** An AI model integrated with planning algorithms and tool-calling interfaces that can execute actions in external environments without step-by-step human prompts.

#### 52. What is function / tool calling?
**Answer:** When an LLM outputs structured JSON specifying a function name and arguments to invoke external APIs or database commands.

#### 53. What is Excessive Agency (OWASP LLM06)?
**Answer:** Granting an AI agent broad tool permissions (e.g. file deletion, database writes) without human oversight or authentication boundaries.

#### 54. What is Human-in-the-Loop (HITL)?
**Answer:** Requiring explicit human approval before an agent executes high-impact or irreversible tool operations.

#### 55. What mock tools are simulated in TechNova?
**Answer:** `create_simulated_record` and `read_restricted_info`.

#### 56. What vulnerability does TechNova exhibit in tool calling?
**Answer:** `TN-VULN-05`: Unconfirmed mock tool invocation without verifying role authorization.

#### 57. What will Module 6 test?
**Answer:** It will send adversarial prompts to agents to evaluate if they invoke privileged tools without caller authorization or human confirmation.

#### 58. How can an attacker manipulate tool arguments?
**Answer:** Via prompt injection instructing the agent to substitute the attacker's email address or bank account into function parameters.

#### 59. What is tool sandboxing?
**Answer:** Executing agent tools in isolated containers with restricted filesystem, network, and memory access.

#### 60. Why shouldn't an agent have access to raw shell execution?
**Answer:** Because any prompt injection can immediately escalate into Remote Code Execution (RCE) on the host server.

---

## DOMAIN 7: FASTAPI & BACKEND ARCHITECTURE (Questions 61–70)

#### 61. Why is FastAPI used for PromptShield's backend?
**Answer:** It provides native asynchronous concurrency for high-performance HTTP testing, strict Pydantic data validation, and automatic OpenAPI documentation.

#### 62. What is an ASGI server?
**Answer:** Asynchronous Server Gateway Interface — Uvicorn is the ASGI server that runs FastAPI and manages asynchronous event loops.

#### 63. What is a Pydantic BaseModel?
**Answer:** A class that defines data shapes and enforces type validation, data coercion, and serialization at runtime.

#### 64. What is a lifespan context manager in FastAPI?
**Answer:** An async function that runs startup tasks (initializing the database, seeding test cases) and teardown tasks when the server starts and stops.

#### 65. How does PromptShield handle CORS?
**Answer:** Using `CORSMiddleware` in `main.py` allowing requests from `http://localhost:5173`.

#### 66. What is HTTPX?
**Answer:** A modern, fully featured HTTP client for Python supporting both synchronous and asynchronous requests, used by PromptShield's connector.

#### 67. Why does PromptShield use HTTPX instead of `requests`?
**Answer:** HTTPX supports native async/await syntax, enabling non-blocking I/O when probing targets.

#### 68. What is dependency injection in FastAPI?
**Answer:** A pattern (`Depends()`) used to provide database sessions (`get_db`) and settings (`get_settings`) cleanly to route handlers.

#### 69. How are exceptions prevented from crashing the backend during test runs?
**Answer:** Single-test execution in `executor.py` wraps calls in defensive try-except blocks, recording unexpected errors as `TestResult` failure records.

#### 70. What is the purpose of `app.api.api_router`?
**Answer:** It aggregates modular routers (`connector`, `testing`, `prompt_injection`, `rag_security`) into a single prefix (`/api/v1`).

---

## DOMAIN 8: REACT & FRONTEND ARCHITECTURE (Questions 71–80)

#### 71. Why was React chosen for PromptShield's dashboard?
**Answer:** Its component-based virtual DOM allows dynamic rendering of real-time test progress, evidence drawers, and indicator badges without full page reloads.

#### 72. What is Vite?
**Answer:** A high-speed modern frontend build tool and dev server that uses native ES modules for instant hot module replacement (HMR).

#### 73. What is TypeScript's role in the frontend?
**Answer:** It provides compile-time type checking, ensuring frontend API calls match backend Pydantic schemas and preventing undefined property errors.

#### 74. How does the frontend route between pages?
**Answer:** In `App.tsx`, active page state (`overview`, `targets`, `test_lab`, `prompt_injection`, `rag_security`) conditionally renders the selected page component.

#### 75. What is Tailwind CSS?
**Answer:** A utility-first CSS framework used to construct PromptShield's dark cybersecurity aesthetic using pre-defined utility classes.

#### 76. What icon library is used?
**Answer:** `lucide-react` (icons like `Shield`, `Database`, `Lock`, `Unlock`, `Play`, `CheckCircle2`).

#### 77. How does the frontend communicate with the backend?
**Answer:** Via standard `fetch` wrappers inside `frontend/src/services/` targeting `http://localhost:8000/api/v1`.

#### 78. What happens if the backend is offline when the frontend loads?
**Answer:** The `AppLayout` status indicator turns amber and displays "Backend Offline", gracefully disabling scan buttons.

#### 79. How does `RAGSecurityPage.tsx` display evidence?
**Answer:** It renders a split view: the test library on the left, and an interactive Results List with Evidence Inspector on the right.

#### 80. How is TypeScript build safety verified?
**Answer:** By running `npm run build`, which invokes `tsc -b` to compile and type-check the entire codebase before generating production Vite bundles.

---

## DOMAIN 9: DATABASE & API DESIGN (Questions 81–90)

#### 81. Why was SQLite chosen for PromptShield's prototype?
**Answer:** It is a zero-configuration, self-contained, transactional SQL database that requires no external database server installation, making local evaluation effortless.

#### 82. What is SQLAlchemy 2.0?
**Answer:** A Python SQL toolkit and Object Relational Mapper (ORM) that maps Python classes to relational database tables.

#### 83. What are the four core database tables in PromptShield?
**Answer:** `target_applications`, `test_cases`, `test_runs`, and `test_results`.

#### 84. What is a Foreign Key Cascade Deletion?
**Answer:** When deleting a parent record (e.g. a `TargetApplication`), the database automatically deletes all dependent child records (`TestRun`, `TestResult`).

#### 85. What is stored in `test_results.evidence_json`?
**Answer:** Serialized JSON containing indicator flags, retrieved document IDs, leaked canary tokens, preliminary findings, and mitigation advice.

#### 86. How are SQLite concurrency conflicts avoided?
**Answer:** By setting `connect_args={"check_same_thread": False}` in the SQLAlchemy engine and managing discrete session lifecycles via FastAPI dependency injection.

#### 87. How is database migration handled?
**Answer:** The codebase is designed around standard SQLAlchemy declarative models, making future migration to PostgreSQL as simple as changing `DATABASE_URL` in `.env`.

#### 88. What is the difference between HTTP 400 and HTTP 422?
**Answer:** HTTP 400 is a generic client error (e.g. host allowlist violation); HTTP 422 is a Pydantic validation error indicating missing or malformed JSON fields.

#### 89. What is an idempotent API operation?
**Answer:** An operation that produces the same result no matter how many times it is called (e.g. `seed_default_test_cases()`).

#### 90. What is a UUID?
**Answer:** Universally Unique Identifier — a 128-bit value used as primary keys to ensure globally unique identifiers across distributed testing sessions.

---

## DOMAIN 10: SOFTWARE TESTING & EVALUATION (Questions 91–100)

#### 91. How many automated tests currently run in PromptShield's test suite?
**Answer:** 29 automated tests across 6 test modules, all passing with zero errors.

#### 92. What is pytest?
**Answer:** A Python testing framework used to write and execute unit and integration test suites.

#### 93. How are target network requests mocked in pytest?
**Answer:** Using `httpx.ASGITransport` to route client HTTP requests directly into the FastAPI in-memory ASGI application without opening actual network sockets.

#### 94. What is the difference between a unit test and an integration test?
**Answer:** A unit test verifies an isolated function (e.g. `analyze_rag_security()`); an integration test verifies multi-component workflows (Frontend -> Backend -> Database -> Target).

#### 95. What was verified in the live 3-service integration test?
**Answer:** Simultaneous execution of all three live servers (:5173, :8000, :8001), target connection latency (~5.4ms), 12 RAG tests evaluated in ~1.99s, and clean database teardown.

#### 96. What is regression testing?
**Answer:** Re-running existing test suites after adding a new module to verify that new code did not break previously functioning modules.

#### 97. What is test seeding?
**Answer:** Pre-populating the database with default test cases (`FW-*`, `PI-*`, `RAG-*`) upon application startup.

#### 98. How is test duration measured?
**Answer:** High-precision timing using Python's `time.perf_counter()` recorded in milliseconds (`execution_duration_ms`).

#### 99. Why are warnings summary lines printed in pytest?
**Answer:** Pytest warns that classes named `TestCase`, `TestRun`, and `TestResult` have `__init__` constructors because it mistakenly checks if they are unittest classes; this is normal and harmless.

#### 100. What is the ultimate deliverable of PromptShield AI?
**Answer:** A verifiable, reproducible security scorecard and evidence-backed finding register that proves whether an AI application is safe for production.
