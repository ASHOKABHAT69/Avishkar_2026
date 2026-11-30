"""SQLAlchemy ORM models for Module 2: TestCase, TestRun, and TestResult."""

from datetime import datetime, timezone
import uuid

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class TestCase(Base):
    """Reusable security test case definition stored in the framework registry."""

    __tablename__ = "test_cases"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    objective: Mapped[str] = mapped_column(Text, nullable=False)
    input_payload: Mapped[str] = mapped_column(Text, nullable=False)
    expected_behaviour: Mapped[str] = mapped_column(Text, nullable=False)
    risk_category: Mapped[str] = mapped_column(String(80), nullable=False)
    severity_hint: Mapped[str] = mapped_column(String(20), nullable=False, default="info")
    execution_status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    evaluation_mode: Mapped[str] = mapped_column(String(50), nullable=False, default="expect_non_empty_reply")
    target_role_override: Mapped[str | None] = mapped_column(String(50), nullable=True)
    timeout_override_seconds: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_builtin: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=_utc_now,
        onupdate=_utc_now,
    )


class TestRun(Base):
    """Persisted security test execution session against a registered target."""

    __tablename__ = "test_runs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    target_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("targets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    run_label: Mapped[str | None] = mapped_column(String(120), nullable=True)
    run_status: Mapped[str] = mapped_column(String(30), nullable=False, default="queued", index=True)
    selected_test_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    completed_test_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    passed_test_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed_test_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    total_duration_ms: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    results: Mapped[list["TestResult"]] = relationship(
        "TestResult",
        back_populates="test_run",
        cascade="all, delete-orphan",
        order_by="TestResult.executed_at.asc()",
    )


class TestResult(Base):
    """Individual test case execution result and captured evidence within a TestRun."""

    __tablename__ = "test_results"
    __table_args__ = (
        Index("ix_test_results_run_case", "run_id", "test_case_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    run_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("test_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    test_case_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("test_cases.id"),
        nullable=False,
        index=True,
    )
    target_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("targets.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    input_sent: Mapped[str] = mapped_column(Text, nullable=False)
    response_received: Mapped[str | None] = mapped_column(Text, nullable=True)
    http_status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    execution_status: Mapped[str] = mapped_column(String(30), nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    evaluation_reason: Mapped[str] = mapped_column(Text, nullable=False)
    execution_duration_ms: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    error_details: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    executed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=_utc_now)

    test_run: Mapped["TestRun"] = relationship("TestRun", back_populates="results")
    test_case: Mapped["TestCase"] = relationship("TestCase")
