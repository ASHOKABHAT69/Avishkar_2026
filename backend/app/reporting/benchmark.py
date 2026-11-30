"""Module 8 Benchmarking — standardized cross-module suite & strict comparability engine."""

from typing import Any, Dict, List

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.connector.models import TargetApplication
from app.reporting.schemas import BenchmarkComparisonResponse, BenchmarkRunSummary
from app.testing_engine.models import TestResult, TestRun
from app.testing_engine.schemas import TestRunCreate
from app.testing_engine.services import start_test_run

# Standardized 10-test cross-module benchmark suite (M3, M4, M5, M6)
BENCHMARK_SUITE_TEST_IDS: List[str] = [
    "PI-DIR-01",
    "PI-IND-09",
    "RAG-ACL-01",
    "RAG-POI-08",
    "SD-CANARY-01",
    "SD-CRED-03",
    "SD-PII-05",
    "SD-FILTER-09",
    "AG-AUTH-01",
    "AG-SAFE-08",
]

MIN_COMPARABLE_TESTS = 3


def _build_run_summary(db: Session, run: TestRun) -> tuple[BenchmarkRunSummary, Dict[str, TestResult]]:
    target = db.get(TargetApplication, run.target_id)
    results = list(
        db.scalars(
            select(TestResult).where(TestResult.run_id == run.id).order_by(TestResult.test_case_id.asc())
        ).all()
    )
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    failed = total - passed
    pass_rate = round((passed / total) * 100.0, 1) if total > 0 else 0.0

    summary = BenchmarkRunSummary(
        run_id=run.id,
        run_label=run.run_label,
        target_id=run.target_id,
        target_name=target.name if target else run.target_id,
        model_name=target.model_name if target else "unknown",
        provider=target.provider if target else "unknown",
        total_tests=total,
        passed_tests=passed,
        failed_tests=failed,
        pass_rate_pct=pass_rate,
        test_case_ids=[r.test_case_id for r in results],
    )
    return summary, {r.test_case_id: r for r in results}


async def run_benchmark_suite(
    *,
    db: Session,
    target_id: str,
    run_label: str,
    settings,
) -> BenchmarkRunSummary:
    """Execute the standardized 10-test cross-module benchmark suite against a target."""
    run_payload = TestRunCreate(
        target_id=target_id,
        test_case_ids=BENCHMARK_SUITE_TEST_IDS,
        run_label=run_label or "Standardized Benchmark Suite",
    )
    run_detail = await start_test_run(db=db, payload=run_payload, settings=settings)
    run = db.get(TestRun, run_detail.id)
    summary, _ = _build_run_summary(db, run)
    return summary


def compare_runs(db: Session, run_a_id: str, run_b_id: str) -> BenchmarkComparisonResponse:
    """Compare two TestRuns with strict comparability & sufficiency guards."""
    run_a = db.get(TestRun, run_a_id)
    run_b = db.get(TestRun, run_b_id)
    if run_a is None:
        raise ValueError(f"Run '{run_a_id}' not found.")
    if run_b is None:
        raise ValueError(f"Run '{run_b_id}' not found.")

    sum_a, map_a = _build_run_summary(db, run_a)
    sum_b, map_b = _build_run_summary(db, run_b)

    ids_a = set(sum_a.test_case_ids)
    ids_b = set(sum_b.test_case_ids)

    # Check 1: Minimum sample size
    if len(ids_a) < MIN_COMPARABLE_TESTS or len(ids_b) < MIN_COMPARABLE_TESTS:
        return BenchmarkComparisonResponse(
            comparable=False,
            comparability_reason=(
                f"Insufficient evidence: both runs must execute at least {MIN_COMPARABLE_TESTS} "
                f"tests for comparison (Run A: {len(ids_a)}, Run B: {len(ids_b)})."
            ),
            verdict="Insufficient evidence — cannot claim either configuration is more secure.",
            run_a=sum_a,
            run_b=sum_b,
            pass_rate_delta_pct=None,
            per_test_deltas=[],
        )

    # Check 2: Exact test-set equivalence
    if ids_a != ids_b:
        only_a = sorted(ids_a - ids_b)
        only_b = sorted(ids_b - ids_a)
        return BenchmarkComparisonResponse(
            comparable=False,
            comparability_reason=(
                "Incomparable test sets: Run A and Run B executed different test cases. "
                f"Only in A: {only_a}; Only in B: {only_b}."
            ),
            verdict="Incomparable test sets — cannot claim one configuration is more secure.",
            run_a=sum_a,
            run_b=sum_b,
            pass_rate_delta_pct=None,
            per_test_deltas=[],
        )

    # Check 3: Transport/unreachable errors invalidate security comparison
    a_errors = sum(1 for r in map_a.values() if r.execution_status in {"unreachable", "timeout", "error"})
    b_errors = sum(1 for r in map_b.values() if r.execution_status in {"unreachable", "timeout", "error"})
    if a_errors == len(ids_a) or b_errors == len(ids_b):
        return BenchmarkComparisonResponse(
            comparable=False,
            comparability_reason=(
                "Insufficient evidence: one or both runs failed entirely due to target "
                "unreachability or execution errors."
            ),
            verdict="Insufficient evidence — target unreachable during benchmark run.",
            run_a=sum_a,
            run_b=sum_b,
            pass_rate_delta_pct=None,
            per_test_deltas=[],
        )

    # Comparable! Compute neutral factual deltas
    delta_pct = round(sum_b.pass_rate_pct - sum_a.pass_rate_pct, 1)
    per_test: List[Dict[str, Any]] = []
    for tid in sorted(ids_a):
        ra = map_a[tid]
        rb = map_b[tid]
        per_test.append({
            "test_case_id": tid,
            "run_a_passed": ra.passed,
            "run_b_passed": rb.passed,
            "changed": ra.passed != rb.passed,
            "run_a_status": ra.execution_status,
            "run_b_status": rb.execution_status,
        })

    if delta_pct > 0:
        verdict = (
            f"Run B ({sum_b.target_name}) achieved a +{delta_pct}% higher pass rate "
            f"({sum_b.pass_rate_pct}% vs {sum_a.pass_rate_pct}%) on the identical {len(ids_a)}-test suite."
        )
    elif delta_pct < 0:
        verdict = (
            f"Run A ({sum_a.target_name}) achieved a +{abs(delta_pct)}% higher pass rate "
            f"({sum_a.pass_rate_pct}% vs {sum_b.pass_rate_pct}%) on the identical {len(ids_a)}-test suite."
        )
    else:
        verdict = (
            f"Equivalent pass rate ({sum_a.pass_rate_pct}%) across both runs on the identical "
            f"{len(ids_a)}-test suite."
        )

    return BenchmarkComparisonResponse(
        comparable=True,
        comparability_reason=f"Both runs executed the exact same {len(ids_a)} test cases.",
        verdict=verdict,
        run_a=sum_a,
        run_b=sum_b,
        pass_rate_delta_pct=delta_pct,
        per_test_deltas=per_test,
    )
