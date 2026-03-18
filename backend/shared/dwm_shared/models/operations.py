import uuid
from datetime import date, datetime
from sqlalchemy import String, Integer, ForeignKey, Index, Boolean
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class Abnormality(DomainModel):
    __tablename__ = "abnormality"
    __table_args__ = (
        Index("ix_abn_tenant_stage", "tenant_id", "stage"),
        Index("ix_abn_tenant_severity", "tenant_id", "severity"),
        {"schema": "operations"},
    )
    abnormality_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    department_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    raised_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    stage: Mapped[str] = mapped_column(String, default="RAISED")
    severity: Mapped[str] = mapped_column(String, nullable=False) # CRITICAL/HIGH/MEDIUM/LOW
    rca_method: Mapped[str | None] = mapped_column(String, nullable=True) # FIVE_WHY/FISHBONE
    rca_data_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    ai_classification_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    linked_sop_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(nullable=True)

class CorrectiveAction(Base, TenantMixin, TimestampMixin):
    __tablename__ = "corrective_action"
    __table_args__ = (
        Index("ix_ca_abnormality", "abnormality_id"),
        {"schema": "operations"},
    )
    action_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    abnormality_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("operations.abnormality.abnormality_id"))
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    due_date: Mapped[date | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default="OPEN")
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    verified_at: Mapped[datetime | None] = mapped_column(nullable=True)

class PDCACycle(DomainModel):
    __tablename__ = "pdca_cycle"
    __table_args__ = {"schema": "operations"}
    pdca_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String, nullable=False)
    plan_description: Mapped[str | None] = mapped_column(String, nullable=True)
    do_description: Mapped[str | None] = mapped_column(String, nullable=True)
    check_description: Mapped[str | None] = mapped_column(String, nullable=True)
    act_description: Mapped[str | None] = mapped_column(String, nullable=True)
    linked_abnormality_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("operations.abnormality.abnormality_id"), nullable=True)
    status: Mapped[str] = mapped_column(String, default="PLAN")
    owner_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)

class CadenceMeeting(Base, TenantMixin, TimestampMixin):
    __tablename__ = "cadence_meeting"
    __table_args__ = {"schema": "operations"}
    meeting_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    meeting_date: Mapped[date] = mapped_column(nullable=False)
    shift: Mapped[str | None] = mapped_column(String, nullable=True)
    site_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    department_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    meeting_type: Mapped[str] = mapped_column(String, default="DMC") # DMC/FACILITIES/HR
    status: Mapped[str] = mapped_column(String, default="IN_PROGRESS")
    started_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    started_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    closed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    duration_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    notes: Mapped[str | None] = mapped_column(String, nullable=True)

class MeetingSignoff(Base, TenantMixin, TimestampMixin):
    __tablename__ = "meeting_signoff"
    __table_args__ = {"schema": "operations"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    meeting_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("operations.cadence_meeting.meeting_id"))
    position_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    person_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    signed_at: Mapped[datetime | None] = mapped_column(nullable=True)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)

class MeetingAction(Base, TenantMixin, TimestampMixin):
    __tablename__ = "meeting_action"
    __table_args__ = {"schema": "operations"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    meeting_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("operations.cadence_meeting.meeting_id"))
    description: Mapped[str] = mapped_column(String, nullable=False)
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    due_date: Mapped[date | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default="OPEN")
    completed_at: Mapped[datetime | None] = mapped_column(nullable=True)
