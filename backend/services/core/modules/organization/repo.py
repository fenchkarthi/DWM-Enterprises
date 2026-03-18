from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.organization import OrganizationUnit

class OrgRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create(self, org: OrganizationUnit) -> OrganizationUnit:
        self.db.add(org)
        await self.db.flush()
        return org
        
    async def get_by_id(self, org_id: UUID, tenant_id: UUID) -> OrganizationUnit | None:
        stmt = select(OrganizationUnit).where(OrganizationUnit.org_unit_id == org_id, OrganizationUnit.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()
        
    async def update(self, org: OrganizationUnit) -> OrganizationUnit:
        org.version_no += 1
        await self.db.flush()
        return org
        
    async def list_all(self, tenant_id: UUID) -> Sequence[OrganizationUnit]:
        stmt = select(OrganizationUnit).where(OrganizationUnit.tenant_id == tenant_id, OrganizationUnit.active_flag == True)
        result = await self.db.execute(stmt)
        return result.scalars().all()
