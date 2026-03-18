from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import SOPCreate, SOPUpdate, SOPResponse
from .repo import SOPRepository
from .service import SOPService

router = APIRouter()

def get_sop_service(db: AsyncSession = Depends(get_db)) -> SOPService:
    return SOPService(SOPRepository(db))

@router.post("/", response_model=ApiResponse[SOPResponse])
async def create_sop(
    data: SOPCreate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: SOPService = Depends(get_sop_service)
):
    sop = await service.create_sop(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(sop)

@router.put("/{sop_id}", response_model=ApiResponse[SOPResponse])
async def update_sop(
    sop_id: UUID,
    data: SOPUpdate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: SOPService = Depends(get_sop_service)
):
    sop = await service.update_sop(sop_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(sop)
