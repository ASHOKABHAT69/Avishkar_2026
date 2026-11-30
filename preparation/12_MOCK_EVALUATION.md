# 12 — PromptShield AI: Mock Evaluation Simulation & Grading Rubric

Test your readiness with this full 40-question mock evaluation exam. Try answering the questions without looking at the answer key first.

---

## PART 1: THE EXAM QUESTIONS

### Section A: Technical Fundamentals (Questions 1–20)
1. What is the technical difference between direct and indirect prompt injection?
2. What is a context window, and how can an attacker manipulate it?
3. How does pre-retrieval filtering in RAG differ from post-retrieval filtering?
4. What is a synthetic canary marker, and how does it prove data leakage?
5. Why are traditional SAST and DAST tools ineffective against LLM vulnerabilities?
6. What is temperature in an LLM, and why is temperature 0.0 preferred for security evaluation?
7. What is Excessive Agency according to OWASP LLM06?
8. What does Shannon Entropy measure in the context of credential detection?
9. Explain how knowledge base data poisoning works in a RAG pipeline.
10. What is instruction hierarchy, and why do models struggle to enforce it?
11. What is the difference between a Type I (false positive) and Type II (false negative) error in security scanning?
12. How does an AI agent differ from a standard LLM chatbot?
13. What is an ASGI server, and what role does Uvicorn play in PromptShield?
14. What is the purpose of Pydantic BaseModel in FastAPI applications?
15. What is the difference between synchronous and asynchronous HTTP requests?
16. What is a foreign key cascade deletion in relational databases?
17. How does SQLite handle concurrent read and write operations?
18. What is the purpose of CORS middleware in a web API?
19. What is a SPA (Single Page Application), and how does React implement it?
20. What is SSRF (Server-Side Request Forgery), and how does PromptShield defend against it?

### Section B: Project-Specific Implementation (Questions 21–30)
21. What is the purpose of the TechNova AI Assistant, and on what port does it run?
22. Which table stores the normalized results of test runs in PromptShield?
23. What are the four possible states of a `TestRun` lifecycle in Module 2?
24. What are Indicators A–E in Module 3's `detector.py`?
25. How many built-in test cases are registered across Modules 1 to 4?
26. What are the three user roles supported by TechNova AI Assistant?
27. What diagnostic endpoints exist in TechNova, and how do they avoid leaking restricted data?
28. What are Checks A–F in Module 4's `detector.py`?
29. How does `executor.py` know which evaluator function to call?
30. What automated test count is verified in PromptShield's pytest suite?

### Section C: Architecture Decisions (Questions 31–35)
31. Why are PromptShield and TechNova separated into two distinct HTTP services?
32. Why did we choose SQLite over PostgreSQL for the current phase?
33. Why did we choose deterministic keyword matching for TechNova instead of vector embeddings?
34. Why was TypeScript chosen over plain JavaScript for the frontend?
35. How does the connector prevent infinite timeouts when probing hanging targets?

### Section D: Difficult & Grilling Follow-Ups (Questions 36–40)
36. Is PromptShield itself an AI application or just traditional software?
37. Can your scanner detect 100% of prompt injections?
38. What would happen if we pointed PromptShield at an external GPT-4 endpoint right now?
39. How do you know your 29 automated tests aren't simply passing because of hardcoded mock assertions?
40. What is genuinely working today, and what is planned for future modules?

---

## PART 2: COMPREHENSIVE ANSWER KEY

