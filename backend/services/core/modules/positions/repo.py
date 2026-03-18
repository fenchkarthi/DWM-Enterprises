from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.roles import Position

class PositionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create(self, position: Position) -> Position:
        self.db.add(position)
        await self.db.flush()
        return position
        
    async def get_by_id(self, position_id: UUID, tenant_id: UUID) -> Position | None:
        stmt = select(Position).where(Position.position_id == position_id, Position.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()
        
    async def update(self, position: Position) -> Position:
        position.version_no += 1
        await self.db.flush()
        return position
        
    async def list_all(self, tenant_id: UUID, org_unit_id: UUID | None = None) -> Sequence[Position]:
        stmt = select(Position).where(Position.tenant_id == tenant_id, Position.active_flag == True)
        if org_unit_id:
            stmt = stmt.where(Position.org_unit_id == org_unit_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()
