from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import ImpactAnalysisCreate, ImpactAnalysisResponse
from .repo import ImpactRepository
from .service import ImpactService

router = APIRouter()

def get_impact_service(db: AsyncSession = Depends(get_db)) -> ImpactService:
    return ImpactService(ImpactRepository(db))

@router.post("/", response_model=ApiResponse[ImpactAnalysisResponse])
async def trigger_impact_analysis(
    data: ImpactAnalysisCreate,
    user: UserContext = Depends(require_permission("gov:write")),
    service: ImpactService = Depends(get_impact_service)
):
    analysis = await service.run_impact_analysis(data, user.tenant_id, user.user_id)
    # Re-fetch with items for response
    full_data = await service.get_analysis(analysis.analysis_id, user.tenant_id)
    await service.repo.db.commit()
    return ApiResponse.ok(full_data)

@router.get("/{analysis_id}", response_model=ApiResponse[ImpactAnalysisResponse])
async def get_impact_analysis(
    analysis_id: UUID,
    user: UserContext = Depends(require_permission("gov:read")),
    service: ImpactService = Depends(get_impact_service)
):
    full_data = await service.get_analysis(analysis_id, user.tenant_id)
    return ApiResponse.ok(full_data)
