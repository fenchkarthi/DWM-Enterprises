from uuid import UUID
from dwm_shared.models.configuration import NotificationQueue
from dwm_shared.utils.exceptions import NotFoundError
from .repo import NotificationRepository
from .schemas import NotificationCreate

class NotificationService:
    def __init__(self, repo: NotificationRepository):
        self.repo = repo

    async def send_notification(self, data: NotificationCreate, tenant_id: UUID) -> NotificationQueue:
        notif = NotificationQueue(
            tenant_id=tenant_id,
            user_id=data.user_id,
            title=data.title,
            message=data.message,
            link_url=data.link_url
        )
        return await self.repo.create_notification(notif)

    async def get_notifications(self, user_id: UUID, tenant_id: UUID, unread_only: bool = False) -> list[NotificationQueue]:
        return list(await self.repo.get_user_notifications(user_id, tenant_id, unread_only))

    async def mark_as_read(self, notification_id: UUID, user_id: UUID, tenant_id: UUID):
        success = await self.repo.mark_read(notification_id, user_id, tenant_id)
        if not success:
            raise NotFoundError("Notification", str(notification_id))

    async def mark_all_as_read(self, user_id: UUID, tenant_id: UUID) -> int:
        return await self.repo.mark_all_read(user_id, tenant_id)
