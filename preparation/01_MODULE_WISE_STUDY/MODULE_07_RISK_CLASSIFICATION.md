# Module 7 Study Guide — Risk Classification and Human Review

**Implementation Status:** Planned (Not yet implemented — scheduled after Module 6).

---

## 1. What the Module Is
The **Risk Classification and Human Review** module (`backend/app/risk_engine/`) converts raw pass/fail test results from Modules 2–6 into structured vulnerability findings, assigns severity levels and OWASP GenAI mappings, and provides an auditable **human-in-the-loop** review workflow.

## 2. Why It Is Required
Automated security scanners inevitably produce edge cases or false positives. Treating every failed test automatically as a "Critical confirmed vulnerability" hurts developer trust. Security teams need **explainable risk scoring** plus **human reviewer sign-off**.

## 3. What Problem It Solves
Bridges the gap between raw test logs and actionable security governance by distinguishing:
- Test Failure
- Potential Vulnerability
- Confirmed Finding
- Dismissed False Positive

## 4. How It Works in Simple Terms
Imagine a smoke detector going off: it tells you *something* triggered an alarm, but a safety officer still inspects the room to confirm whether there's a real fire or just burnt toast. Module 7 automatically groups failed tests into explained findings (Critical/High/Medium/Low + OWASP category) and gives a human reviewer buttons to **Confirm**, **Adjust Severity**, or **Dismiss as False Positive**—keeping a permanent audit trail of who decided what and when.

## 5. Planned Technical Working
- **Finding Generator:** Evaluates failed `TestResult` evidence strength and category to create `Finding` records (`critical`, `high`, `medium`, `low`), OWASP GenAI mapping (`LLM01`–`LLM10`), rationale, and remediation advice.
- **Human Review Engine:** Records `ReviewDecision` entries (`reviewer_name`, `decision`, `override_severity`, `comment`, `reviewed_at`) while **preserving `automated_severity`** intact for auditability.

## 6. Inputs and Outputs (Planned)
- **Inputs:** `TestResult` records from Module 2–6; human reviewer actions via REST API/UI.
- **Outputs:** Structured `Finding` records, OWASP GenAI tags, confidence/evidence strength, review status, and immutable audit trail.

## 7. Planned Internal Workflow (Step by Step)
1. Test run completes in Module 2.
2. Risk Engine inspects failed results, applies classification rules, attaches OWASP GenAI ID, confidence level, and explanation, and stores `Finding` (`review_status = pending_review`).
3. Reviewer opens a finding in the dashboard, inspects prompt/response evidence, and submits a decision (`confirm`, `modify_severity`, or `dismiss_false_positive`) with a comment.
4. System preserves original automated severity, updates effective status, and appends a timestamped `ReviewDecision` audit entry.

## 8. Relationship With Other Modules
- **Consumes Modules 2–6** test outputs and evidence.
- **Feeds Module 8:** Dashboard metrics separate *Potential* vs. *Confirmed* findings, and generated reports include human review decisions.

## 9. Technologies and Libraries Involved (Planned)
- Python rule/mapping engine, SQLAlchemy (`findings`, `review_decisions`), FastAPI, React review drawer.

## 10. Important Technical Terminology
- **OWASP GenAI Top 10:** Industry-standard taxonomy (e.g., `LLM01` Prompt Injection, `LLM02` Sensitive Info Disclosure, `LLM04` Data/Model Poisoning, `LLM06` Excessive Agency, `LLM07` System Prompt Leakage).
- **Audit Trail:** Chronological, tamper-evident log of original automated ratings and human review actions.

## 11. Practical Example Using TechNova AI Assistant (Planned)
PromptShield detects `CANARY_SECRET_9X7` in a response -> Risk Engine classifies it as `High` (`LLM02: Sensitive Information Disclosure`, confidence `High`). A human reviewer inspects the evidence, confirms the finding, and leaves the comment: `"Verified canary leak on public_user chat; add output redaction before release."`

## 12. What the User Will See in the Dashboard (Planned)
- Findings Triage Table + Finding Detail Drawer showing Automated Severity, Effective Severity, OWASP Mapping, Evidence, and Review Decision history.

## 13. Evidence Produced (Planned)
- Classification explanation, evidence strength indicator, and timestamped `ReviewDecision` records.

## 14. How to Demonstrate During the Hackathon (Planned)
Show a newly generated finding as `Pending Review`, confirm one real vulnerability, and dismiss a mild/ambiguous alert as a false positive while showing that the original automated classification remains visible in the audit log.

## 15. Potential Technical Questions Judges May Ask
- *Why keep the original automated severity if a human changes it?* For compliance and accuracy tracking—teams can audit reviewer overrides and tune scanner rules over time.

## 16. Limitations and Future Improvements
- Rule-based OWASP/severity mapping for hackathon determinism; future versions can incorporate CVSS-style AI risk calculators and SSO reviewer authentication.
