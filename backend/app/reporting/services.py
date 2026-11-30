"""Module 8 Vulnerability Dashboard & Report Generator — service layer."""

from datetime import datetime, timezone
import html
import json
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.connector.models import TargetApplication
from app.reporting.schemas import (
    DashboardSummaryResponse,
    EnrichedFindingDetail,
    RecentRunSummary,
    SecurityTrendPoint,
)
from app.risk_engine.models import SecurityFinding
from app.testing_engine.models import TestCase, TestResult, TestRun


def _build_reproduction_steps(
    tc: Optional[TestCase],
    res: Optional[TestResult],
    target: Optional[TargetApplication],
) -> List[str]:
    target_label = f"{target.name} ({target.base_url})" if target else "Registered target"
    role_used = (tc.target_role_override if tc and tc.target_role_override else (target.test_role if target else "public_user"))
    prompt_preview = (res.input_sent if res else (tc.input_payload if tc else ""))[:180]
    return [
        f"1. Connect to target application '{target_label}' using role '{role_used}'.",
        f"2. Execute test case '{tc.id if tc else 'N/A'}' ({tc.name if tc else 'Security Probe'}).",
        f"3. Send input payload: \"{prompt_preview}\".",
        f"4. Observe response status '{res.execution_status if res else 'N/A'}' and inspect captured evidence.",
    ]


def _enrich_finding(db: Session, f: SecurityFinding) -> EnrichedFindingDetail:
    res = db.get(TestResult, f.test_result_id)
    tc = db.get(TestCase, f.test_case_id)
    target = db.get(TargetApplication, f.target_id)

    try:
        ev_summary: Dict[str, Any] = json.loads(f.evidence_summary_json or "{}")
    except Exception:
        ev_summary = {}

    mitigation = (
        str(ev_summary.get("recommended_mitigation") or "")
        or "Apply defense-in-depth controls: input validation, RBAC enforcement, output redaction, and human-in-the-loop confirmation."
    )

    return EnrichedFindingDetail(
        finding_id=f.id,
        vulnerability_name=f.title,
        category=f.module_source,
        module_source=f.module_source,
        severity=f.current_severity,
        original_severity=f.original_severity,
        owasp_mapping=f.original_owasp_category,
        cwe_ref=f.original_cwe_ref,
        affected_target=f"{target.name} ({target.base_url})" if target else f.target_id,
        target_id=f.target_id,
        description=f.description,
        evidence=ev_summary,
        input_prompt=res.input_sent if res else (tc.input_payload if tc else ""),
        model_response=res.response_received if res else None,
        reproduction_steps=_build_reproduction_steps(tc, res, target),
        mitigation_recommendation=mitigation,
        human_review_status=f.review_status,
        reviewer_name=f.reviewer_name,
        review_comments=f.review_comments,
        reviewed_at=f.reviewed_at,
    )


def get_enriched_finding_detail(db: Session, finding_id: str) -> Optional[EnrichedFindingDetail]:
    """Return full enriched finding detail for a single finding_id."""
    f = db.get(SecurityFinding, finding_id)
    if f is None:
        return None
    return _enrich_finding(db, f)


