from uuid import UUID
from typing import Sequence
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from dwm_shared.models.configuration import NotificationQueue

class NotificationRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_notification(self, notif: NotificationQueue) -> NotificationQueue:
        self.db.add(notif)
        await self.db.flush()
        return notif

    async def get_user_notifications(self, user_id: UUID, tenant_id: UUID, unread_only: bool = False, limit: int = 50) -> Sequence[NotificationQueue]:
        stmt = select(NotificationQueue).where(
            NotificationQueue.user_id == user_id,
            NotificationQueue.tenant_id == tenant_id
        )
        if unread_only:
            stmt = stmt.where(NotificationQueue.read_flag == False)
            
        stmt = stmt.order_by(NotificationQueue.created_at.desc()).limit(limit)
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def mark_read(self, notification_id: UUID, user_id: UUID, tenant_id: UUID) -> bool:
        stmt = update(NotificationQueue).where(
            NotificationQueue.notification_id == notification_id,
            NotificationQueue.user_id == user_id,
            NotificationQueue.tenant_id == tenant_id
        ).values(read_flag=True)
        result = await self.db.execute(stmt)
        return result.rowcount > 0

    async def mark_all_read(self, user_id: UUID, tenant_id: UUID) -> int:
        stmt = update(NotificationQueue).where(
            NotificationQueue.user_id == user_id,
            NotificationQueue.tenant_id == tenant_id,
            NotificationQueue.read_flag == False
        ).values(read_flag=True)
        result = await self.db.execute(stmt)
        return result.rowcount
