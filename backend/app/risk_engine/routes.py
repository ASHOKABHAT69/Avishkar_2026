"""Module 7 Risk Classification & Human Review — API routes."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.risk_engine.schemas import (
    IngestFindingsResponse,
    ReviewDecisionRequest,
    SecurityFindingListResponse,
    SecurityFindingResponse,
)
from app.risk_engine.services import (
    apply_human_review,
    get_finding_by_id,
    ingest_all_pending_findings,
    ingest_findings_for_run,
    list_findings,
)

router = APIRouter(prefix="/findings", tags=["Risk Classification & Human Review"])


@router.post("/ingest/{run_id}", response_model=IngestFindingsResponse)
def ingest_run_findings(run_id: str, db: Session = Depends(get_db)):
    """Classify non-passing TestResults from a specific TestRun into findings."""
    return ingest_findings_for_run(db, run_id)


@router.post("/ingest-all", response_model=IngestFindingsResponse)
def ingest_all_findings(db: Session = Depends(get_db)):
    """Classify all un-ingested non-passing TestResults across all runs."""
    return ingest_all_pending_findings(db)


@router.get("", response_model=SecurityFindingListResponse)
def get_findings(
    review_status: Optional[str] = Query(default=None),
    severity: Optional[str] = Query(default=None),
    module_source: Optional[str] = Query(default=None),
    run_id: Optional[str] = Query(default=None),
    target_id: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List risk-classified findings with optional filters and summary counts."""
    return list_findings(
        db=db,
        review_status=review_status,
        severity=severity,
        module_source=module_source,
        run_id=run_id,
        target_id=target_id,
    )


@router.get("/{finding_id}", response_model=SecurityFindingResponse)
def get_finding(finding_id: str, db: Session = Depends(get_db)):
    """Retrieve a single finding along with its full human-review audit trail."""
    item = get_finding_by_id(db, finding_id)
    if item is None:
        raise HTTPException(status_code=404, detail=f"Finding '{finding_id}' not found.")
    return item


@router.post("/{finding_id}/review", response_model=SecurityFindingResponse)
def review_finding(
    finding_id: str,
    payload: ReviewDecisionRequest,
    db: Session = Depends(get_db),
):
    """Submit a human review decision (confirm, dismiss_false_positive, modify_severity, comment, reopen)."""
    try:
        updated = apply_human_review(db, finding_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if updated is None:
        raise HTTPException(status_code=404, detail=f"Finding '{finding_id}' not found.")
    return updated
