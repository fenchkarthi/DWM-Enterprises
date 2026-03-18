from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import CadenceMeetingCreate, CadenceMeetingUpdate, CadenceMeetingResponse, MeetingActionCreate, MeetingActionResponse
from .repo import CadenceRepository
from .service import CadenceService

router = APIRouter()

def get_cadence_service(db: AsyncSession = Depends(get_db)) -> CadenceService:
    return CadenceService(CadenceRepository(db))

@router.post("/", response_model=ApiResponse[CadenceMeetingResponse])
async def create_meeting(
    data: CadenceMeetingCreate,
    user: UserContext = Depends(require_permission("ops:write")),
    service: CadenceService = Depends(get_cadence_service)
):
    meeting = await service.create_meeting(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(meeting)

@router.put("/{meeting_id}", response_model=ApiResponse[CadenceMeetingResponse])
async def update_meeting(
    meeting_id: UUID,
    data: CadenceMeetingUpdate,
    user: UserContext = Depends(require_permission("ops:write")),
    service: CadenceService = Depends(get_cadence_service)
):
    meeting = await service.update_meeting(meeting_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(meeting)

@router.post("/{meeting_id}/actions", response_model=ApiResponse[MeetingActionResponse])
async def add_action(
    meeting_id: UUID,
    data: MeetingActionCreate,
    user: UserContext = Depends(require_permission("ops:write")),
    service: CadenceService = Depends(get_cadence_service)
):
    action = await service.add_action(meeting_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(action)