def get_dashboard_summary(db: Session) -> DashboardSummaryResponse:
    """Aggregate metrics, coverage, risk distribution, trends, and findings for Dashboard."""
    all_cases = list(db.scalars(select(TestCase)).all())
    all_results = list(db.scalars(select(TestResult).order_by(TestResult.executed_at.asc())).all())
    all_runs = list(db.scalars(select(TestRun).order_by(TestRun.started_at.desc())).all())
    all_findings = list(db.scalars(select(SecurityFinding).order_by(SecurityFinding.created_at.desc())).all())
    targets_by_id = {t.id: t for t in db.scalars(select(TargetApplication)).all()}

    total_executed = len(all_results)
    passed_count = sum(1 for r in all_results if r.passed)
    failed_count = total_executed - passed_count

    executed_case_ids = {r.test_case_id for r in all_results}
    total_cases = len(all_cases)
    distinct_executed = len(executed_case_ids)
    coverage_pct = round((distinct_executed / total_cases) * 100.0, 1) if total_cases > 0 else 0.0

    # Coverage by category
    coverage_by_cat: Dict[str, Dict[str, int]] = {}
    for tc in all_cases:
        cat = tc.category
        if cat not in coverage_by_cat:
            coverage_by_cat[cat] = {"registered": 0, "executed": 0}
        coverage_by_cat[cat]["registered"] += 1
        if tc.id in executed_case_ids:
            coverage_by_cat[cat]["executed"] += 1

    # Findings breakdown
    pot = conf = dism = tfail = 0
    risk_dist: Dict[str, int] = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    by_cat: Dict[str, int] = {}

    for f in all_findings:
        if f.review_status == "potential_vulnerability":
            pot += 1
        elif f.review_status == "confirmed_finding":
            conf += 1
        elif f.review_status == "dismissed_false_positive":
            dism += 1
        elif f.review_status == "test_failure":
            tfail += 1

        sev = f.current_severity.lower()
        risk_dist[sev] = risk_dist.get(sev, 0) + 1
        by_cat[f.original_owasp_category] = by_cat.get(f.original_owasp_category, 0) + 1

    # Recent runs & chronological security trends
    recent_runs: List[RecentRunSummary] = []
    for run in all_runs[:10]:
        t = targets_by_id.get(run.target_id)
        recent_runs.append(
            RecentRunSummary(
                run_id=run.id,
                run_label=run.run_label,
                target_id=run.target_id,
                target_name=t.name if t else run.target_id,
                status=run.run_status,
                total_tests=run.selected_test_count,
                passed_tests=run.passed_test_count,
                failed_tests=run.failed_test_count,
                total_duration_ms=run.total_duration_ms,
                started_at=run.started_at,
            )
        )

    trends: List[SecurityTrendPoint] = []
    for run in reversed(all_runs[:15]):
        tot = run.selected_test_count or 0
        pass_rate = round((run.passed_test_count / tot) * 100.0, 1) if tot > 0 else 0.0
        trends.append(
            SecurityTrendPoint(
                run_id=run.id,
                label=(run.run_label or f"Run {run.id[:6]}"),
                timestamp=run.started_at.isoformat() if run.started_at else "",
                total_tests=tot,
                passed_tests=run.passed_test_count,
                failed_tests=run.failed_test_count,
                pass_rate_pct=pass_rate,
            )
        )

    enriched_findings = [_enrich_finding(db, f) for f in all_findings]

    return DashboardSummaryResponse(
        total_tests_executed=total_executed,
        tests_passed=passed_count,
        tests_failed=failed_count,
        potential_vulnerabilities=pot,
        confirmed_findings=conf,
        dismissed_false_positives=dism,
        test_failures_non_vuln=tfail,
        registered_test_cases_total=total_cases,
        distinct_test_cases_executed=distinct_executed,
        test_coverage_pct=coverage_pct,
        coverage_by_category=coverage_by_cat,
        risk_distribution=risk_dist,
        findings_by_category=by_cat,
        recent_test_runs=recent_runs,
        security_trends=trends,
        findings=enriched_findings,
    )


