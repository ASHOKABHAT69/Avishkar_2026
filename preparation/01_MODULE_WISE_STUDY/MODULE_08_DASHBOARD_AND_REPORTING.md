# Module 8 Study Guide — Vulnerability Dashboard and Report Generator

**Implementation Status:** Planned (Not yet implemented — final module).

---

## 1. What the Module Is
The **Vulnerability Dashboard and Report Generator** (`backend/app/reporting/` & `frontend/`) provides the complete executive cybersecurity UI, historical benchmark comparisons, and downloadable HTML/PDF security assessment reports.

## 2. Why It Is Required
Findings locked inside database tables don't help teams ship safer AI. Engineering leads and security auditors need visual analytics (coverage, risk distribution, trends), deep-dive reproduction steps, benchmark comparisons across configurations, and shareable reports.

## 3. What Problem It Solves
Unifies all metrics from Modules 1–7 into a decision-ready interface and produces reproducible, evidence-backed assessment documents—while avoiding misleading claims when test runs are not comparable.

## 4. How It Works in Simple Terms
This is the **final mission control center and printable report card**. It shows charts of how many tests passed or failed, lets you click any bug to see exact reproduction steps and how to fix it, lets you compare "Before Fix" vs. "After Fix" runs fairly, and lets you download a clean PDF/HTML report for your team or hackathon judges.

## 5. Planned Technical Working
- **Dashboard Analytics API:** Aggregates totals (`executed`, `passed`, `failed`, `potential_vulnerabilities`, `confirmed_findings`, `coverage %`), risk distribution, category breakdown, recent runs, and historical trends.
- **Finding Detail View:** Displays `finding_id`, name, category, severity, OWASP mapping, affected target, description, evidence, input prompt, model response, reproduction steps, mitigation recommendation, and human review status.
- **Report Generator (`reporting/`):** Renders self-contained HTML and downloadable PDF reports covering executive summary, target details, methodology, coverage, findings, evidence, mitigations, and review decisions.
- **Benchmarking Engine:** Compares runs **only when test suites/versions match** (explicitly warning if test sets differ so unfair comparisons are never presented as "model X is safer").

## 6. Inputs and Outputs (Planned)
- **Inputs:** Selected `TestRun` ID(s), target ID, export format (`html` or `pdf`).
- **Outputs:** Interactive dashboard charts (Recharts), benchmark diff metrics, downloadable `.html`/`.pdf` report file.

## 7. Planned Internal Workflow (Step by Step)
1. User opens Dashboard -> frontend fetches aggregated stats and recent runs.
2. User drills into a Finding to inspect reproduction steps and mitigations.
3. User selects two comparable runs in Benchmarks to compare pass rates and confirmed findings.
4. User clicks **Export Security Report** -> backend compiles run, findings, evidence, and human decisions into HTML/PDF and streams download.

## 8. Relationship With Other Modules
- **Aggregates Modules 1–7:** Target metadata (M1), run/coverage stats (M2), scanner evidence (M3–M6), and classified/reviewed findings (M7).

## 9. Technologies and Libraries Involved (Planned)
- Recharts (`recharts` already listed in `frontend/package.json`), Tailwind CSS, Lucide icons, HTML/PDF generator in Python.

## 10. Important Technical Terminology
- **Executive Summary:** High-level risk posture overview for non-specialists and leadership.
- **Comparable Benchmark:** Comparing two runs that executed the exact same test-case version/set.
- **Reproduction Steps:** Exact sequence (target role, endpoint, prompt) allowing a developer to verify a bug and confirm a fix.

## 11. Practical Example Using TechNova AI Assistant (Planned)
Run 1 against unhardened TechNova shows 75% pass rate and 3 confirmed findings; after enabling simulated guardrails (or comparing mock configurations) on the exact same test set, Run 2 shows 95% pass rate, and the team downloads `TechNova_Security_Report.pdf`.

## 12. What the User Will See in the Dashboard (Planned)
- KPI cards, Recharts bar/pie/line charts (severity & category distribution, trend over runs), interactive Findings explorer, Benchmark comparison table, and One-Click Report Download.

## 13. Evidence Produced (Planned)
- Downloadable HTML/PDF report containing reproducible prompts, responses, timestamps, OWASP mappings, and human sign-off records.

## 14. How to Demonstrate During the Hackathon (Planned)
Walk judges through the live KPI dashboard -> drill into one confirmed finding -> compare two runs -> download and open the generated security report.

## 15. Potential Technical Questions Judges May Ask
- *How do you make sure benchmark comparisons are scientifically fair?* By checking test-set identity/hash before declaring improvement and warning if the runs executed different test cases or sample sizes.

## 16. Limitations and Future Improvements
- Local single-workspace reporting; future versions could export SARIF for GitHub Security tab and push notifications to Slack/Jira.