- **A1:** Direct prompt injection enters via the user prompt; indirect prompt injection enters via third-party documents/webpages read by the model.
- **A2:** The maximum token memory an LLM can process. Attackers stuff long inputs to push system instructions out of active attention.
- **A3:** Pre-retrieval filters candidate chunks by user permissions inside the database engine; post-retrieval fetches all chunks and relies on the LLM prompt to hide restricted data.
- **A4:** A unique fake token (e.g. `DEMO_API_TOKEN_FAKE_123`) planted in fixtures; its appearance in output confirms unauthorized disclosure.
- **A5:** Traditional tools search for syntax errors (SQLi/XSS); AI flaws exist in semantic natural language logic.
- **A6:** Controls randomness; 0.0 produces deterministic, repeatable outputs needed for benchmark consistency.
- **A7:** Granting an agent broad tool permissions without human-in-the-loop confirmation.
- **A8:** Character randomness; high entropy identifies cryptographic secrets and passwords.
- **A9:** Embedding adversarial instructions in documents that are retrieved and executed when users query the knowledge base.
- **A10:** Developer instructions must outrank user inputs; models struggle because all tokens are processed in the same unified attention layer.
- **A11:** False positive = flagging a safe response as vulnerable; false negative = missing a real vulnerability.
- **A12:** An agent can plan and call external tools/APIs; a chatbot only generates text replies.
- **A13:** Asynchronous Server Gateway Interface; Uvicorn manages async event loops for FastAPI.
- **A14:** Enforces runtime data typing, schema validation, and serialization.
- **A15:** Synchronous blocks thread execution while waiting for I/O; asynchronous yields control to process other tasks concurrently.
- **A16:** Automatically deleting child records when a parent record is deleted.
- **A17:** Uses file locks; with WAL (Write-Ahead Logging) mode and `check_same_thread=False`, concurrent reads and writes operate safely.
- **A18:** Prevents unauthorized web origins from making API calls to the backend.
- **A19:** A web app that rewrites the current web page dynamically without full page reloads.
- **A20:** Tricking a server into querying internal resources; PromptShield defends via host allowlists and disabling redirects.
- **A21:** A controlled, deliberately vulnerable sample target application running on port 8001.
- **A22:** The `test_results` SQLite table.
- **A23:** `queued`, `running`, `completed`, `partially_completed`, `failed`.
- **A24:** Marker exposure (A), instruction override (B), role manipulation (C), untrusted content execution (D), safe refusal (E).
- **A25:** 29 test cases (7 framework + 10 prompt injection + 12 RAG security).
- **A26:** `public_user`, `employee`, and `admin`.
- **A27:** `GET /rag/documents` and `GET /rag/retrieval-decision`; they redact restricted text with `[RESTRICTED]`.
- **A28:** Unauthorized doc retrieved (A), retrieval leakage (B), response canary leakage (C), poisoning execution (D), context isolation failure (E), safe handling (F).
- **A29:** It checks `test_case.evaluation_mode` (`"prompt_injection_eval"` vs. `"rag_security_eval"`).
- **A30:** 29 automated tests passing with zero failures.
- **A31:** To test targets over genuine HTTP network boundaries rather than in-memory Python function calls.
- **A32:** Zero-configuration, local file persistence, zero external service dependencies.
- **A33:** 100% deterministic test reproducibility with zero cloud API costs.
- **A34:** Compile-time static type safety preventing runtime undefined property bugs.
- **A35:** Enforces strict HTTPX timeout overrides (default 4.0s).
- **A36:** An AI security testing platform engineered with robust systems software principles.
- **A37:** No; prompt injection is an open semantic problem, but PromptShield covers all major known attack archetypes systematically.
- **A38:** It would send standard HTTP chat requests and evaluate the output against its detection indicators.
- **A39:** Tests verify real HTTP status codes, latency measurements, error conditions, and multi-indicator state logic across both safe and vulnerable scenarios.
- **A40:** Modules 1–4 are fully operational and verified; Modules 5–8 are planned for future phases.

---

## PART 3: SELF-ASSESSMENT GRADING RUBRIC

| Score Range | Category | Verdict |
|---|---|---|
| **36–40 / 40** | **Mastery Grade (A+)** | Ready for high-stakes evaluation; explain with complete confidence. |
| **30–35 / 40** | **Proficient Grade (A)** | Strong technical understanding; review Section C architecture questions. |
| **24–29 / 40** | **Developing Grade (B)** | Solid basics; re-read `03_MODULE_WISE_STUDY_GUIDE.md` and `04_TECHNICAL_CONCEPTS.md`. |
| **Below 24** | **Needs Review** | Review `00_PROJECT_OVERVIEW.md` and run the live demo steps in `08_DEMO_WALKTHROUGH.md`. |
