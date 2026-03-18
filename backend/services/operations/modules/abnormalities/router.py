from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import AbnormalityCreate, AbnormalityUpdate, AbnormalityResponse, AbnormalityAdvanceRequest
from .repo import AbnormalityRepository
from .service import AbnormalityService

router = APIRouter()

def get_abnormality_service(db: AsyncSession = Depends(get_db)) -> AbnormalityService:
    return AbnormalityService(AbnormalityRepository(db))

@router.post("/", response_model=ApiResponse[AbnormalityResponse])
async def create_abnormality(
    data: AbnormalityCreate,
    user: UserContext = Depends(require_permission("ops:write")),
    service: AbnormalityService = Depends(get_abnormality_service)
):
    abnormality = await service.create_abnormality(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(abnormality)

@router.post("/{abnormality_id}/advance/{target_stage}", response_model=ApiResponse[AbnormalityResponse])
async def advance_abnormality_stage(
    abnormality_id: UUID,
    target_stage: str,
    data: AbnormalityAdvanceRequest,
    user: UserContext = Depends(require_permission("ops:write")),
    service: AbnormalityService = Depends(get_abnormality_service)
):
    abnormality = await service.advance_stage(abnormality_id, target_stage, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(abnormality)
