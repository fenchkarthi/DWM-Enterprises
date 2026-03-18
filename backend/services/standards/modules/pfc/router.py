from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import PFCCanvasUpdate
from .repo import PFCRepository
from .service import PFCService

router = APIRouter()

def get_pfc_service(db: AsyncSession = Depends(get_db)) -> PFCService:
    return PFCService(PFCRepository(db))

@router.post("/process/{process_id}")
async def create_pfc(
    process_id: UUID,
    user: UserContext = Depends(require_permission("standards:write")),
    service: PFCService = Depends(get_pfc_service)
):
    pfc = await service.create_pfc(process_id, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(str(pfc.pfc_id))

@router.put("/{pfc_id}/canvas")
async def update_canvas(
    pfc_id: UUID,
    data: PFCCanvasUpdate,
    user: UserContext = Depends(require_permission("standards:write")),
    service: PFCService = Depends(get_pfc_service)
):
    await service.update_canvas(pfc_id, data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(True)
