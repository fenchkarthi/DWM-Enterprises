from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from typing import Optional
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import PositionCreate, PositionUpdate, PositionResponse
from .repo import PositionRepository
from .service import PositionService

router = APIRouter()

def get_position_service(db: AsyncSession = Depends(get_db)) -> PositionService:
    return PositionService(PositionRepository(db))

@router.post("/", response_model=ApiResponse[PositionResponse])
async def create_position(
    data: PositionCreate,
    user: UserContext = Depends(require_permission("org:write")),
    service: PositionService = Depends(get_position_service)
):
    pos = await service.create_position(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(pos)

@router.put("/{position_id}", response_model=ApiResponse[PositionResponse])
async def update_position(
    position_id: UUID,
    data: PositionUpdate,
    user: UserContext = Depends(require_permission("org:write")),
    service: PositionService = Depends(get_position_service)
):
    pos = await service.update_position(position_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(pos)

@router.get("/", response_model=ApiResponse[list[PositionResponse]])
async def list_positions(
    org_unit_id: Optional[UUID] = None,
    user: UserContext = Depends(require_permission("org:read")),
    service: PositionService = Depends(get_position_service)
):
    positions = await service.list_positions(user.tenant_id, org_unit_id)
    return ApiResponse.ok(positions)
