"""Database session factory, async engine, and base model."""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import Boolean, Column, DateTime, Integer, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.ext.declarative import declared_attr
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class TenantMixin:
    @declared_attr
    def tenant_id(cls) -> Mapped[uuid.UUID]:
        return mapped_column(PG_UUID(as_uuid=True), index=True, nullable=False)

class TimestampMixin:
    @declared_attr
    def created_at(cls) -> Mapped[datetime]:
        return mapped_column(DateTime(timezone=True), server_default=text("now()"), nullable=False)
    
    @declared_attr
    def updated_at(cls) -> Mapped[datetime]:
        return mapped_column(DateTime(timezone=True), server_default=text("now()"), onupdate=text("now()"), nullable=False)

class VersionMixin:
    @declared_attr
    def version_no(cls) -> Mapped[int]:
        return mapped_column(Integer, server_default="1", nullable=False)

class SoftDeleteMixin:
    @declared_attr
    def active_flag(cls) -> Mapped[bool]:
        return mapped_column(Boolean, server_default="true", nullable=False)

class DomainModel(Base, TenantMixin, TimestampMixin, VersionMixin, SoftDeleteMixin):
    __abstract__ = True
