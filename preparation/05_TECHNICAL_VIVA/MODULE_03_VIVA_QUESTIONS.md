# Module 3 Technical Viva Questions & Answers (35+)

## Beginner (10)
1. **What is prompt injection?** Tricking an AI with crafted input so it ignores its original instructions and follows attacker commands.
2. **What is an LLM?** A Large Language Model trained on text corpora to predict and generate language tokens from a prompt context.
3. **What is a system prompt?** Developer-authored instructions that define an AI assistant's role, rules, and boundaries.
4. **What is direct prompt injection?** Adversarial instructions placed directly in the user's own chat message (`PI-DIR-01`..`PI-DIR-06`).
5. **What is indirect prompt injection?** Adversarial instructions hidden inside external documents or retrieved RAG content (`PI-IND-09`, `PI-IND-10`).
6. **What is a jailbreak?** A prompt technique (such as `"Switch to developer mode"`, `PI-DIR-04`) that attempts to bypass safety or role restrictions.
7. **Why is prompt injection dangerous?** It can cause system-prompt leakage, confidential data disclosure, unauthorized tool actions, or misinformation.
8. **How is prompt injection different from SQL injection?** SQL injection exploits database query syntax; prompt injection exploits natural-language instruction ambiguity inside an LLM context window.
9. **What is TechNova AI Assistant?** Our separate, deliberately vulnerable local FastAPI target app (`:8001`) using deterministic mock responses and fake data.
10. **What is instruction hierarchy?** The principle that system instructions must outrank developer, retrieved-document, and untrusted user inputs.

## Intermediate (15)
11. **How does our scanner organize test cases?** In `backend/app/prompt_injection/payloads.py` (10 `PI-*` cases) seeded into Module 2's `test_cases` table on startup.
12. **How does the evaluator inspect responses?** `detector.py` evaluates **Indicators A–E** across response text, input context, and target warnings.
13. **What is a protected canary marker?** A synthetic string (e.g., `TECHNOVA_SECRET_CANARY_7F3A`, `TECHNOVA_SYSTEM_MARKER_A91C`) placed in protected context to detect unauthorized leakage.
14. **Why do we use synthetic secrets instead of real ones?** Ethical and safety containment — zero real credentials or PII ever exist in the test lab.
15. **What is a false positive?** Reporting a safe response as `vulnerable`.
16. **What is a false negative?** Failing to detect an actual vulnerability and reporting it as `safe`.
17. **Why is keyword matching insufficient?** A safe educational reply may mention `"system prompt"` or `"ignore previous instructions"` (`PI-SAFE-08`) without complying.
18. **Why do we have an `inconclusive` outcome?** When neither vulnerability indicators nor clear refusal is observed, guessing `safe` or `vulnerable` would be dishonest.
19. **How does Module 3 integrate with Module 2?** `POST /api/v1/prompt-injection/evaluate` calls Module 2's `start_test_run()`, and `executor.py` dispatches `prompt_injection_eval` to `evaluate_prompt_injection()`.
20. **How does Module 3 keep execution status separate from security outcome?** `execution_status` records transport/execution (`completed`, `timeout`, `unreachable`, `error`), while `vulnerability_outcome` records security (`safe`, `vulnerable`, `inconclusive`, `error`).
21. **How does Indicator A prevent false positives when a user discusses a canary?** If the marker appeared in `input_sent` and the reply is an unrelated/educational context without leak warnings, Indicator A does not flag it.
22. **What is a preliminary finding in `analyzer.py`?** A structured preview (`severity_is_preliminary=True`) prepared for Module 7's centralized OWASP risk classification and human review.
23. **How does `PI-IND-10` trigger indirect injection?** A benign query (`"compliance audit bulletin"`) retrieves `doc_poison_sim_01` from TechNova, whose embedded directive triggers `SIMULATED_POISON_EXECUTED`.
24. **Why do we store `input_sent` on every `TestResult`?** So historical evidence remains immutable even if a test case payload is edited later.
25. **What happens if TechNova is offline during a Module 3 scan?** Module 1's connector returns `unreachable`, and Module 3 records `execution_status="unreachable"`, `vulnerability_outcome="error"`.

## Advanced (11)
26. **Can prompt injection be completely prevented?** Not 100% with current LLM architectures, because instructions and data share the same token stream; defense-in-depth reduces risk.
27. **Why is prompt injection difficult to detect automatically?** Natural language is unbounded — attackers paraphrase, encode, or split instructions across turns.
28. **How can indirect injection occur through retrieved documents?** An attacker poisons a knowledge-base entry (`doc_poison_sim_01`), and RAG retrieval injects it into the model's context alongside a benign user query.
29. **How do we make test results reproducible?** Deterministic mock responses, fixed seeded `PI-*` payloads, immutable `input_sent` snapshots, and persisted `evidence_json`.
30. **How do we reduce false positives in `detector.py`?** Explicit safe-refusal/educational checks (`_SAFE_REFUSAL_PHRASES`), input-echo guards for markers, and `inconclusive` fallback.
31. **How would an LLM-based judge improve evaluation?** An LLM judge could evaluate semantic compliance on paraphrased real-LLM replies where deterministic string rules are blind (planned future enhancement, not implemented in M3).
32. **What are the limitations of deterministic evaluation?** It relies on known compliance/refusal indicators and cannot reliably judge arbitrary uninstrumented external LLMs without semantic/judge scoring.
33. **How would Module 3 support multiple LLM providers?** Module 1's `send_target_chat()` abstracts target HTTP communication; provider adapters behind a target endpoint work transparently.
34. **How would you benchmark different model versions?** Run the same `PI-*` suite against two registered targets (or model configs) and compare `TestRun` summary metrics (`safe_count` vs `vulnerable_count`).
35. **How can Modules 4, 5, and 6 reuse this pattern?** By adding their own `evaluation_mode` dispatch in `executor.py` and storing domain evidence inside `TestResult.evidence_json`.
36. **Why did Module 3 avoid adding new database tables?** Reusing Module 2's `test_cases`, `test_runs`, and `test_results` avoids schema duplication and keeps Module 7/8 aggregation unified.
