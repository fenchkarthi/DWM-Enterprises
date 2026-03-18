import uuid
from datetime import date
from sqlalchemy import String, ForeignKey, UniqueConstraint, Index, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class Person(DomainModel):
    __tablename__ = "person"
    __table_args__ = (
        UniqueConstraint("tenant_id", "employee_code"),
        {"schema": "assignments"},
    )
    person_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    employee_code: Mapped[str] = mapped_column(String, nullable=False)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    employment_type: Mapped[str] = mapped_column(String, nullable=False) # EMPLOYEE/CONTRACTOR/TEMPORARY
    home_org_unit_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default="ACTIVE")
    joined_on: Mapped[date | None] = mapped_column(nullable=True)
    separated_on: Mapped[date | None] = mapped_column(nullable=True)

class Assignment(DomainModel):
    __tablename__ = "assignment"
    __table_args__ = (
        Index("ix_assign_tenant_position_status", "tenant_id", "position_id", "status"),
        Index("ix_assign_tenant_person", "tenant_id", "person_id"),
        {"schema": "assignments"},
    )
    assignment_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assignments.person.person_id"))
    position_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    assignment_type: Mapped[str] = mapped_column(String, nullable=False)
    primary_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    effective_from: Mapped[date] = mapped_column(nullable=False)
    effective_to: Mapped[date | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default="ACTIVE")

class AssignmentContext(Base, TenantMixin):
    __tablename__ = "assignment_context"
    __table_args__ = (
        Index("ix_actx_assignment", "assignment_id"),
        {"schema": "assignments"},
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    assignment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assignments.assignment.assignment_id"))
    dimension: Mapped[str] = mapped_column(String, nullable=False)
    dimension_value: Mapped[str] = mapped_column(String, nullable=False)

class Delegation(Base, TenantMixin, TimestampMixin):
    __tablename__ = "delegation"
    __table_args__ = {"schema": "assignments"}
    delegation_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    source_person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assignments.person.person_id"))
    delegate_person_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assignments.person.person_id"))
    source_position_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    delegated_scope_json: Mapped[dict] = mapped_column(JSONB, default=dict)
    effective_from: Mapped[date] = mapped_column(nullable=False)
    effective_to: Mapped[date] = mapped_column(nullable=False)
    status: Mapped[str] = mapped_column(String, default="ACTIVE")
    created_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
