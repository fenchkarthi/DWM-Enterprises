from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.roles import RoleSheet, RoleSheetResponsibility

class RoleSheetRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create(self, sheet: RoleSheet) -> RoleSheet:
        self.db.add(sheet)
        await self.db.flush()
        return sheet
        
    async def get_by_id(self, role_sheet_id: UUID, tenant_id: UUID) -> RoleSheet | None:
        stmt = select(RoleSheet).where(RoleSheet.role_sheet_id == role_sheet_id, RoleSheet.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def list_for_position(self, position_id: UUID, tenant_id: UUID) -> Sequence[RoleSheet]:
        stmt = select(RoleSheet).where(RoleSheet.position_id == position_id, RoleSheet.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()
        
    async def get_responsibilities(self, role_sheet_id: UUID, tenant_id: UUID) -> Sequence[RoleSheetResponsibility]:
        stmt = select(RoleSheetResponsibility).where(
            RoleSheetResponsibility.role_sheet_id == role_sheet_id,
            RoleSheetResponsibility.tenant_id == tenant_id
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()
