import uuid
from datetime import date, datetime
from sqlalchemy import String, Integer, Float, ForeignKey, UniqueConstraint, Index, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import DomainModel, Base, TenantMixin, TimestampMixin

class PFC(DomainModel):
    __tablename__ = "pfc"
    __table_args__ = {"schema": "standards"}
    pfc_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    process_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    owner_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    status: Mapped[str] = mapped_column(String, default="DRAFT", nullable=False)

class PFCNode(Base, TenantMixin, TimestampMixin):
    __tablename__ = "pfc_node"
    __table_args__ = (
        Index("ix_pfcnode_pfc", "pfc_id"),
        {"schema": "standards"},
    )
    pfc_node_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    pfc_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("standards.pfc.pfc_id"))
    node_type: Mapped[str] = mapped_column(String, nullable=False) # PFCNodeType enum
    label: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    critical_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    responsible_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    sequence_order: Mapped[int | None] = mapped_column(Integer, nullable=True)
    position_x: Mapped[float] = mapped_column(Float, default=0.0)
    position_y: Mapped[float] = mapped_column(Float, default=0.0)

class PFCConnector(Base, TenantMixin, TimestampMixin):
    __tablename__ = "pfc_connector"
    __table_args__ = (
        Index("ix_pfcconn_pfc", "pfc_id"),
        Index("ix_pfcconn_from", "from_node_id"),
        {"schema": "standards"},
    )
    pfc_connector_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    pfc_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("standards.pfc.pfc_id"))
    from_node_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("standards.pfc_node.pfc_node_id"))
    to_node_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("standards.pfc_node.pfc_node_id"))
    label: Mapped[str | None] = mapped_column(String, nullable=True)
    condition_expression: Mapped[str | None] = mapped_column(String, nullable=True)

class SOP(DomainModel):
    __tablename__ = "sop"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code"),
        {"schema": "standards"},
    )
    sop_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    code: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    process_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    pfc_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    owner_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    sop_type: Mapped[str | None] = mapped_column(String, nullable=True)
    language_code: Mapped[str] = mapped_column(String, default="en")
    criticality_flag: Mapped[str | None] = mapped_column(String, nullable=True)
    status: Mapped[str] = mapped_column(String, default="DRAFT")
    effective_from: Mapped[date | None] = mapped_column(nullable=True)
    effective_to: Mapped[date | None] = mapped_column(nullable=True)

class SOPStep(Base, TenantMixin, TimestampMixin):
    __tablename__ = "sop_step"
    __table_args__ = (
        UniqueConstraint("sop_id", "step_sequence"),
        Index("ix_sopstep_sop", "sop_id"),
        {"schema": "standards"},
    )
    sop_step_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    sop_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("standards.sop.sop_id", ondelete="CASCADE"))
    step_sequence: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str | None] = mapped_column(String, nullable=True)
    responsible_position_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    linked_pfc_node_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    input_definition: Mapped[str | None] = mapped_column(String, nullable=True)
    output_definition: Mapped[str | None] = mapped_column(String, nullable=True)
    evidence_requirement: Mapped[str | None] = mapped_column(String, nullable=True)
    safety_note: Mapped[str | None] = mapped_column(String, nullable=True)
    quality_note: Mapped[str | None] = mapped_column(String, nullable=True)
    timing_rule: Mapped[str | None] = mapped_column(String, nullable=True)
    conditional_expression: Mapped[str | None] = mapped_column(String, nullable=True)
    critical_flag: Mapped[bool] = mapped_column(Boolean, default=False)

class StandardAttachment(Base, TenantMixin, TimestampMixin):
    __tablename__ = "standard_attachment"
    __table_args__ = {"schema": "standards"}
    attachment_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    object_type: Mapped[str] = mapped_column(String, nullable=False)
    object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    file_name: Mapped[str] = mapped_column(String, nullable=False)
    storage_key: Mapped[str] = mapped_column(String, nullable=False)
    mime_type: Mapped[str | None] = mapped_column(String, nullable=True)
    file_size_bytes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    uploaded_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    version_no: Mapped[int] = mapped_column(Integer, default=1)

class StandardVersion(Base, TenantMixin, TimestampMixin):
    __tablename__ = "standard_version"
    __table_args__ = (
        UniqueConstraint("tenant_id", "object_type", "object_id", "version_no"),
        {"schema": "standards"},
    )
    version_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    object_type: Mapped[str] = mapped_column(String, nullable=False)
    object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot_payload_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False)
    activated_at: Mapped[datetime | None] = mapped_column(nullable=True)
    superseded_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)

class StandardDependencyReference(Base, TenantMixin, TimestampMixin):
    __tablename__ = "standard_dependency_reference"
    __table_args__ = (
        Index("ix_dep_source", "source_object_type", "source_object_id"),
        Index("ix_dep_target", "target_object_type", "target_object_id"),
        {"schema": "standards"},
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    source_object_type: Mapped[str] = mapped_column(String, nullable=False)
    source_object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    target_object_type: Mapped[str] = mapped_column(String, nullable=False)
    target_object_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    dependency_type: Mapped[str] = mapped_column(String, nullable=False) # LINKED/REFERENCED/DERIVED
