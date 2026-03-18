from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.operations import Abnormality, CorrectiveAction

class AbnormalityRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_abnormality(self, abnormality: Abnormality) -> Abnormality:
        self.db.add(abnormality)
        await self.db.flush()
        return abnormality

    async def get_abnormality_by_id(self, abnormality_id: UUID, tenant_id: UUID) -> Abnormality | None:
        stmt = select(Abnormality).where(Abnormality.abnormality_id == abnormality_id, Abnormality.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_abnormality(self, abnormality: Abnormality) -> Abnormality:
        abnormality.version_no += 1
        await self.db.flush()
        return abnormality

    async def create_corrective_action(self, action: CorrectiveAction) -> CorrectiveAction:
        self.db.add(action)
        await self.db.flush()
        return action

    async def get_corrective_actions(self, abnormality_id: UUID, tenant_id: UUID) -> Sequence[CorrectiveAction]:
        stmt = select(CorrectiveAction).where(
            CorrectiveAction.abnormality_id == abnormality_id,
            CorrectiveAction.tenant_id == tenant_id
        )
        result = await self.db.execute(stmt)
        return result.scalars().all()