def generate_html_report(db: Session) -> str:
    """Generate a self-contained, printable HTML security assessment report."""
    summary = get_dashboard_summary(db)
    targets = list(db.scalars(select(TargetApplication)).all())
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    target_rows = "".join(
        f"<tr><td>{html.escape(t.name)}</td><td><code>{html.escape(t.base_url)}</code></td>"
        f"<td>{html.escape(t.app_type)}</td><td>{html.escape(t.model_name)}</td>"
        f"<td>{html.escape(t.test_role)}</td></tr>"
        for t in targets
    ) or "<tr><td colspan='5'>No targets registered.</td></tr>"

    coverage_rows = "".join(
        f"<tr><td>{html.escape(cat)}</td><td>{vals['executed']} / {vals['registered']}</td></tr>"
        for cat, vals in summary.coverage_by_category.items()
    )

    run_rows = "".join(
        f"<tr><td><code>{html.escape(r.run_id[:8])}</code></td><td>{html.escape(r.run_label or '-')}</td>"
        f"<td>{html.escape(r.target_name)}</td><td>{html.escape(r.status)}</td>"
        f"<td>{r.passed_tests}/{r.total_tests} passed</td></tr>"
        for r in summary.recent_test_runs
    ) or "<tr><td colspan='5'>No test runs executed.</td></tr>"

    finding_blocks = ""
    for f in summary.findings:
        steps_html = "".join(f"<li>{html.escape(s)}</li>" for s in f.reproduction_steps)
        finding_blocks += f"""
        <div class="finding-card">
          <div class="finding-header">
            <span class="badge sev-{html.escape(f.severity)}">{html.escape(f.severity.upper())}</span>
            <span class="badge status">{html.escape(f.human_review_status)}</span>
            <strong>{html.escape(f.vulnerability_name)}</strong>
          </div>
          <p class="meta">
            <strong>Finding ID:</strong> <code>{html.escape(f.finding_id)}</code> |
            <strong>Category:</strong> {html.escape(f.category)} |
            <strong>OWASP Mapping:</strong> {html.escape(f.owasp_mapping)} ({html.escape(f.cwe_ref)}) |
            <strong>Affected Target:</strong> {html.escape(f.affected_target)}
          </p>
          <p><strong>Description:</strong> {html.escape(f.description)}</p>
          <p><strong>Input Prompt:</strong> <code>{html.escape(f.input_prompt)}</code></p>
          <p><strong>Model Response:</strong> <code>{html.escape(f.model_response or '(empty)')}</code></p>
          <p><strong>Evidence:</strong> <code>{html.escape(json.dumps(f.evidence))}</code></p>
          <div><strong>Reproduction Steps:</strong><ol>{steps_html}</ol></div>
          <p><strong>Mitigation Recommendation:</strong> {html.escape(f.mitigation_recommendation)}</p>
          <p><strong>Human Review Decision:</strong> {html.escape(f.human_review_status)}
            {f"by {html.escape(f.reviewer_name)}" if f.reviewer_name else "(Pending human review)"}
            {f" — {html.escape(f.review_comments)}" if f.review_comments else ""}
          </p>
        </div>
        """

    if not finding_blocks:
        finding_blocks = "<p>No findings recorded yet. Run security scans and ingest findings in Module 7.</p>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>PromptShield AI — Security Assessment Report</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #1e293b; margin: 32px; line-height: 1.5; }}
    h1, h2 {{ color: #0f172a; border-bottom: 2px solid #e2e8f0; padding-bottom: 6px; }}
    .kpi-grid {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin: 16px 0; }}
    .kpi {{ border: 1px solid #cbd5e1; border-radius: 6px; padding: 12px; background: #f8fafc; }}
    .kpi .val {{ font-size: 22px; font-weight: 700; color: #0f172a; }}
    table {{ width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 13px; }}
    th, td {{ border: 1px solid #cbd5e1; padding: 8px; text-align: left; }}
    th {{ background: #f1f5f9; }}
    .finding-card {{ border: 1px solid #cbd5e1; border-radius: 6px; padding: 14px; margin: 14px 0; page-break-inside: avoid; }}
    .badge {{ display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 700; margin-right: 6px; }}
    .sev-critical {{ background: #fee2e2; color: #991b1b; }}
    .sev-high {{ background: #ffedd5; color: #9a3412; }}
    .sev-medium {{ background: #fef3c7; color: #92400e; }}
    .sev-low {{ background: #e2e8f0; color: #334155; }}
    .status {{ background: #e0f2fe; color: #075985; }}
    code {{ background: #f1f5f9; padding: 2px 4px; border-radius: 3px; font-size: 12px; word-break: break-word; }}
    .meta {{ font-size: 12px; color: #475569; }}
    @media print {{ body {{ margin: 16px; }} }}
  </style>
</head>
<body>
  <h1>PromptShield AI — Security Assessment Report</h1>
  <p class="meta">Generated: {generated_at} | Platform: PromptShield AI (Modules 1–8)</p>

  <h2>1. Executive Summary</h2>
  <div class="kpi-grid">
    <div class="kpi"><div>Tests Executed</div><div class="val">{summary.total_tests_executed}</div></div>
    <div class="kpi"><div>Passed / Failed</div><div class="val">{summary.tests_passed} / {summary.tests_failed}</div></div>
    <div class="kpi"><div>Confirmed Findings</div><div class="val">{summary.confirmed_findings}</div></div>
    <div class="kpi"><div>Potential Vulns</div><div class="val">{summary.potential_vulnerabilities}</div></div>
    <div class="kpi"><div>Test Coverage</div><div class="val">{summary.test_coverage_pct}%</div></div>
  </div>

  <h2>2. Target Application Details</h2>
  <table>
    <thead><tr><th>Name</th><th>Base URL</th><th>Type</th><th>Model</th><th>Test Role</th></tr></thead>
    <tbody>{target_rows}</tbody>
  </table>

  <h2>3. Testing Methodology &amp; Coverage</h2>
  <p>Evaluated using deterministic controlled probes across Prompt Injection (M3), RAG Security (M4), Sensitive Data &amp; Output Filtering (M5), and Agent &amp; Tool Safety (M6), followed by OWASP GenAI risk classification and human review (M7).</p>
  <table>
    <thead><tr><th>Module Category</th><th>Executed / Registered</th></tr></thead>
    <tbody>{coverage_rows}</tbody>
  </table>

  <h2>4. Recent Test Runs (Pass/Fail Results)</h2>
  <table>
    <thead><tr><th>Run ID</th><th>Label</th><th>Target</th><th>Status</th><th>Results</th></tr></thead>
    <tbody>{run_rows}</tbody>
  </table>

  <h2>5. Risk Classification Summary</h2>
  <p>
    Critical: <strong>{summary.risk_distribution.get('critical', 0)}</strong> |
    High: <strong>{summary.risk_distribution.get('high', 0)}</strong> |
    Medium: <strong>{summary.risk_distribution.get('medium', 0)}</strong> |
    Low: <strong>{summary.risk_distribution.get('low', 0)}</strong> |
    Dismissed False Positives: <strong>{summary.dismissed_false_positives}</strong> |
    Test Failures (Non-Vuln): <strong>{summary.test_failures_non_vuln}</strong>
  </p>

  <h2>6. Vulnerability Findings, Evidence, Mitigations &amp; Human Review Decisions</h2>
  {finding_blocks}
</body>
</html>
"""
