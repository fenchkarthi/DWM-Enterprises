from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission, get_current_user
from .schemas import NotificationResponse
from .repo import NotificationRepository
from .service import NotificationService

router = APIRouter()

def get_notification_service(db: AsyncSession = Depends(get_db)) -> NotificationService:
    return NotificationService(NotificationRepository(db))

@router.get("/", response_model=ApiResponse[list[NotificationResponse]])
async def list_notifications(
    unread_only: bool = False,
    user: UserContext = Depends(get_current_user), # Any authenticated user
    service: NotificationService = Depends(get_notification_service)
):
    notifs = await service.get_notifications(user.user_id, user.tenant_id, unread_only)
    return ApiResponse.ok(notifs)

@router.put("/{notification_id}/read", response_model=ApiResponse[bool])
async def mark_notification_read(
    notification_id: UUID,
    user: UserContext = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service)
):
    await service.mark_as_read(notification_id, user.user_id, user.tenant_id)
    await service.repo.db.commit()
    return ApiResponse.ok(True)

@router.put("/read-all", response_model=ApiResponse[dict])
async def mark_all_notifications_read(
    user: UserContext = Depends(get_current_user),
    service: NotificationService = Depends(get_notification_service)
):
    count = await service.mark_all_as_read(user.user_id, user.tenant_id)
    await service.repo.db.commit()
    return ApiResponse.ok({"updated_count": count})
