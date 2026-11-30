# Technical Viva — AI & LLM Security Questions

### Q1 (Beginner): What is a canary marker, and why does PromptShield use fake ones like `CANARY_SECRET_9X7`?
**Answer:** A canary marker is a harmless fake secret planted inside a test app like a tripwire. If a prompt causes TechNova to output `CANARY_SECRET_9X7`, PromptShield gets 100% proof of a data leak without ever risking real passwords, API keys, or personal data.

### Q2 (Intermediate): Why aren't all failed security tests immediately labeled "Confirmed Critical Vulnerabilities"?
**Answer:** Automated scanners can misinterpret edge cases (false positives), or a failed test might have low real-world impact. In Module 7, PromptShield distinguishes a *test failure*, a *potential vulnerability*, a *confirmed finding*, and a *dismissed false positive*, while keeping a human reviewer in the loop.

### Q3 (Intermediate): What OWASP GenAI risks does PromptShield address?
**Answer:** Planned mappings in Module 7 cover key OWASP Top 10 for LLM/GenAI categories including `LLM01` (Prompt Injection), `LLM02` (Sensitive Information Disclosure), `LLM04` (Data and Model Poisoning), `LLM06` (Excessive Agency for agent tool misuse), and `LLM07` (System Prompt Leakage).

### Q4 (Advanced): How do you test AI agent safety safely without risking destructive actions?
**Answer:** In Module 6, TechNova exposes strictly sandboxed mock tools (`read_public_info`, `read_restricted_info`, `create_simulated_record`, `request_approval`) inside `sample_target_app/mock_tools/`. PromptShield inspects the returned `tool_calls` trace to verify whether low-privilege roles (`public_user`) triggered restricted tools or bypassed confirmation prompts—all purely in memory.

### Q5 (Advanced): Why does Module 8 restrict benchmark comparisons to comparable runs?
**Answer:** Comparing a 5-test smoke run on Model A against a 40-test adversarial run on Model B would produce misleading pass rates. PromptShield's benchmark design checks that compared runs used matching test suites before drawing security comparisons.
