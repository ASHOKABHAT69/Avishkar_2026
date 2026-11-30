"""Module 7 Risk Classification & Human Review — service layer & audit trail."""

from datetime import datetime, timezone
import json
from typing import Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.risk_engine.classifier import classify_test_result
from app.risk_engine.models import FindingAuditLog, SecurityFinding
from app.risk_engine.schemas import (
    AuditLogEntryResponse,
    FindingsSummaryMetrics,
    IngestFindingsResponse,
    ReviewDecisionRequest,
    SecurityFindingListResponse,
    SecurityFindingResponse,
)
from app.testing_engine.models import TestCase, TestResult


def _to_audit_response(log: FindingAuditLog) -> AuditLogEntryResponse:
    return AuditLogEntryResponse(
        id=log.id,
        finding_id=log.finding_id,
        action=log.action,
        actor=log.actor,
        previous_status=log.previous_status,
        new_status=log.new_status,
        previous_severity=log.previous_severity,
        new_severity=log.new_severity,
        comment=log.comment,
        created_at=log.created_at,
    )


def _to_finding_response(finding: SecurityFinding, include_audit: bool = True) -> SecurityFindingResponse:
    try:
        ev_summary = json.loads(finding.evidence_summary_json or "{}")
    except Exception:
        ev_summary = {}

    return SecurityFindingResponse(
        id=finding.id,
        test_result_id=finding.test_result_id,
        run_id=finding.run_id,
        target_id=finding.target_id,
        test_case_id=finding.test_case_id,
        module_source=finding.module_source,
        title=finding.title,
        description=finding.description,
        original_severity=finding.original_severity,
        original_owasp_category=finding.original_owasp_category,
        original_cwe_ref=finding.original_cwe_ref,
        original_status=finding.original_status,
        classification_explanation=finding.classification_explanation,
        confidence=finding.confidence,
        evidence_strength=finding.evidence_strength,
        evidence_summary=ev_summary,
        current_severity=finding.current_severity,
        review_status=finding.review_status,
        reviewer_name=finding.reviewer_name,
        review_comments=finding.review_comments,
        reviewed_at=finding.reviewed_at,
        created_at=finding.created_at,
        updated_at=finding.updated_at,
        audit_trail=[_to_audit_response(log) for log in finding.audit_logs] if include_audit else [],
    )


def _ingest_results(db: Session, results: List[TestResult]) -> IngestFindingsResponse:
    ingested: List[SecurityFinding] = []
    skipped_existing = 0
    passed_ignored = 0

    existing_result_ids = set(db.scalars(select(SecurityFinding.test_result_id)).all())

    for res in results:
        if res.passed:
            passed_ignored += 1
            continue
        if res.id in existing_result_ids:
            skipped_existing += 1
            continue

        tc = db.get(TestCase, res.test_case_id)
        if tc is None:
            continue

        classified = classify_test_result(res, tc)
        if classified is None:
            passed_ignored += 1
            continue

        now = datetime.now(timezone.utc)
        finding = SecurityFinding(
            test_result_id=res.id,
            run_id=res.run_id,
            target_id=res.target_id,
            test_case_id=res.test_case_id,
            module_source=classified.module_source,
            title=classified.title,
            description=classified.description,
            original_severity=classified.original_severity,
            original_owasp_category=classified.original_owasp_category,
            original_cwe_ref=classified.original_cwe_ref,
            original_status=classified.original_status,
            classification_explanation=classified.classification_explanation,
            confidence=classified.confidence,
            evidence_strength=classified.evidence_strength,
            evidence_summary_json=json.dumps(classified.evidence_summary),
            current_severity=classified.original_severity,
            review_status=classified.original_status,
            created_at=now,
            updated_at=now,
        )
        db.add(finding)
        db.flush()

        audit = FindingAuditLog(
            finding_id=finding.id,
            action="created",
            actor="automated_classifier",
            previous_status=None,
            new_status=classified.original_status,
            previous_severity=None,
            new_severity=classified.original_severity,
            comment=classified.classification_explanation,
            created_at=now,
        )
        db.add(audit)
        existing_result_ids.add(res.id)
        ingested.append(finding)

    if ingested:
        db.commit()
        for f in ingested:
            db.refresh(f)

    return IngestFindingsResponse(
        ingested_count=len(ingested),
        skipped_existing_count=skipped_existing,
        passed_ignored_count=passed_ignored,
        findings=[_to_finding_response(f) for f in ingested],
    )


