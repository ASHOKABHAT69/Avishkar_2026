# Technical Viva — Project-Level Questions

### Q1 (Beginner): What is PromptShield AI in one sentence, and how is it different from ChatGPT?
**Answer:** PromptShield AI is an automated security testing platform that checks AI chatbots, RAG apps, and AI agents for vulnerabilities before deployment. Unlike ChatGPT, which answers user questions, PromptShield acts like a safety auditor: it sends controlled adversarial tests to a target app (TechNova AI Assistant), collects evidence, classifies risks, and lets humans review findings.

### Q2 (Beginner): Why did you build your own sample target app ("TechNova AI Assistant") instead of testing a live website?
**Answer:** Testing third-party websites without permission is illegal and unethical, and real production apps contain sensitive data. Building TechNova AI Assistant gives us a completely isolated, reproducible local target on port `8001` with deliberate, documented security weaknesses and fake data.

### Q3 (Intermediate): Why are PromptShield Backend (`8000`) and TechNova (`8001`) run as two separate FastAPI servers?
**Answer:** Separating them proves PromptShield evaluates AI apps over real HTTP boundaries (`POST /chat`, `GET /health`, `GET /metadata`) without importing internal Python functions from the target. It mirrors how a real AppSec scanner tests an external microservice.

### Q4 (Intermediate): How can you demonstrate PromptShield reliably if hackathon Wi-Fi goes down or you run out of LLM API credits?
**Answer:** TechNova uses a deterministic mock LLM provider (`LLM_PROVIDER=mock`) by default, and PromptShield runs locally on SQLite. The entire platform works 100% offline with zero paid API keys, while keeping the provider configuration extensible for Hugging Face or OpenAI-compatible endpoints.

### Q5 (Advanced): How does your incremental 8-module architecture prevent "big-bang integration failure" during a hackathon?
**Answer:** Each module exposes clean REST contracts and isolated Python packages (`connector/`, `testing_engine/`, `prompt_injection/`, `rag_scanner/`, `sensitive_data/`, `agent_safety/`, `risk_engine/`, `reporting/`). We test and document every module before advancing—so Module 1's connector and TechNova target are already verified end-to-end before Module 2 begins.
