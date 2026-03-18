import uuid
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, Index, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import Base, TenantMixin, TimestampMixin

class ApprovalRequest(Base, TenantMixin, TimestampMixin):
    __tablename__ = "approval_request"
    __table_args__ = (
        Index("ix_appreq_tenant_status", "tenant_id", "status"),
        Index("ix_appreq_object", "tenant_id", "object_type", "object_id"),
        {"schema": "governance"},
    )
    approval_request_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    object_type: Mapped[str] = mapped_column(String, nullable=False)
    object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    workflow_policy: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="PENDING_REVIEW")
    submitted_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)

class ApprovalStep(Base, TenantMixin, TimestampMixin):
    __tablename__ = "approval_step"
    __table_args__ = (
        Index("ix_appstep_request", "approval_request_id"),
        {"schema": "governance"},
    )
    approval_step_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    approval_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("governance.approval_request.approval_request_id"))
    sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    step_type: Mapped[str | None] = mapped_column(String, nullable=True) # REVIEW/APPROVE/ACKNOWLEDGE
    required_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True) # Soft link to position
    assigned_person_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True) # Specific person delegated
    status: Mapped[str] = mapped_column(String, default="PENDING")
    decision: Mapped[str | None] = mapped_column(String, nullable=True)
    comments: Mapped[str | None] = mapped_column(String, nullable=True)
    decision_at: Mapped[datetime | None] = mapped_column(nullable=True)

class RevisionRequest(Base, TenantMixin, TimestampMixin):
    __tablename__ = "revision_request"
    __table_args__ = {"schema": "governance"}
    revision_request_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    object_type: Mapped[str] = mapped_column(String, nullable=False)
    object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    reason_type: Mapped[str | None] = mapped_column(String, nullable=True)
    reason_text: Mapped[str | None] = mapped_column(String, nullable=True)
    initiated_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default="OPEN")

class ImpactAnalysis(Base, TenantMixin, TimestampMixin):
    __tablename__ = "impact_analysis"
    __table_args__ = {"schema": "governance"}
    impact_analysis_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    source_object_type: Mapped[str] = mapped_column(String, nullable=False)
    source_object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    highest_severity: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="GENERATED")

class ImpactAnalysisItem(Base, TenantMixin):
    __tablename__ = "impact_analysis_item"
    __table_args__ = {"schema": "governance"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    impact_analysis_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("governance.impact_analysis.impact_analysis_id"))
    target_object_type: Mapped[str] = mapped_column(String, nullable=False)
    target_object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    severity: Mapped[str] = mapped_column(String, nullable=False)
    action_required: Mapped[str | None] = mapped_column(String, nullable=True)
    blocking_flag: Mapped[bool] = mapped_column(Boolean, default=False)
