from uuid import UUID
from typing import Sequence
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.standardization import PFC, PFCNode, PFCConnector

class PFCRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create_pfc(self, pfc: PFC) -> PFC:
        self.db.add(pfc)
        await self.db.flush()
        return pfc

    async def get_pfc_by_id(self, pfc_id: UUID, tenant_id: UUID) -> PFC | None:
        stmt = select(PFC).where(PFC.pfc_id == pfc_id, PFC.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()
        
    async def update_canvas(self, pfc_id: UUID, tenant_id: UUID, nodes: list[PFCNode], connectors: list[PFCConnector]):
        # Wipe existing canvas
        await self.db.execute(delete(PFCConnector).where(PFCConnector.pfc_id == pfc_id, PFCConnector.tenant_id == tenant_id))
        await self.db.execute(delete(PFCNode).where(PFCNode.pfc_id == pfc_id, PFCNode.tenant_id == tenant_id))
        
        self.db.add_all(nodes)
        self.db.add_all(connectors)
        await self.db.flush()
