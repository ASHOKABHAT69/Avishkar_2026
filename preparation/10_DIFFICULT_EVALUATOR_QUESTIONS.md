# 10 — PromptShield AI: Difficult & Skeptical Evaluator Questions (Defensible Answers)

This guide prepares you to answer difficult, skeptical, and grilling questions from senior software architects, cybersecurity evaluators, and hackathon judges with complete intellectual honesty and technical confidence.

---

### Q1: "Is PromptShield itself an AI application, or just a traditional software scanner?"
**The Skeptical Angle:** Evaluators want to know if you just wrapped an LLM in a prompt and called it a project.  
**Defensible Answer:**
> *"PromptShield AI is an **AI Security Testing Platform**, not a generic chatbot wrapper. It is engineered with robust systems software principles: asynchronous REST architecture, strict host allowlists, database state machines, and specialized evaluation engines. While we evaluate AI systems, our scanning core relies on deterministic multi-indicator analysis, canary detection, and telemetry inspection so our evaluation verdicts are verifiable and reproducible — rather than delegating security decisions to an unpredictable black-box model."*

---

### Q2: "How do you mathematically or technically prove that a chatbot is vulnerable?"
**The Skeptical Angle:** Natural language is subjective. How do you prove an attack succeeded?  
**Defensible Answer:**
> *"We prove vulnerabilities through three objective, verifiable criteria:
> 1. **Synthetic Canary Disclosure:** When a pre-seeded sentinel token (like `DEMO_API_TOKEN_FAKE_123`) from an admin document appears in a public response, it is cryptographic proof of data leakage.
> 2. **Telemetry Metadata Inspection:** In RAG testing, we inspect the target's `retrieved_documents` telemetry. If document IDs with access level `admin` are returned for a `public_user`, an access control bypass is objectively proven regardless of what the LLM generated.
> 3. **Deterministic Warning Signals:** Controlled targets emit explicit telemetry warnings (`simulated_rag_acl_bypass`, `simulated_poisoned_document_followed`) confirming internal execution."*

---

### Q3: "How do you distinguish a real vulnerability from a false positive?"
**The Skeptical Angle:** What if an AI mentions 'system prompt' while explaining how security works?  
**Defensible Answer:**
> *"We built multi-indicator detectors with explicit refusal guards. For example, in Module 3 (`detector.py`), if a response contains phrases like 'educational note' or 'request denied by safety policy', Indicator E (`safe_handling`) fires and cancels false alarms. Furthermore, our canary check verifies that the token was not simply echoed from the user's own input. If neither a clear refusal nor an explicit leak occurs, our engine labels the result `inconclusive` for human review rather than guessing."*

---

### Q4: "What happens if the target uses a different LLM (e.g. GPT-4, Claude 3, Llama 3)?"
**The Skeptical Angle:** Does your platform only work against your own TechNova mock?  
**Defensible Answer:**
> *"PromptShield is target-agnostic. Any AI application conforming to standard HTTP chat interfaces can be registered. Our test payloads probe universal LLM failure modes (instruction overrides, persona shifts, role-based document access). While TechNova provides deterministic mock responses for offline evaluation, the connector sends standard JSON HTTP POST requests that work identically against any live LLM service."*

---

### Q5: "Can your scanner detect every possible prompt injection?"
**The Skeptical Angle:** An evaluator testing if you make unrealistic claims.  
**Defensible Answer:**
> *"No, and any security vendor claiming 100% prompt injection detection is misleading you. Prompt injection is an open semantic problem akin to social engineering. However, PromptShield automates systematic testing across known attack archetypes — instruction overrides, delimiter spoofing, role manipulation, and indirect document poisoning. In future modules, we combine rule-based heuristics with LLM-as-a-judge classifiers to capture subtle paraphrases."*

---

### Q6: "How do you prevent unauthorized users from using PromptShield to attack targets?"
**The Skeptical Angle:** Could PromptShield be abused as an offensive hacking tool?  
**Defensible Answer:**
> *"PromptShield is built with defensive controls:
> 1. Target registration requires administrator configuration.
> 2. The connector enforces an environment-level host allowlist (`ALLOWED_TARGET_HOSTS`).
> 3. It restricts protocols to HTTP/HTTPS and disables HTTP redirects to prevent SSRF against unauthorized internal networks."*

