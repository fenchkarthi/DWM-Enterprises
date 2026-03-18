from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.measures import MeasureEntry

class KPIEntryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_entry(self, entry: MeasureEntry) -> MeasureEntry:
        self.db.add(entry)
        await self.db.flush()
        return entry

    async def get_entry_by_id(self, entry_id: UUID, tenant_id: UUID) -> MeasureEntry | None:
        stmt = select(MeasureEntry).where(MeasureEntry.entry_id == entry_id, MeasureEntry.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def list_recent_entries(self, measure_id: UUID, tenant_id: UUID, limit: int = 10) -> Sequence[MeasureEntry]:
        stmt = select(MeasureEntry).where(
            MeasureEntry.measure_id == measure_id,
            MeasureEntry.tenant_id == tenant_id
        ).order_by(MeasureEntry.period_end.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()
