import uuid
from datetime import date
from sqlalchemy import String, ForeignKey, UniqueConstraint, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class OrganizationUnit(DomainModel):
    __tablename__ = "organization_unit"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        CheckConstraint("parent_org_unit_id != org_unit_id"),
        Index("ix_ou_tenant_type", "tenant_id", "type"),
        Index("ix_ou_tenant_parent", "tenant_id", "parent_org_unit_id"),
        Index("ix_ou_tenant_active", "tenant_id", "active_flag"),
        {"schema": "org"},
    )
    org_unit_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False) # OrgUnitType enum
    parent_org_unit_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("org.organization_unit.org_unit_id"), nullable=True)
    effective_from: Mapped[date | None] = mapped_column(nullable=True)
    effective_to: Mapped[date | None] = mapped_column(nullable=True)

class OrganizationHead(Base, TenantMixin, TimestampMixin):
    __tablename__ = "organization_head"
    __table_args__ = {"schema": "org"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    org_unit_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("org.organization_unit.org_unit_id"))
    person_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    role_type: Mapped[str] = mapped_column(String, nullable=False)
    effective_from: Mapped[date] = mapped_column(nullable=False)
    effective_to: Mapped[date | None] = mapped_column(nullable=True)
    active_flag: Mapped[bool] = mapped_column(default=True, nullable=False)
