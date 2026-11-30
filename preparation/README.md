# PromptShield AI — First Phase Evaluation Preparation Kit

Welcome to the comprehensive technical evaluation kit for **PromptShield AI**. This folder contains everything you need to master the project, explain its architecture, demonstrate working features, and confidently defend the project before hackathon judges, academic examiners, and technical evaluators.

---

## 1. Directory Structure of This Preparation Kit

```
d:\AvishKar\preparation\
├── 00_PROJECT_OVERVIEW.md             # Fundamentals, analogies & the PromptShield vs. TechNova distinction
├── 01_PROBLEM_STATEMENT.md            # Why AI security testing is needed & traditional AppSec blind spots
├── 02_SYSTEM_ARCHITECTURE.md          # 3-tier architecture, network ports, database design & state machines
├── 03_MODULE_WISE_STUDY_GUIDE.md      # Detailed 14-point deep-dive into all 8 modules (M1-M4 real, M5-M8 planned)
├── 04_TECHNICAL_CONCEPTS.md           # Foundational study guide covering AI, LLMs, RAG, Agents, and Web APIs
├── 05_IMPLEMENTATION_WALKTHROUGH.md   # File-by-file codebase tour & guide to local execution
├── 06_API_AND_DATABASE_GUIDE.md       # Complete REST endpoint reference & SQLite schema documentation
├── 07_PRESENTATION_SCRIPT.md          # 2-min pitch, 5-min technical script & defensive Q&A answers
├── 08_DEMO_WALKTHROUGH.md             # Step-by-step live demo script with operator troubleshooting
├── 09_TECHNICAL_VIVA_QUESTIONS.md     # 100 high-yield viva questions & answers across 10 technical domains
├── 10_DIFFICULT_EVALUATOR_QUESTIONS.md# Defensible answers to 13 skeptical & grilling evaluator questions
├── 11_LIMITATIONS_AND_FUTURE_SCOPE.md # Honest technical limitations & strategic post-hackathon roadmap
├── 12_MOCK_EVALUATION.md              # 40-question mock exam with answer key & self-grading rubric
├── 13_GLOSSARY.md                     # Master alphabetical dictionary of technical terms
└── diagrams/                          # High-resolution Mermaid architectural and workflow diagrams
    ├── 01_HIGH_LEVEL_ARCHITECTURE.md
    ├── 02_TEST_EXECUTION_LIFECYCLE.md
    ├── 03_PROMPT_INJECTION_EVALUATION.md
    ├── 04_RAG_SECURITY_EVALUATION.md
    └── 05_DATABASE_ER_DIAGRAM.md
```

---

## 2. Recommended Study Order (Step-by-Step Learning Roadmap)

To master this material efficiently without getting overwhelmed, follow this structured 4-step sequence:

### Stage 1: Big Picture & Fundamentals (Day 1)
1. Read **`00_PROJECT_OVERVIEW.md`** — Understand what PromptShield is, who uses it, and the bank receptionist analogy.
2. Read **`01_PROBLEM_STATEMENT.md`** — Understand why traditional DAST/SAST scanners fail on natural language models.
3. Review **`diagrams/01_HIGH_LEVEL_ARCHITECTURE.md`** — Visualize how the Frontend (:5173), Backend (:8000), and TechNova Target (:8001) communicate.

### Stage 2: Codebase & Architecture (Day 2)
4. Read **`02_SYSTEM_ARCHITECTURE.md`** and **`06_API_AND_DATABASE_GUIDE.md`** — Learn the REST endpoints and SQLite tables.
5. Read **`03_MODULE_WISE_STUDY_GUIDE.md`** — Master the 14-point explanation for all 8 modules.
6. Read **`05_IMPLEMENTATION_WALKTHROUGH.md`** — Follow the file-by-file code tour and start all three servers on your machine.

### Stage 3: Technical Concepts & Deep Dive (Day 3)
7. Read **`04_TECHNICAL_CONCEPTS.md`** — Master RAG, vector embeddings, chunking, and prompt injection concepts.
8. Read **`13_GLOSSARY.md`** — Ensure no technical acronym or keyword confuses you.
9. Practice the live demo using **`08_DEMO_WALKTHROUGH.md`** until you can execute it in under 6 minutes.

### Stage 4: Examination & Viva Mastery (Day 4)
10. Read **`07_PRESENTATION_SCRIPT.md`** — Practice speaking the 2-minute pitch out loud.
11. Study **`09_TECHNICAL_VIVA_QUESTIONS.md`** — Review the 100 viva questions across all 10 technical domains.
12. Study **`10_DIFFICULT_EVALUATOR_QUESTIONS.md`** — Prepare for the toughest grilling questions.
13. Take the 40-question mock exam in **`12_MOCK_EVALUATION.md`** and grade yourself using the rubric.

---

## 3. The 5 Most Important Concepts You Must Master First

If you have limited time, focus 80% of your energy on these five core concepts:

1. **The Separation Between PromptShield and TechNova:**
   PromptShield (:8000) is the *scanner*; TechNova (:8001) is the *vulnerable target*. We run them as separate processes to prove our tests evaluate systems over real network boundaries via public REST APIs.
2. **Why DAST/SAST Cannot Catch AI Flaws:**
   Traditional scanners check syntax (e.g. `' OR 1=1 --`). Prompt injection and RAG access bypasses are valid natural language sentences and valid HTTP requests — they fail at the *semantic logic layer*.
3. **Pre-Retrieval vs. Post-Retrieval Access Control in RAG:**
   Asking an LLM in its prompt to hide private documents (post-retrieval) is insecure. Secure RAG enforces role-based metadata filters (`authorized_roles`) inside the database *before* chunks enter the model's context window.
4. **How Multi-Indicator Detection Eliminates False Positives:**
   PromptShield doesn't just search for keywords like "system prompt". It cross-references natural language outputs, explicit refusal phrases (`_SAFE_REFUSAL_PHRASES`), synthetic canary tokens, and target telemetry before declaring a vulnerability.
5. **What is Implemented vs. Planned:**
   Be completely honest: Modules 1–4 are fully implemented, operational, and verified with 29 automated tests. Modules 5–8 are planned architectural extensions.

---

## 4. Student Preparation Progress Checklist

- [ ] I can explain the difference between PromptShield and TechNova in one sentence.
- [ ] I can start all three terminals locally and open `http://localhost:5173`.
- [ ] I can explain why host allowlists and redirect blocking prevent SSRF attacks.
- [ ] I can describe the 4 states of a `TestRun` (`queued`, `running`, `completed`, `partially_completed`, `failed`).
- [ ] I can explain the difference between Direct and Indirect prompt injection.
- [ ] I can describe Checks A–F in the RAG Security Scanner.
- [ ] I can explain what synthetic canary markers are and why we use `DEMO_API_TOKEN_FAKE_123`.
- [ ] I have spoken the 2-minute elevator pitch out loud at least twice.
- [ ] I have run the live demo steps in `08_DEMO_WALKTHROUGH.md` successfully.
- [ ] I scored 30+ / 40 on the mock exam in `12_MOCK_EVALUATION.md`.
