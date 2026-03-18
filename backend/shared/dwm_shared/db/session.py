import os
from contextvars import ContextVar
from typing import AsyncGenerator
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://DWMUSERDEV:ymVljU%40eSYjRMs%402kc-u@10.2.1.4:5432/dwm_enterprise_dev")

# Connection pool sizing per NFR
engine = create_async_engine(
    DATABASE_URL,
    pool_size=int(os.getenv("DB_POOL_SIZE", "10")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "20")),
    pool_timeout=30,
    pool_recycle=3600,
    echo=os.getenv("DB_ECHO", "false").lower() == "true",
)

AsyncSessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False, autoflush=False
)

# Context var for RLS
tenant_context: ContextVar[str | None] = ContextVar("tenant_context", default=None)

async def set_rls_context(db: AsyncSession, tenant_id: str) -> None:
    """Sets the PostgreSQL session variable for Row Level Security."""
    await db.execute(text(f"SET LOCAL app.tenant_id = '{tenant_id}'"))

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency for database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
