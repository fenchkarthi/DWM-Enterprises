from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.configuration import TenantConfiguration, ContextDimensionConfig

class ConfigRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create_tenant_config(self, config: TenantConfiguration) -> TenantConfiguration:
        self.db.add(config)
        await self.db.flush()
        return config
        
    async def get_tenant_config(self, module: str, key: str, tenant_id: UUID) -> TenantConfiguration | None:
        stmt = select(TenantConfiguration).where(
            TenantConfiguration.module == module,
            TenantConfiguration.config_key == key,
            TenantConfiguration.tenant_id == tenant_id
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def list_dimensions(self, tenant_id: UUID) -> Sequence[ContextDimensionConfig]:
        stmt = select(ContextDimensionConfig).where(ContextDimensionConfig.tenant_id == tenant_id).order_by(ContextDimensionConfig.display_order)
        result = await self.db.execute(stmt)
        return result.scalars().all()
