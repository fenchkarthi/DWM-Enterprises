from uuid import UUID
from typing import Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.operations import CadenceMeeting, MeetingAction, MeetingSignoff

class CadenceRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_meeting(self, meeting: CadenceMeeting) -> CadenceMeeting:
        self.db.add(meeting)
        await self.db.flush()
        return meeting

    async def get_meeting_by_id(self, meeting_id: UUID, tenant_id: UUID) -> CadenceMeeting | None:
        stmt = select(CadenceMeeting).where(CadenceMeeting.meeting_id == meeting_id, CadenceMeeting.tenant_id == tenant_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def update_meeting(self, meeting: CadenceMeeting) -> CadenceMeeting:
        meeting.version_no += 1
        await self.db.flush()
        return meeting

    async def create_action(self, action: MeetingAction) -> MeetingAction:
        self.db.add(action)
        await self.db.flush()
        return action

    async def create_signoff(self, signoff: MeetingSignoff) -> MeetingSignoff:
        self.db.add(signoff)
        await self.db.flush()
        return signoff
