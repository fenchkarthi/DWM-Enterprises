import uuid
from datetime import datetime
from sqlalchemy import String, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from dwm_shared.db.base import DomainModel, Base, TimestampMixin

class UserAccount(DomainModel):
    __tablename__ = "user_account"
    __table_args__ = (
        UniqueConstraint("tenant_id", "email"),
        Index("ix_user_tenant_email", "tenant_id", "email"),
        Index("ix_user_tenant_status", "tenant_id", "status"),
        {"schema": "identity"},
    )
    user_account_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    external_identity_id: Mapped[str | None] = mapped_column(String, nullable=True)
    username: Mapped[str] = mapped_column(String, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    password_hash: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, nullable=False)  # UserRole enum value
    position_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("roles.position.position_id"), nullable=True)
    status: Mapped[str] = mapped_column(String, default="ACTIVE", nullable=False)

    refresh_tokens: Mapped[list["RefreshToken"]] = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")

class RefreshToken(Base):
    __tablename__ = "refresh_token"
    __table_args__ = (
        Index("ix_refresh_token_hash", "token_hash"),
        {"schema": "identity"},
    )
    
    token_id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("identity.user_account.user_account_id", ondelete="CASCADE"))
    token_hash: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(nullable=False)
    revoked: Mapped[bool] = mapped_column(default=False)
    revoked_at: Mapped[datetime | None] = mapped_column(nullable=True)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, nullable=False)

    user: Mapped["UserAccount"] = relationship("UserAccount", back_populates="refresh_tokens")
