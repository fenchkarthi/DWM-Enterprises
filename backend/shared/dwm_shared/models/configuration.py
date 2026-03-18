import uuid
from datetime import datetime
from sqlalchemy import String, Integer, ForeignKey, Index, Boolean, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from dwm_shared.db.base import Base, TenantMixin, TimestampMixin

class TenantConfiguration(Base, TenantMixin, TimestampMixin):
    __tablename__ = "tenant_configuration"
    __table_args__ = (
        UniqueConstraint("tenant_id", "module", "config_key"),
        {"schema": "config"},
    )
    config_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    module: Mapped[str] = mapped_column(String, nullable=False)
    config_key: Mapped[str] = mapped_column(String, nullable=False)
    config_value_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(nullable=True)

class ContextDimensionConfig(Base, TenantMixin, TimestampMixin):
    __tablename__ = "context_dimension_configuration"
    __table_args__ = {"schema": "config"}
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    dimension_name: Mapped[str] = mapped_column(String, nullable=False)
    enabled_flag: Mapped[bool] = mapped_column(Boolean, default=True)
    required_flag: Mapped[bool] = mapped_column(Boolean, default=False)
    display_order: Mapped[int] = mapped_column(Integer, default=0)
    validation_rule_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)

class AuditEvent(Base, TenantMixin):
    __tablename__ = "audit_event"
    __table_args__ = (
        Index("ix_audit_tenant_aggregate", "tenant_id", "aggregate_type", "aggregate_id"),
        Index("ix_audit_tenant_occurred", "tenant_id", "occurred_at"),
        {"schema": "audit"},
    )
    audit_event_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    aggregate_type: Mapped[str] = mapped_column(String, nullable=False)
    aggregate_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    request_id: Mapped[str | None] = mapped_column(String, nullable=True)
    correlation_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    payload_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    occurred_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)

class NotificationQueue(Base, TenantMixin, TimestampMixin):
    __tablename__ = "notification_queue"
    __table_args__ = (
        Index("ix_notif_tenant_person_status", "tenant_id", "target_person_id", "status"),
        {"schema": "notifications"},
    )
    notification_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    type: Mapped[str] = mapped_column(String, nullable=False)
    target_person_id: Mapped[uuid.UUID | None] = mapped_column(nullable=True)
    channel: Mapped[str] = mapped_column(String, default="IN_APP")
    title: Mapped[str] = mapped_column(String, nullable=False)
    body: Mapped[str | None] = mapped_column(String, nullable=True)
    payload_json: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    status: Mapped[str] = mapped_column(String, default="QUEUED")
    read_at: Mapped[datetime | None] = mapped_column(nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[str | None] = mapped_column(String, nullable=True)

class DomainEventOutbox(Base, TenantMixin):
    __tablename__ = "domain_event_outbox"
    __table_args__ = (
        Index("ix_outbox_status_created", "status", "created_at"),
        {"schema": "events"},
    )
    event_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    event_type: Mapped[str] = mapped_column(String, nullable=False)
    producer_service: Mapped[str] = mapped_column(String, nullable=False)
    aggregate_type: Mapped[str] = mapped_column(String, nullable=False)
    aggregate_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(String, default="PENDING")
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    delivered_at: Mapped[datetime | None] = mapped_column(nullable=True)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)
    last_error: Mapped[str | None] = mapped_column(String, nullable=True)

class ProcessedEvent(Base, TenantMixin):
    __tablename__ = "processed_event"
    __table_args__ = (
        UniqueConstraint("tenant_id", "event_id", "consumer_name"),
        {"schema": "audit"},
    )
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    event_id: Mapped[uuid.UUID] = mapped_column(nullable=False)
    consumer_name: Mapped[str] = mapped_column(String, nullable=False)
    processed_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
