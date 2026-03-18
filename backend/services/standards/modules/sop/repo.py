from uuid import UUID
from typing import Sequence
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.standardization import SOP, SOPStep, StandardVersion

class SOPRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create_sop(self, sop: SOP) -> SOP:
        self.db.add(sop)
        await self.db.flush()
        return sop

    async def get_sop_by_id(self, sop_id: UUID, tenant_id: UUID) -> SOP | None:
        stmt = select(SOP).where(SOP.sop_id == sop_id, SOP.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()
        
    async def update_steps(self, sop_id: UUID, tenant_id: UUID, steps: list[SOPStep]):
        await self.db.execute(delete(SOPStep).where(SOPStep.sop_id == sop_id, SOPStep.tenant_id == tenant_id))
        self.db.add_all(steps)
        await self.db.flush()

    async def create_version(self, version: StandardVersion) -> StandardVersion:
        self.db.add(version)
        await self.db.flush()
        return version

    async def get_active_version(self, standard_id: UUID, tenant_id: UUID) -> StandardVersion | None:
        stmt = select(StandardVersion).where(
            StandardVersion.standard_id == standard_id,
            StandardVersion.tenant_id == tenant_id,
            StandardVersion.is_active == True
        ).order_by(StandardVersion.version_no.desc())
        result = await self.db.execute(stmt)
        return result.scalars().first()
