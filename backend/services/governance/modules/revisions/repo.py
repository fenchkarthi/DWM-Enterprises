from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.governance import RevisionRequest

class RevisionRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_request(self, req: RevisionRequest) -> RevisionRequest:
        self.db.add(req)
        await self.db.flush()
        return req

    async def get_request_by_id(self, revision_id: UUID, tenant_id: UUID) -> RevisionRequest | None:
        stmt = select(RevisionRequest).where(RevisionRequest.revision_id == revision_id, RevisionRequest.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_request(self, req: RevisionRequest) -> RevisionRequest:
        await self.db.flush()
        return req
