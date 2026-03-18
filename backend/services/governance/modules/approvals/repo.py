from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.governance import ApprovalRequest, ApprovalStep

class ApprovalRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_request(self, req: ApprovalRequest) -> ApprovalRequest:
        self.db.add(req)
        await self.db.flush()
        return req

    async def get_request_by_id(self, request_id: UUID, tenant_id: UUID) -> ApprovalRequest | None:
        stmt = select(ApprovalRequest).where(ApprovalRequest.request_id == request_id, ApprovalRequest.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_request_by_object(self, object_type: str, object_id: UUID, tenant_id: UUID) -> ApprovalRequest | None:
        stmt = select(ApprovalRequest).where(
            ApprovalRequest.object_type == object_type,
            ApprovalRequest.object_id == object_id,
            ApprovalRequest.tenant_id == tenant_id
        ).order_by(ApprovalRequest.requested_at.desc())
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_request(self, req: ApprovalRequest) -> ApprovalRequest:
        await self.db.flush()
        return req

    async def create_steps(self, steps: list[ApprovalStep]):
        self.db.add_all(steps)
        await self.db.flush()
        
    async def get_pending_steps(self, request_id: UUID, tenant_id: UUID) -> Sequence[ApprovalStep]:
        stmt = select(ApprovalStep).where(
            ApprovalStep.request_id == request_id, 
            ApprovalStep.tenant_id == tenant_id,
            ApprovalStep.status == "PENDING"
        ).order_by(ApprovalStep.step_order)
        result = await self.db.execute(stmt)
        return result.scalars().all()
