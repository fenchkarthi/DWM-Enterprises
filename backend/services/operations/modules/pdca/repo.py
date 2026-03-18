from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.operations import PDCACycle

class PDCARepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_cycle(self, cycle: PDCACycle) -> PDCACycle:
        self.db.add(cycle)
        await self.db.flush()
        return cycle

    async def get_cycle_by_id(self, pdca_id: UUID, tenant_id: UUID) -> PDCACycle | None:
        stmt = select(PDCACycle).where(PDCACycle.pdca_id == pdca_id, PDCACycle.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_cycle(self, cycle: PDCACycle) -> PDCACycle:
        cycle.version_no += 1
        await self.db.flush()
        return cycle
