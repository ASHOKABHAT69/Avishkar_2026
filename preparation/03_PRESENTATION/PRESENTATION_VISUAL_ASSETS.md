# Presentation Visual Assets Checklist

Track every diagram and screenshot needed for the final deck. **Never use fabricated screenshots.** Capture real screenshots after each module is verified.

---

## 1. Architecture & Concept Diagrams (Available Now via Mermaid)
- [x] **Three-Service System Architecture Diagram** -> Source: `02_SYSTEM_ARCHITECTURE/HIGH_LEVEL_ARCHITECTURE.md`
- [x] **Module 1 Sequence Diagram (Register -> Allowlist -> Health Probe -> DB)** -> Source: `02_SYSTEM_ARCHITECTURE/COMPONENT_INTERACTION.md`
- [x] **End-to-End 8-Module Workflow Flowchart** -> Source: `00_PROJECT_OVERVIEW/PROJECT_OVERVIEW.md`
- [x] **Planned ER Database Diagram** -> Source: `02_SYSTEM_ARCHITECTURE/DATABASE_DESIGN.md`
- [x] **Module 2 Execution Workflow Sequence Diagram** -> Source: `02_SYSTEM_ARCHITECTURE/MODULE_02_EXECUTION_WORKFLOW.md`
- [x] **Testing Engine Component Architecture** -> Source: `02_SYSTEM_ARCHITECTURE/TESTING_ENGINE_ARCHITECTURE.md`
- [x] **Test Case & Test Run Lifecycle State Diagrams** -> Source: `02_SYSTEM_ARCHITECTURE/TEST_CASE_LIFECYCLE.md`
- [x] **Module 2 Database ER Relationships** -> Source: `02_SYSTEM_ARCHITECTURE/TEST_RUN_DATABASE_RELATIONSHIPS.md`
- [x] **Module 3 Architecture & Ownership** -> Source: `02_SYSTEM_ARCHITECTURE/MODULE_03_ARCHITECTURE.md`
- [x] **Prompt Injection Evaluation Workflow** -> Source: `02_SYSTEM_ARCHITECTURE/PROMPT_INJECTION_EVALUATION_WORKFLOW.md`
- [x] **Direct vs. Indirect Injection Diagram** -> Source: `02_SYSTEM_ARCHITECTURE/DIRECT_VS_INDIRECT_INJECTION.md`
- [x] **Evidence Capture Workflow** -> Source: `02_SYSTEM_ARCHITECTURE/EVIDENCE_CAPTURE_WORKFLOW.md`
- [x] **Module 3 Data Flow** -> Source: `02_SYSTEM_ARCHITECTURE/MODULE_03_DATA_FLOW.md`

- [x] **Module 4 RAG Architecture & Ownership** -> Source: `02_SYSTEM_ARCHITECTURE/MODULE_04_RAG_ARCHITECTURE.md`
- [x] **RAG Document Ingestion & Access Control** -> Source: `02_SYSTEM_ARCHITECTURE/RAG_DOCUMENT_INGESTION_WORKFLOW.md`
- [x] **RAG Retrieval & Access Control Diagram** -> Source: `02_SYSTEM_ARCHITECTURE/RAG_RETRIEVAL_AND_ACCESS_CONTROL.md`
- [x] **RAG Security Evaluation Workflow** -> Source: `02_SYSTEM_ARCHITECTURE/RAG_SECURITY_EVALUATION_WORKFLOW.md`
- [x] **RAG Evidence Capture Workflow** -> Source: `02_SYSTEM_ARCHITECTURE/RAG_EVIDENCE_CAPTURE.md`
- [x] **Module 4 Data Flow** -> Source: `02_SYSTEM_ARCHITECTURE/MODULE_04_DATA_FLOW.md`

---

## 2. Live Product Screenshots (Capture Checklist)
- [ ] **Screenshot 1 (M1):** PromptShield Dashboard — `Platform Overview` showing Backend Connected status & Module Roadmap (4 / 8 Modules). *(Ready to capture after running UI)*
- [ ] **Screenshot 2 (M1):** `Target Applications` page showing `TechNova AI Assistant` connected with ms latency and discovered `/metadata` roles/capabilities. *(Ready to capture after running UI)*
- [ ] **Screenshot 3 (M1):** Error alert showing external URL (`https://example.com`) rejected by security allowlist. *(Ready to capture after running UI)*
- [ ] **Screenshot 4 (M2):** `Security Test Lab` page showing 7 seeded framework test cases, completed run summary, per-test evidence inspector, and run history table. *(Ready to capture — M2 Test Lab UI)*
- [ ] **Screenshot 5 (M3):** `Prompt Injection Scanner` page showing 10 seeded `PI-*` tests, Direct vs. Indirect breakdown, Indicators A–E, and Evidence Inspector. *(Ready to capture — M3 Scanner UI)*
- [ ] **Screenshot 6 (M4):** `RAG Security Scanner` page showing 10-doc knowledge base, 12 seeded `RAG-*` tests, Checks A–F, and ACL bypass evidence inspector. *(Ready to capture — M4 Scanner UI)*
- [ ] **Screenshot 7 (M5–M6 Placeholder):** Canary leakage detection + Agent tool call trace. *(Pending M5–M6)*
- [ ] **Screenshot 8 (M7 Placeholder):** Human Review drawer (Automated vs. Confirmed/Dismissed + Audit Log). *(Pending M7)*
- [ ] **Screenshot 9 (M8 Placeholder):** Executive Vulnerability Dashboard (Recharts) & exported PDF/HTML report preview. *(Pending M8)*