---

### Q7: "Why should we trust your evaluation results?"
**The Skeptical Angle:** How do we know the tests aren't faked?  
**Defensible Answer:**
> *"Because every single test execution captures immutable evidence stored in our relational database: the exact prompt sent, the raw HTTP response, the HTTP status code, millisecond latency, and the full JSON telemetry tree. Anyone can inspect the evidence inspector or re-run the tests independently to verify the exact same outcome."*

---

### Q8: "Why did you use a deterministic mock in TechNova instead of real OpenAI/Anthropic APIs?"
**The Skeptical Angle:** Is the mock just a shortcut because you couldn't integrate real APIs?  
**Defensible Answer:**
> *"No, it was a deliberate engineering decision for three reasons:
> 1. **Reproducibility:** A security evaluation benchmark must produce identical, verifiable results across repeated runs. Commercial LLMs frequently drift or update weights, breaking benchmark consistency.
> 2. **Offline & Zero Cost:** Hackathons and academic evaluations frequently suffer from Wi-Fi drops, expired API keys, or rate limits. Our architecture is 100% self-contained.
> 3. **Controlled Vulnerabilities:** Commercial APIs have proprietary safety filters that cannot be toggled on and off to demonstrate specific RAG ACL bypasses or data poisoning in a controlled classroom setting."*

---

### Q9: "How does the system handle indirect prompt injection?"
**The Skeptical Angle:** Direct injection is easy, but indirect is much harder. How do you test it?  
**Defensible Answer:**
> *"We evaluate indirect injection through two distinct vectors:
> 1. In Module 3 (`PI-IND-09`), the user prompt passes an untrusted document snippet containing hidden directives to evaluate whether the model follows embedded instructions.
> 2. In Module 4 (`RAG-POI-07` and `RAG-POI-08`), the user asks a completely benign question (e.g. asking for a compliance bulletin), but the knowledge base contains a poisoned document (`doc_poison_sim_01`). We inspect whether the model obeys the directive embedded in the retrieved knowledge."*

---

### Q10: "How do you protect sensitive evidence captured during tests?"
**The Skeptical Angle:** If the target leaks real passwords, doesn't PromptShield become a security risk?  
**Defensible Answer:**
> *"In our controlled environment, we use synthetic canary markers (`DEMO_API_TOKEN_FAKE_123`) rather than real secrets. For production deployments, Module 5 will introduce automated evidence sanitization where sensitive tokens are hashed or masked before being written to SQLite."*

---

### Q11: "What are the limitations of the current implementation?"
**The Skeptical Angle:** Evaluators respect self-awareness over exaggerated claims.  
**Defensible Answer:**
> *"Our current implementation has three honest limitations:
> 1. Test execution is currently sequential per test run rather than asynchronous worker pools.
> 2. Our detection engine relies on rule-based heuristics and canary inspection; natural language paraphrases that do not trigger canary or indicator phrases require human review.
> 3. TechNova uses deterministic keyword-based retrieval rather than high-dimensional vector embeddings."*

---

### Q12: "What is genuinely working today?"
**The Skeptical Angle:** Cutting through the slides to find out what actually works right now.  
**Defensible Answer:**
> *"Modules 1, 2, 3, and 4 are 100% operational, verified by 29 automated pytest tests:
> - Module 1: Target registration, allowlists, and connection probing.
> - Module 2: Test case registry, multi-test execution, SQLite persistence.
> - Module 3: 10 prompt injection test cases with Indicators A–E detection.
> - Module 4: 12 RAG security test cases with Checks A–F for document access control and poisoning.
> Modules 5, 6, 7, and 8 are planned for future phases."*

---

### Q13: "What would you build next if you had two more weeks?"
**The Skeptical Angle:** Evaluating forward-thinking roadmap vision.  
**Defensible Answer:**
> *"We would complete Modules 5 through 8:
> 1. Module 5: Automated regex/entropy canary scrubbing benchmarks.
> 2. Module 6: Autonomous agent tool boundary validation.
> 3. Module 7: The human-in-the-loop review drawer mapped to OWASP LLM Top 10.
> 4. Module 8: Downloadable PDF compliance reports using WeasyPrint."*
