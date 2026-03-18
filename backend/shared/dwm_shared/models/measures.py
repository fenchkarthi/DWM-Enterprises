import uuid
from datetime import date
from decimal import Decimal
from sqlalchemy import String, ForeignKey, UniqueConstraint, Index, Numeric, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class Measure(DomainModel):
    __tablename__ = "measure"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        {"schema": "measures"},
    )
    measure_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)
    measure_type: Mapped[str] = mapped_column(String, nullable=False) # KPI/MP/MOP/CP
    owner_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    unit_of_measure: Mapped[str | None] = mapped_column(String, nullable=True)
    formula_expression: Mapped[str | None] = mapped_column(String, nullable=True)
    source_type: Mapped[str] = mapped_column(String, default="MANUAL")
    frequency_type: Mapped[str | None] = mapped_column(String, nullable=True)
    criticality: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="DRAFT")

class MeasureLink(Base, TenantMixin, TimestampMixin):
    __tablename__ = "measure_link"
    __table_args__ = (
        Index("ix_msrlink_measure_object", "measure_id", "linked_object_type", "linked_object_id"),
        {"schema": "measures"},
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    measure_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("measures.measure.measure_id"))
    linked_object_type: Mapped[str] = mapped_column(String, nullable=False)
    linked_object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    link_scope_type: Mapped[str | None] = mapped_column(String, nullable=True) # PRIMARY/SECONDARY/REFERENCE

class MeasureTarget(Base, TenantMixin, TimestampMixin):
    __tablename__ = "measure_target"
    __table_args__ = (
        CheckConstraint(
            "(lower_limit IS NULL OR target_value IS NULL OR lower_limit <= target_value) AND "
            "(upper_limit IS NULL OR target_value IS NULL OR target_value <= upper_limit)"
        ),
        {"schema": "measures"},
    )
    measure_target_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    measure_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("measures.measure.measure_id"))
    target_type: Mapped[str | None] = mapped_column(String, nullable=True) # STANDARD/STRETCH/MINIMUM
    target_value: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    lower_limit: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    upper_limit: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    amber_threshold_pct: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    red_threshold_pct: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    effective_from: Mapped[date | None] = mapped_column(nullable=True)
    effective_to: Mapped[date | None] = mapped_column(nullable=True)

class MeasureEntry(Base, TenantMixin, TimestampMixin):
    __tablename__ = "measure_entry"
    __table_args__ = (
        UniqueConstraint("tenant_id", "measure_id", "entry_date", "shift"),
        Index("ix_entry_tenant_date_rag", "tenant_id", "entry_date", "rag_status"),
        Index("ix_msrentry_measure_date", "measure_id", "entry_date"),
        {"schema": "measures"},
    )
    entry_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    measure_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("measures.measure.measure_id"))
    actual_value: Mapped[Decimal] = mapped_column(Numeric, nullable=False)
    target_value: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    variance_pct: Mapped[Decimal | None] = mapped_column(Numeric, nullable=True)
    rag_status: Mapped[str | None] = mapped_column(String, nullable=True)
    entry_date: Mapped[date] = mapped_column(nullable=False)
    shift: Mapped[str | None] = mapped_column(String, nullable=True)
    entered_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
