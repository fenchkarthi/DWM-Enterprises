from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import PDCACycleCreate, PDCACycleResponse
from .repo import PDCARepository
from .service import PDCAService

router = APIRouter()

def get_pdca_service(db: AsyncSession = Depends(get_db)) -> PDCAService:
    return PDCAService(PDCARepository(db))

@router.post("/", response_model=ApiResponse[PDCACycleResponse])
async def create_pdca_cycle(
    data: PDCACycleCreate,
    user: UserContext = Depends(require_permission("ops:write")),
    service: PDCAService = Depends(get_pdca_service)
):
    cycle = await service.create_cycle(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(cycle)

@router.post("/{pdca_id}/advance/{target_stage}", response_model=ApiResponse[PDCACycleResponse])
async def advance_pdca_stage(
    pdca_id: UUID,
    target_stage: str,
    user: UserContext = Depends(require_permission("ops:write")),
    service: PDCAService = Depends(get_pdca_service)
):
    cycle = await service.advance_stage(pdca_id, target_stage, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(cycle)
