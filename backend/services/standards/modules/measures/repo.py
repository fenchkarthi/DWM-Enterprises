from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.measures import Measure, MeasureTarget

class MeasureRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_measure(self, measure: Measure) -> Measure:
        self.db.add(measure)
        await self.db.flush()
        return measure

    async def get_measure_by_id(self, measure_id: UUID, tenant_id: UUID) -> Measure | None:
        stmt = select(Measure).where(Measure.measure_id == measure_id, Measure.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_measure(self, measure: Measure) -> Measure:
        measure.version_no += 1
        await self.db.flush()
        return measure

    async def get_active_target(self, measure_id: UUID, tenant_id: UUID) -> MeasureTarget | None:
        stmt = select(MeasureTarget).where(
            MeasureTarget.measure_id == measure_id,
            MeasureTarget.tenant_id == tenant_id,
            MeasureTarget.active_flag == True
        )
        result = await self.db.execute(stmt)
        return result.scalars().first()
