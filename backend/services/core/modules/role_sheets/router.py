from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import RoleSheetCreate, EffectiveRoleProfile
from .repo import RoleSheetRepository
from .service import RoleSheetService

router = APIRouter()

def get_rolesheet_service(db: AsyncSession = Depends(get_db)) -> RoleSheetService:
    return RoleSheetService(RoleSheetRepository(db))

@router.post("/")
async def create_role_sheet(
    data: RoleSheetCreate,
    user: UserContext = Depends(require_permission("org:write")),
    service: RoleSheetService = Depends(get_rolesheet_service)
):
    sheet = await service.create_role_sheet(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(str(sheet.role_sheet_id))

@router.get("/effective/{position_id}", response_model=ApiResponse[EffectiveRoleProfile])
async def get_effective_profile(
    position_id: UUID,
    user: UserContext = Depends(require_permission("org:read")),
    service: RoleSheetService = Depends(get_rolesheet_service)
):
    profile = await service.get_effective_profile(position_id, user.tenant_id)
    return ApiResponse.ok(profile)