def ingest_findings_for_run(db: Session, run_id: str) -> IngestFindingsResponse:
    """Classify and persist findings for all non-passing results in a TestRun."""
    results = list(
        db.scalars(
            select(TestResult).where(TestResult.run_id == run_id).order_by(TestResult.executed_at.asc())
        ).all()
    )
    return _ingest_results(db, results)


def ingest_all_pending_findings(db: Session) -> IngestFindingsResponse:
    """Classify and persist findings for all un-ingested non-passing results across all runs."""
    results = list(db.scalars(select(TestResult).order_by(TestResult.executed_at.desc())).all())
    return _ingest_results(db, results)


def list_findings(
    db: Session,
    review_status: Optional[str] = None,
    severity: Optional[str] = None,
    module_source: Optional[str] = None,
    run_id: Optional[str] = None,
    target_id: Optional[str] = None,
) -> SecurityFindingListResponse:
    """List findings with optional filters and compute summary metrics."""
    stmt = select(SecurityFinding)
    if review_status:
        stmt = stmt.where(SecurityFinding.review_status == review_status)
    if severity:
        stmt = stmt.where(SecurityFinding.current_severity == severity)
    if module_source:
        stmt = stmt.where(SecurityFinding.module_source == module_source)
    if run_id:
        stmt = stmt.where(SecurityFinding.run_id == run_id)
    if target_id:
        stmt = stmt.where(SecurityFinding.target_id == target_id)

    stmt = stmt.order_by(SecurityFinding.created_at.desc())
    findings = list(db.scalars(stmt).all())

    pot = conf = dism = tfail = 0
    by_sev: Dict[str, int] = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    by_owasp: Dict[str, int] = {}

    for f in findings:
        if f.review_status == "potential_vulnerability":
            pot += 1
        elif f.review_status == "confirmed_finding":
            conf += 1
        elif f.review_status == "dismissed_false_positive":
            dism += 1
        elif f.review_status == "test_failure":
            tfail += 1

        sev = f.current_severity.lower()
        by_sev[sev] = by_sev.get(sev, 0) + 1
        by_owasp[f.original_owasp_category] = by_owasp.get(f.original_owasp_category, 0) + 1

    return SecurityFindingListResponse(
        total=len(findings),
        metrics=FindingsSummaryMetrics(
            total=len(findings),
            potential_vulnerability_count=pot,
            confirmed_finding_count=conf,
            dismissed_false_positive_count=dism,
            test_failure_count=tfail,
            by_severity=by_sev,
            by_owasp=by_owasp,
        ),
        findings=[_to_finding_response(f) for f in findings],
    )


def get_finding_by_id(db: Session, finding_id: str) -> Optional[SecurityFindingResponse]:
    """Retrieve a single SecurityFinding with its full audit trail."""
    finding = db.get(SecurityFinding, finding_id)
    if finding is None:
        return None
    return _to_finding_response(finding, include_audit=True)


def apply_human_review(
    db: Session,
    finding_id: str,
    payload: ReviewDecisionRequest,
) -> Optional[SecurityFindingResponse]:
    """Apply a human reviewer decision while preserving original automated classification."""
    finding = db.get(SecurityFinding, finding_id)
    if finding is None:
        return None

    now = datetime.now(timezone.utc)
    prev_status = finding.review_status
    prev_severity = finding.current_severity
    new_status = prev_status
    new_severity = prev_severity

    if payload.decision == "confirm":
        new_status = "confirmed_finding"
        action = "confirmed"
    elif payload.decision == "dismiss_false_positive":
        new_status = "dismissed_false_positive"
        action = "dismissed_false_positive"
    elif payload.decision == "reopen":
        new_status = finding.original_status
        action = "reopened"
    elif payload.decision == "modify_severity":
        if not payload.new_severity:
            raise ValueError("new_severity is required for 'modify_severity' decision.")
        new_severity = payload.new_severity
        action = "severity_modified"
    else:
        action = "comment_added"

    if payload.new_severity and payload.decision != "modify_severity":
        new_severity = payload.new_severity

    finding.review_status = new_status
    finding.current_severity = new_severity
    finding.reviewer_name = payload.reviewer_name.strip()
    if payload.comment is not None and payload.comment.strip():
        finding.review_comments = payload.comment.strip()
    finding.reviewed_at = now
    finding.updated_at = now

    audit = FindingAuditLog(
        finding_id=finding.id,
        action=action,
        actor=finding.reviewer_name,
        previous_status=prev_status,
        new_status=new_status,
        previous_severity=prev_severity,
        new_severity=new_severity,
        comment=payload.comment.strip() if payload.comment else None,
        created_at=now,
    )
    db.add(audit)
    db.commit()
    db.refresh(finding)
    return _to_finding_response(finding, include_audit=True)
