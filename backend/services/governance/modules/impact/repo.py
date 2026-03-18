from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.governance import ImpactAnalysis, ImpactAnalysisItem

class ImpactRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_analysis(self, analysis: ImpactAnalysis) -> ImpactAnalysis:
        self.db.add(analysis)
        await self.db.flush()
        return analysis

    async def get_analysis_by_id(self, analysis_id: UUID, tenant_id: UUID) -> ImpactAnalysis | None:
        stmt = select(ImpactAnalysis).where(ImpactAnalysis.analysis_id == analysis_id, ImpactAnalysis.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_items(self, items: list[ImpactAnalysisItem]):
        self.db.add_all(items)
        await self.db.flush()
        
    async def get_items(self, analysis_id: UUID, tenant_id: UUID) -> Sequence[ImpactAnalysisItem]:
        stmt = select(ImpactAnalysisItem).where(
            ImpactAnalysisItem.analysis_id == analysis_id,
            ImpactAnalysisItem.tenant_id == tenant_id
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()
