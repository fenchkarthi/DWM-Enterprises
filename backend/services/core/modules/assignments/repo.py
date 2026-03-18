from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.assignments import Assignment, AssignmentContext, Delegation
from dwm_shared.models.roles import Position
from dwm_shared.models.organization import OrganizationHead

class AssignmentRepository:
    def __init__(self, db: AsyncSession):
        self.db = db
        
    async def create(self, assignment: Assignment, dimensions: dict) -> Assignment:
        self.db.add(assignment)
        await self.db.flush()
        for dim, val in dimensions.items():
            ctx = AssignmentContext(
                tenant_id=assignment.tenant_id,
                assignment_id=assignment.assignment_id,
                dimension=dim,
                dimension_value=val
            )
            self.db.add(ctx)
        return assignment
        
    async def get_active_assignments(self, position_id: UUID, tenant_id: UUID) -> Sequence[Assignment]:
        stmt = select(Assignment).where(
            Assignment.position_id == position_id,
            Assignment.tenant_id == tenant_id,
            Assignment.status == "ACTIVE"
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_assignment_contexts(self, assignment_id: UUID, tenant_id: UUID) -> Sequence[AssignmentContext]:
        stmt = select(AssignmentContext).where(AssignmentContext.assignment_id == assignment_id, AssignmentContext.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_position(self, position_id: UUID, tenant_id: UUID) -> Position | None:
        stmt = select(Position).where(Position.position_id == position_id, Position.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_org_heads(self, org_unit_id: UUID, tenant_id: UUID) -> Sequence[OrganizationHead]:
        stmt = select(OrganizationHead).where(OrganizationHead.org_unit_id == org_unit_id, OrganizationHead.tenant_id == tenant_id, OrganizationHead.active_flag == True)
        result = await self.db.execute(stmt)
        return result.scalars().all()
