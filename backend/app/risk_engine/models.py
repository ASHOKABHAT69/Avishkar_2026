"""Module 7 Risk Classification & Human Review — SQLAlchemy ORM models."""

from datetime import datetime, timezone
from typing import Optional
import uuid

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


class SecurityFinding(Base):
    """Persisted risk-classified finding derived from a TestResult with human-review state."""

    __tablename__ = "security_findings"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    test_result_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("test_results.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    run_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("test_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    target_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("targets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    test_case_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("test_cases.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    module_source: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    # Preserved original automated classification (immutable after creation)
    original_severity: Mapped[str] = mapped_column(String(20), nullable=False)
    original_owasp_category: Mapped[str] = mapped_column(String(120), nullable=False)
    original_cwe_ref: Mapped[str] = mapped_column(String(120), nullable=False)
    original_status: Mapped[str] = mapped_column(String(40), nullable=False)  # potential_vulnerability | test_failure
    classification_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    confidence: Mapped[str] = mapped_column(String(20), nullable=False)       # high | medium | low | none
    evidence_strength: Mapped[str] = mapped_column(String(20), nullable=False) # strong | moderate | weak | none
    evidence_summary_json: Mapped[str] = mapped_column(Text, nullable=False, default="{}")

    # Current human-reviewed state
    current_severity: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    review_status: Mapped[str] = mapped_column(
        String(40), nullable=False, index=True
    )  # potential_vulnerability | test_failure | confirmed_finding | dismissed_false_positive
    reviewer_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    review_comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    audit_logs: Mapped[list["FindingAuditLog"]] = relationship(
        "FindingAuditLog",
        back_populates="finding",
        cascade="all, delete-orphan",
        order_by="FindingAuditLog.created_at.asc()",
    )


class FindingAuditLog(Base):
    """Immutable audit trail entry for automated classification and human-review decisions."""

    __tablename__ = "finding_audit_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    finding_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("security_findings.id", ondelete="CASCADE"), nullable=False, index=True
    )
    action: Mapped[str] = mapped_column(String(50), nullable=False)
    actor: Mapped[str] = mapped_column(String(100), nullable=False)
    previous_status: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    new_status: Mapped[Optional[str]] = mapped_column(String(40), nullable=True)
    previous_severity: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    new_severity: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    comment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    finding: Mapped["SecurityFinding"] = relationship("SecurityFinding", back_populates="audit_logs")
