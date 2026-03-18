from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import MeasureCreate, MeasureUpdate, MeasureResponse
from .repo import MeasureRepository
from .service import MeasureService

router = APIRouter()

def get_measure_service(db: AsyncSession = Depends(get_db)) -> MeasureService:
    return MeasureService(MeasureRepository(db))

@router.post("/", response_model=ApiResponse[MeasureResponse])
async def create_measure(
    data: MeasureCreate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: MeasureService = Depends(get_measure_service)
):
    measure = await service.create_measure(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(measure)

@router.put("/{measure_id}", response_model=ApiResponse[MeasureResponse])
async def update_measure(
    measure_id: UUID,
    data: MeasureUpdate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: MeasureService = Depends(get_measure_service)
):
    measure = await service.update_measure(measure_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(measure)
