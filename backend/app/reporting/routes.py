"""Module 8 Vulnerability Dashboard & Report Generator — API routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.database.session import get_db
from app.reporting.benchmark import (
    BENCHMARK_SUITE_TEST_IDS,
    compare_runs,
    run_benchmark_suite,
)
from app.reporting.schemas import (
    BenchmarkComparisonResponse,
    BenchmarkRunRequest,
    BenchmarkRunSummary,
    DashboardSummaryResponse,
    EnrichedFindingDetail,
)
from app.reporting.services import (
    generate_html_report,
    get_dashboard_summary,
    get_enriched_finding_detail,
)
from app.testing_engine.validators import TestingValidationError

router = APIRouter(prefix="/reports", tags=["Vulnerability Dashboard & Reports"])


@router.get("/dashboard", response_model=DashboardSummaryResponse)
def get_security_dashboard(db: Session = Depends(get_db)):
    """Return aggregated metrics, coverage, risk distribution, trends, and enriched findings."""
    return get_dashboard_summary(db)


@router.get("/findings/{finding_id}", response_model=EnrichedFindingDetail)
def get_report_finding_detail(finding_id: str, db: Session = Depends(get_db)):
    """Return full enriched finding detail for a single finding."""
    detail = get_enriched_finding_detail(db, finding_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"Finding '{finding_id}' not found.")
    return detail


@router.get("/export/html", response_class=HTMLResponse)
def export_html_report(db: Session = Depends(get_db)):
    """Generate and download a self-contained HTML security assessment report."""
    html_content = generate_html_report(db)
    return HTMLResponse(
        content=html_content,
        headers={
            "Content-Disposition": 'attachment; filename="promptshield_security_report.html"'
        },
    )


@router.get("/benchmark/suite")
def get_benchmark_suite():
    """Return the standardized cross-module benchmark test suite IDs."""
    return {
        "total": len(BENCHMARK_SUITE_TEST_IDS),
        "test_case_ids": BENCHMARK_SUITE_TEST_IDS,
    }


@router.post("/benchmark/run", response_model=BenchmarkRunSummary)
async def execute_benchmark_suite(
    payload: BenchmarkRunRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    """Execute the standardized benchmark suite against a target."""
    try:
        return await run_benchmark_suite(
            db=db,
            target_id=payload.target_id,
            run_label=payload.run_label or "Standardized Benchmark Suite",
            settings=settings,
        )
    except TestingValidationError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@router.get("/benchmark/compare", response_model=BenchmarkComparisonResponse)
def compare_benchmark_runs(
    run_a_id: str = Query(..., min_length=1),
    run_b_id: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
):
    """Compare two benchmark runs, rejecting incomparable test sets or insufficient evidence."""
    try:
        return compare_runs(db, run_a_id, run_b_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
