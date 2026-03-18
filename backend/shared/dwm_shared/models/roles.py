import uuid
from datetime import date
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint, Index, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class Position(DomainModel):
    __tablename__ = "position"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        Index("ix_pos_tenant_org", "tenant_id", "org_unit_id"),
        {"schema": "roles"},
    )
    position_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    scope_type: Mapped[str] = mapped_column(String, nullable=False) # GLOBAL_TEMPLATE | LOCAL
    org_unit_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("org.organization_unit.org_unit_id"), nullable=True)
    reports_to_position_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("roles.position.position_id"), nullable=True)
    level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    can_own_process: Mapped[bool] = mapped_column(Boolean, default=False)
    can_review: Mapped[bool] = mapped_column(Boolean, default=False)
    can_approve: Mapped[bool] = mapped_column(Boolean, default=False)
    can_audit: Mapped[bool] = mapped_column(Boolean, default=False)

class RoleSheet(DomainModel):
    __tablename__ = "role_sheet"
    __table_args__ = {"schema": "roles"}
    role_sheet_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    level: Mapped[str] = mapped_column(String, nullable=False) # RoleSheetLevel enum
    parent_role_sheet_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("roles.role_sheet.role_sheet_id"), nullable=True)
    position_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("roles.position.position_id"), nullable=True)
    org_unit_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("org.organization_unit.org_unit_id"), nullable=True)
    purpose: Mapped[str | None] = mapped_column(String, nullable=True)
    authority_matrix_json: Mapped[dict] = mapped_column(JSONB, default=dict)
    competency_requirements_json: Mapped[list] = mapped_column(JSONB, default=list)
    status: Mapped[str] = mapped_column(String, default="DRAFT")
    effective_from: Mapped[date | None] = mapped_column(nullable=True)
    effective_to: Mapped[date | None] = mapped_column(nullable=True)

class RoleSheetResponsibility(Base, TenantMixin):
    __tablename__ = "role_sheet_responsibility"
    __table_args__ = {"schema": "roles"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    role_sheet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("roles.role_sheet.role_sheet_id"))
    responsibility_type: Mapped[str] = mapped_column(String, nullable=False) # GENERAL/PROCESS/STANDARD/MEASURE/AUDIT/TRAINING
    description: Mapped[str] = mapped_column(String, nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, default=0)

class RoleSheetProcessRef(Base, TenantMixin):
    __tablename__ = "role_sheet_process_ref"
    __table_args__ = {"schema": "roles"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    role_sheet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("roles.role_sheet.role_sheet_id"))
    process_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    relationship_type: Mapped[str] = mapped_column(String, nullable=False) # OWNER/PARTICIPANT/REVIEWER/APPROVER

class RoleSheetMeasureRef(Base, TenantMixin):
    __tablename__ = "role_sheet_measure_ref"
    __table_args__ = {"schema": "roles"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    role_sheet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("roles.role_sheet.role_sheet_id"))
    measure_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    reference_scope: Mapped[str | None] = mapped_column(String, nullable=True)
