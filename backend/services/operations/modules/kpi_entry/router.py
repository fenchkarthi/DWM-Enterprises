from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from uuid import UUID
from dwm_shared.db.session import get_db
from dwm_shared.schemas.common import ApiResponse
from dwm_shared.auth.dependencies import UserContext, require_permission
from .schemas import KPIEntryCreate, KPIEntryResponse, BulkKPIEntryRequest
from .repo import KPIEntryRepository
from .service import KPIEntryService

router = APIRouter()

def get_kpi_service(db: AsyncSession = Depends(get_db)) -> KPIEntryService:
    return KPIEntryService(KPIEntryRepository(db))

@router.post("/", response_model=ApiResponse[KPIEntryResponse])
async def create_kpi_entry(
    data: KPIEntryCreate,
    user: UserContext = Depends(require_permission("ops:write")),
    service: KPIEntryService = Depends(get_kpi_service)
):
    entry = await service.create_entry(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(entry)

@router.post("/bulk", response_model=ApiResponse[list[KPIEntryResponse]])
async def bulk_create_kpi_entries(
    data: BulkKPIEntryRequest,
    user: UserContext = Depends(require_permission("ops:write")),
    service: KPIEntryService = Depends(get_kpi_service)
):
    entries = await service.bulk_create_entries(data, user.tenant_id, user.user_id)
    await service.repo.db.commit()
    return ApiResponse.ok(entries)
