import uuid
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class Process(DomainModel):
    __tablename__ = "process"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        {"schema": "processes"},
    )
    process_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    owner_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    parent_process_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("processes.process.process_id"), nullable=True)
    criticality: Mapped[str] = mapped_column(String, nullable=False) # HIGH/MEDIUM/LOW
    status: Mapped[str] = mapped_column(String, default="DRAFT")

class SubProcess(Base, TenantMixin, TimestampMixin):
    __tablename__ = "sub_process"
    __table_args__ = {"schema": "processes"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    process_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("processes.process.process_id"))
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    sequence_order: Mapped[int] = mapped_column(Integer, default=0)

class ProcessParticipant(Base, TenantMixin):
    __tablename__ = "process_participant"
    __table_args__ = {"schema": "processes"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    process_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("processes.process.process_id"))
    position_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    relationship_type: Mapped[str] = mapped_column(String, nullable=False) # OWNER/PARTICIPANT/REVIEWER/APPROVER

class ProcessApplicability(Base, TenantMixin):
    __tablename__ = "process_applicability"
    __table_args__ = {"schema": "processes"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    process_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("processes.process.process_id"))
    dimension: Mapped[str] = mapped_column(String, nullable=False)
    dimension_value: Mapped[str] = mapped_column(String, nullable=False)
